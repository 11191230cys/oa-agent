import json
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from domain.entities import Message, Session as SessionModel, Report, AuditLog
from domain.enums import SessionStatus


class LongTermMemory:
    """基于SQLite的长期记忆（通过DB会话操作）"""

    def save_message(self, db: Session, session_id: int, role: str, content: str,
                      tool_name: str = "", tool_call_id: str = "", metadata: dict = None):
        msg = Message(
            session_id=session_id,
            role=role,
            content=content,
            tool_name=tool_name,
            tool_call_id=tool_call_id,
            metadata_json=json.dumps(metadata or {}, ensure_ascii=False),
        )
        db.add(msg)
        db.commit()
        return msg

    def get_messages(self, db: Session, session_id: int, limit: int = 100) -> List[Dict]:
        msgs = (
            db.query(Message)
            .filter(Message.session_id == session_id)
            .order_by(Message.id.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": m.id, "role": m.role, "content": m.content,
                "tool_name": m.tool_name, "created_at": str(m.created_at),
            }
            for m in reversed(msgs)
        ]

    def update_session_status(self, db: Session, session_uuid: str, status: SessionStatus,
                              current_stage: str = "", error_message: str = ""):
        session = db.query(SessionModel).filter(SessionModel.session_uuid == session_uuid).first()
        if session:
            session.status = status.value
            if current_stage:
                session.current_stage = current_stage
            if error_message:
                session.error_message = error_message
            if status in (SessionStatus.COMPLETED, SessionStatus.FAILED):
                from datetime import datetime
                session.completed_at = datetime.now()
            db.commit()

    def save_audit_log(self, db: Session, user_id: int, action: str,
                        resource_type: str = "", resource_id: str = "", detail: dict = None):
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            detail_json=json.dumps(detail or {}, ensure_ascii=False),
        )
        db.add(log)
        db.commit()


long_term_memory = LongTermMemory()
