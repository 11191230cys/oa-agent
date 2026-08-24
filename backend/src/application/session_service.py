import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from domain.entities import Session as SessionModel
from domain.enums import SessionStatus
from memory.short_term import short_term_memory
from common.exceptions import NotFoundError, SessionLockedError


class SessionService:
    def create(self, db: Session, user_id: int, title: str = "新报表任务") -> SessionModel:
        session = SessionModel(
            session_uuid=f"sess-{uuid.uuid4().hex[:12]}",
            user_id=user_id,
            title=title,
            status=SessionStatus.ACTIVE.value,
            thread_id=f"{user_id}:sess-{uuid.uuid4().hex[:12]}",
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    def get_by_uuid(self, db: Session, session_uuid: str) -> SessionModel:
        session = db.query(SessionModel).filter(SessionModel.session_uuid == session_uuid).first()
        if not session:
            raise NotFoundError("会话不存在")
        return session

    def list_by_user(self, db: Session, user_id: int, page: int = 1,
                     page_size: int = 20, status: str = None) -> dict:
        query = db.query(SessionModel).filter(SessionModel.user_id == user_id)
        if status:
            query = query.filter(SessionModel.status == status)
        total = query.count()
        items = (
            query.order_by(SessionModel.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return {"total": total, "page": page, "page_size": page_size, "items": items}

    def update_status(self, db: Session, session_uuid: str, status: SessionStatus,
                      current_stage: str = "", error_message: str = ""):
        session = self.get_by_uuid(db, session_uuid)
        session.status = status.value
        if current_stage:
            session.current_stage = current_stage
        if error_message:
            session.error_message = error_message
        if status in (SessionStatus.COMPLETED, SessionStatus.FAILED):
            session.completed_at = datetime.now()
        db.commit()

    def delete(self, db: Session, session_uuid: str, user_id: int):
        session = self.get_by_uuid(db, session_uuid)
        if session.user_id != user_id:
            raise NotFoundError("会话不存在")
        short_term_memory.clear(session.session_uuid)
        db.delete(session)
        db.commit()

    def acquire_lock(self, user_id: int) -> bool:
        """获取单用户串行锁"""
        return short_term_memory.acquire_lock(user_id)

    def release_lock(self, user_id: int):
        short_term_memory.release_lock(user_id)

    def is_locked(self, user_id: int) -> bool:
        return short_term_memory.is_locked(user_id)


session_service = SessionService()
