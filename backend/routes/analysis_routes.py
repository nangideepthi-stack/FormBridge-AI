from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from agents.orchestrator import analyze_form
from auth import get_current_user
from database import get_db
from models import ActivityLog, DocumentRequirement, ExtractedField, FormAnalysis, MissingField, UploadedForm, User, UserDocument
from schemas import AnalyzeRequest, FieldUpdate
from services.ocr_service import extract_text

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/forms/{form_id}/analyze")
async def analyze(
    form_id: int,
    payload: AnalyzeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    if not payload.consent:
        raise HTTPException(status_code=400, detail="Document processing consent is required")

    try:
        text, extraction_status = extract_text(form.stored_path)
    except RuntimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    result = await analyze_form(text, payload.language)

    form.status = "completed"
    form.preferred_language = payload.language
    db.query(ExtractedField).filter(ExtractedField.form_id == form_id).delete()
    db.query(MissingField).filter(MissingField.form_id == form_id).delete()
    db.query(UserDocument).filter(UserDocument.form_id == form_id).delete()
    db.query(FormAnalysis).filter(FormAnalysis.form_id == form_id).delete()

    for field in result["fields"]:
        db.add(ExtractedField(
            form_id=form_id,
            name=field["name"],
            value=field["value"],
            label=field["label"],
            explanation=field["explanation"],
            translated_explanation=field["translated_explanation"],
            example=field["example"],
            is_required=field["is_required"],
        ))
    for gap in result["gaps"]:
        db.add(MissingField(form_id=form_id, **gap))
    for item in result["documents"]:
        requirement = db.query(DocumentRequirement).filter(
            DocumentRequirement.application_type == result["application_type"],
            DocumentRequirement.document_name == item["document_name"],
        ).first()
        if not requirement:
            requirement = DocumentRequirement(application_type=result["application_type"], **item)
            db.add(requirement)
            db.flush()
        db.add(UserDocument(form_id=form_id, requirement_id=requirement.id, available=False))

    ai_status = "fallback"
    if result["fields"] and result["fields"][0].get("ai_status") in {"llm", "azure"}:
        ai_status = result["fields"][0]["ai_status"]
    db.add(FormAnalysis(
        form_id=form_id,
        extracted_text=text,
        summary=result["summary"],
        ai_status=f"{ai_status}; extraction:{extraction_status}",
    ))
    db.add(ActivityLog(user_id=user.id, action="analyze", details=f"Analyzed form {form_id}"))
    db.commit()
    return result


@router.get("/forms/{form_id}/analysis")
def get_analysis(form_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    analysis = db.query(FormAnalysis).filter(FormAnalysis.form_id == form_id).order_by(FormAnalysis.created_at.desc()).first()
    fields = db.query(ExtractedField).filter(ExtractedField.form_id == form_id).all()
    gaps = db.query(MissingField).filter(MissingField.form_id == form_id).all()
    return {
        "extracted_text": analysis.extracted_text if analysis else "",
        "summary": analysis.summary if analysis else "Analysis is not available yet.",
        "ai_status": analysis.ai_status if analysis else "not-run",
        "fields": [
            {"id": f.id, "name": f.name, "label": f.label, "value": f.value,
             "explanation": f.explanation, "translated_explanation": f.translated_explanation,
             "example": f.example, "is_required": f.is_required}
            for f in fields
        ],
        "gaps": [{"id": g.id, "field_name": g.field_name, "issue": g.issue, "severity": g.severity, "resolved": g.resolved} for g in gaps],
    }


@router.patch("/forms/{form_id}/fields/{field_id}")
def update_field(form_id: int, field_id: int, payload: FieldUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    form = db.get(UploadedForm, form_id)
    if not form or form.user_id != user.id:
        raise HTTPException(status_code=404, detail="Form not found")
    field = db.get(ExtractedField, field_id)
    if not field or field.form_id != form_id:
        raise HTTPException(status_code=404, detail="Field not found")
    field.value = payload.value
    for gap in db.query(MissingField).filter(MissingField.form_id == form_id, MissingField.field_name == field.label).all():
        gap.resolved = True
    db.commit()
    return {"updated": True}
