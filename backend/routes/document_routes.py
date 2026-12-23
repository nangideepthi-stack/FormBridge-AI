from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import DocumentRequirement, UploadedForm, User, UserDocument
from schemas import DocumentUpdate

router = APIRouter(prefix="/api/forms", tags=["documents"])


@router.get("/{form_id}/documents")
def get_documents(form_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    rows = db.query(UserDocument).filter(UserDocument.form_id == form_id).all()
    result = []
    for row in rows:
        requirement = db.get(DocumentRequirement, row.requirement_id)
        if requirement:
            result.append({
                "id": row.id,
                "document_name": requirement.document_name,
                "description": requirement.description,
                "required": requirement.required,
                "source": requirement.source,
                "available": row.available,
            })
    return result


@router.patch("/{form_id}/documents/{document_id}")
def update_document(form_id: int, document_id: int, payload: DocumentUpdate,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    document = db.get(UserDocument, document_id)
    if not document or document.form_id != form_id:
        raise HTTPException(status_code=404, detail="Document not found")
    document.available = payload.available
    db.commit()
    return {"updated": True}
