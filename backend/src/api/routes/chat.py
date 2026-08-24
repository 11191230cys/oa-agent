import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from infrastructure.database import get_db
from application.chat_service import chat_service
from api.deps import get_current_user
from domain.entities import User

router = APIRouter()


class ChatRequest(BaseModel):
    session_uuid: str
    message: str
    file_uuids: list[str] = []


class ResumeRequest(BaseModel):
    session_uuid: str
    interrupt_type: str
    decision: dict


@router.post("")
async def chat(
    req: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """发起对话，SSE流式返回Agent执行事件"""
    async def event_generator():
        try:
            async for event in chat_service.chat(
                db=db,
                user_id=current_user.id,
                session_uuid=req.session_uuid,
                message=req.message,
                file_uuids=req.file_uuids,
            ):
                yield f"event: {event.get('type', 'message')}\n"
                yield f"data: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"
        except Exception as e:
            error_event = {"type": "error", "message": str(e)}
            yield f"event: error\ndata: {json.dumps(error_event, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/resume")
async def resume(
    req: ResumeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """从人机回环恢复执行，SSE流式返回"""
    async def event_generator():
        try:
            async for event in chat_service.resume(
                db=db,
                user_id=current_user.id,
                session_uuid=req.session_uuid,
                interrupt_type=req.interrupt_type,
                decision=req.decision,
            ):
                yield f"event: {event.get('type', 'message')}\n"
                yield f"data: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"
        except Exception as e:
            error_event = {"type": "error", "message": str(e)}
            yield f"event: error\ndata: {json.dumps(error_event, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
