import os
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import ActivityLog, MissingField, UploadedForm, User, UserDocument

router = APIRouter(prefix="/api/forms", tags=["forms"])
UPLOAD_ROOT = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
ALLOWED_TYPES = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_SIZE = 10 * 1024 * 1024


@router.post("/upload")
async def upload_form(
    file: UploadFile = File(...),
    language: str = Form("en"),
    consent: bool = Form(False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not consent:
        raise HTTPException(status_code=400, detail="Document processing consent is required")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Only PDF, JPG, JPEG, and PNG files are allowed")

    stored_name = f"{uuid.uuid4().hex}{suffix}"
    stored_path = UPLOAD_ROOT / stored_name
    size = 0
    try:
        with stored_path.open("wb") as target:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_SIZE:
                    stored_path.unlink(missing_ok=True)
                    raise HTTPException(status_code=413, detail="File exceeds the 10 MB size limit")
                target.write(chunk)
    except HTTPException:
        raise
    except Exception as exc:
        stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Could not save the uploaded file") from exc

    form = UploadedForm(
        user_id=user.id,
        filename=file.filename or stored_name,
        stored_path=str(stored_path),
        file_type=suffix.lstrip("."),
        file_size=size,
        preferred_language=language,
        consent_given=True,
        status="uploaded",
    )
    db.add(form)
    db.commit()
    db.refresh(form)
    db.add(ActivityLog(user_id=user.id, action="upload", details=f"Uploaded {form.filename}"))
    db.commit()
    return {"id": form.id, "filename": form.filename, "status": form.status, "size": size}


@router.get("")
def list_forms(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    forms = db.query(UploadedForm).filter(UploadedForm.user_id == user.id).order_by(UploadedForm.created_at.desc()).all()
    return [
        {
            "id": item.id,
            "filename": item.filename,
            "status": item.status,
            "language": item.preferred_language,
            "created_at": item.created_at.isoformat(),
        }
        for item in forms
    ]


@router.get("/dashboard/stats")
def dashboard_stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    forms = db.query(UploadedForm).filter(UploadedForm.user_id == user.id).all()
    form_ids = [form.id for form in forms]
    missing_count = 0
    document_count = 0
    if form_ids:
        missing_count = db.query(MissingField).filter(
            MissingField.form_id.in_(form_ids),
            MissingField.resolved == False,
        ).count()
        document_count = db.query(UserDocument).filter(
            UserDocument.form_id.in_(form_ids),
            UserDocument.available == False,
        ).count()
    activities = db.query(ActivityLog).filter(ActivityLog.user_id == user.id).order_by(ActivityLog.created_at.desc()).limit(5).all()
    return {
        "total": len(forms),
        "completed": sum(1 for form in forms if form.status == "completed"),
        "pending": sum(1 for form in forms if form.status != "completed"),
        "missing_documents": document_count,
        "missing_fields": missing_count,
        "activity": [{"action": item.action, "details": item.details, "created_at": item.created_at.isoformat()} for item in activities],
    }


@router.get("/{form_id}")
def get_form(form_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    return {
        "id": form.id,
        "filename": form.filename,
        "status": form.status,
        "language": form.preferred_language,
        "created_at": form.created_at.isoformat(),
    }


@router.delete("/{form_id}")
def delete_form(form_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    try:
        Path(form.stored_path).unlink(missing_ok=True)
    except OSError:
        pass
    db.delete(form)
    db.commit()
    db.add(ActivityLog(user_id=user.id, action="delete_form", details=f"Deleted {form.filename}"))
    db.commit()
    return {"deleted": True}
