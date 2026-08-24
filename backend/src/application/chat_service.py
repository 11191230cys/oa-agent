import json
from typing import AsyncGenerator, Dict, Any
from sqlalchemy.orm import Session
from agent.executor import agent_executor
from application.session_service import session_service
from memory.long_term import long_term_memory
from domain.enums import SessionStatus, AgentStage
from common.exceptions import SessionLockedError
import structlog

logger = structlog.get_logger()


class ChatService:
    async def chat(self, db: Session, user_id: int, session_uuid: str,
                   message: str, file_uuids: list = None) -> AsyncGenerator[Dict[str, Any], None]:
        """发起对话，SSE流式输出"""
        # 单用户串行锁
        if not session_service.acquire_lock(user_id):
            raise SessionLockedError("您有一个正在进行的任务，请等待完成")

        try:
            session = session_service.get_by_uuid(db, session_uuid)
            session_service.update_status(db, session_uuid, SessionStatus.ACTIVE,
                                           current_stage=AgentStage.INTENT_RECOGNITION.value)

            # 保存用户消息
            long_term_memory.save_message(db, session.id, "user", message)

            # 加载上传文件信息（MVP简化，实际应从DB查询）
            uploaded_files = []
            if file_uuids:
                from domain.entities import FileRecord
                for f_uuid in file_uuids:
                    fr = db.query(FileRecord).filter(FileRecord.file_uuid == f_uuid).first()
                    if fr:
                        uploaded_files.append({
                            "file_uuid": fr.file_uuid,
                            "filename": fr.filename,
                            "path": fr.storage_path,
                            "file_type": fr.file_type,
                        })

            # 执行Agent
            assistant_content = ""
            async for event in agent_executor.run(
                session_id=session_uuid,
                user_id=str(user_id),
                user_query=message,
                uploaded_files=uploaded_files,
            ):
                event_type = event.get("type")

                if event_type == "stage_change":
                    session_service.update_status(db, session_uuid, SessionStatus.ACTIVE,
                                                   current_stage=event.get("stage", ""))

                if event_type == "node_update":
                    data = event.get("data", {})
                    if isinstance(data, dict):
                        if "analysis_result" in data and data["analysis_result"]:
                            summary = data["analysis_result"].get("summary", "")
                            if summary:
                                assistant_content += f"\n\n分析摘要：{summary}"
                        if "report_file_path" in data and data["report_file_path"]:
                            assistant_content += f"\n\n报表已生成：{data['report_file_path']}"
                        if "forward_result" in data and data["forward_result"]:
                            assistant_content += f"\n\n转发结果：{json.dumps(data['forward_result'], ensure_ascii=False)}"

                yield event

            # 保存助手消息
            if not assistant_content:
                assistant_content = "任务已完成"
            long_term_memory.save_message(db, session.id, "assistant", assistant_content)

            # 更新会话状态
            final_status = SessionStatus.COMPLETED
            session_service.update_status(db, session_uuid, final_status)

        except SessionLockedError:
            raise
        except Exception as e:
            logger.error("chat_service.error", error=str(e))
            session_service.update_status(db, session_uuid, SessionStatus.FAILED, error_message=str(e))
            yield {"type": "error", "message": str(e)}
        finally:
            session_service.release_lock(user_id)

    async def resume(self, db: Session, user_id: int, session_uuid: str,
                     interrupt_type: str, decision: Dict) -> AsyncGenerator[Dict, None]:
        """从人机回环恢复执行"""
        if not session_service.acquire_lock(user_id):
            raise SessionLockedError("您有一个正在进行的任务，请等待完成")

        try:
            session = session_service.get_by_uuid(db, session_uuid)
            session_service.update_status(db, session_uuid, SessionStatus.ACTIVE)

            async for event in agent_executor.resume(
                session_id=session_uuid,
                user_id=str(user_id),
                decision=decision,
            ):
                event_type = event.get("type")
                if event_type == "stage_change":
                    session_service.update_status(db, session_uuid, SessionStatus.ACTIVE,
                                                   current_stage=event.get("stage", ""))
                yield event

            session_service.update_status(db, session_uuid, SessionStatus.COMPLETED)

        except Exception as e:
            logger.error("chat_service.resume.error", error=str(e))
            session_service.update_status(db, session_uuid, SessionStatus.FAILED, error_message=str(e))
            yield {"type": "error", "message": str(e)}
        finally:
            session_service.release_lock(user_id)


chat_service = ChatService()
