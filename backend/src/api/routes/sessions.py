from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from infrastructure.database import get_db
from application.session_service import session_service
from api.deps import get_current_user
from domain.entities import User

router = APIRouter()


class CreateSessionRequest(BaseModel):
    title: str = "新报表任务"


@router.get("")
def list_sessions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = session_service.list_by_user(db, current_user.id, page, page_size, status)
    return {
        "total": result["total"],
        "page": result["page"],
        "page_size": result["page_size"],
        "items": [
            {
                "session_uuid": s.session_uuid,
                "title": s.title,
                "status": s.status,
                "current_stage": s.current_stage,
                "intent": s.intent,
                "created_at": str(s.created_at),
                "completed_at": str(s.completed_at) if s.completed_at else None,
            }
            for s in result["items"]
        ],
    }


@router.post("")
def create_session(
    req: CreateSessionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = session_service.create(db, current_user.id, req.title)
    return {
        "session_uuid": session.session_uuid,
        "title": session.title,
        "status": session.status,
        "created_at": str(session.created_at),
    }


@router.get("/{session_uuid}")
def get_session(
    session_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = session_service.get_by_uuid(db, session_uuid)
    from memory.long_term import long_term_memory
    messages = long_term_memory.get_messages(db, session.id, limit=50)
    return {
        "session_uuid": session.session_uuid,
        "title": session.title,
        "status": session.status,
        "current_stage": session.current_stage,
        "intent": session.intent,
        "error_message": session.error_message,
        "created_at": str(session.created_at),
        "completed_at": str(session.completed_at) if session.completed_at else None,
        "messages": messages,
    }


@router.delete("/{session_uuid}")
def delete_session(
    session_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session_service.delete(db, session_uuid, current_user.id)
    return {"success": True}
