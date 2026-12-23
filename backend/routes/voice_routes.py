from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from agents.voice_agent import answer
from auth import get_current_user
from database import get_db
from models import ChatHistory, UploadedForm, User
from schemas import VoiceRequest

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/ask")
def ask(payload: VoiceRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    context = ""
    if payload.form_id:
        form = db.get(UploadedForm, payload.form_id)
        if not form or form.user_id != user.id:
            raise HTTPException(status_code=404, detail="Form not found")
        context = form.filename
    result = answer(payload.text, payload.language, context)
    db.add(ChatHistory(user_id=user.id, form_id=payload.form_id, role="user", message=payload.text))
    db.add(ChatHistory(user_id=user.id, form_id=payload.form_id, role="assistant", message=result["reply"]))
    db.commit()
    return result


@router.get("/history")
def history(form_id: int | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(ChatHistory).filter(ChatHistory.user_id == user.id)
    if form_id is not None:
        query = query.filter(ChatHistory.form_id == form_id)
    rows = query.order_by(ChatHistory.created_at.desc()).limit(100).all()
    return [{"role": r.role, "message": r.message, "created_at": r.created_at.isoformat()} for r in reversed(rows)]
