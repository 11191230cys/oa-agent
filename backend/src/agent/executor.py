import json
from typing import AsyncGenerator, Dict, Any
from langchain_core.messages import HumanMessage
from agent.graph import agent_graph
from agent.state import ReportAgentState
from domain.enums import AgentStage
import structlog

logger = structlog.get_logger()


class AgentExecutor:
    """封装LangGraph执行，提供流式输出和回环恢复"""

    def __init__(self):
        self.graph = agent_graph

    def _build_config(self, thread_id: str) -> Dict:
        return {"configurable": {"thread_id": thread_id}}

    def _initial_state(self, session_id: str, user_id: str, user_query: str,
                       uploaded_files: list = None) -> ReportAgentState:
        thread_id = f"{user_id}:{session_id}"
        return {
            "session_id": session_id,
            "user_id": user_id,
            "thread_id": thread_id,
            "user_query": user_query,
            "uploaded_files": uploaded_files or [],
            "conversation_history": [HumanMessage(content=user_query)],
            "intent": "",
            "intent_confidence": 0.0,
            "extracted_requirements": {},
            "data_sources": [],
            "data_preview": None,
            "data_quality_issues": [],
            "analysis_result": None,
            "analysis_confirmed": None,
            "analysis_feedback": None,
            "report_template_id": None,
            "report_file_path": None,
            "report_preview_url": None,
            "report_confirmed": None,
            "report_feedback": None,
            "forward_channels": [],
            "forward_result": None,
            "chat_response": None,
            "current_stage": AgentStage.INTENT_RECOGNITION.value,
            "error": None,
            "metadata": {},
        }

    async def run(self, session_id: str, user_id: str, user_query: str,
                  uploaded_files: list = None) -> AsyncGenerator[Dict[str, Any], None]:
        """启动Agent执行，流式产出事件"""
        thread_id = f"{user_id}:{session_id}"
        config = self._build_config(thread_id)
        initial_state = self._initial_state(session_id, user_id, user_query, uploaded_files)

        try:
            async for event in self.graph.astream(initial_state, config, stream_mode="updates"):
                for node_name, node_output in event.items():
                    yield {"type": "node_update", "node": node_name, "data": node_output}
                    if isinstance(node_output, dict):
                        if "current_stage" in node_output:
                            yield {"type": "stage_change", "stage": node_output["current_stage"]}
                        # chat回复内容作为token事件发送给前端
                        if "chat_response" in node_output:
                            yield {"type": "token", "data": {"content": node_output["chat_response"]}}
            yield {"type": "complete"}
        except Exception as e:
            logger.error("agent.executor.error", error=str(e))
            yield {"type": "error", "message": str(e)}

    async def resume(self, session_id: str, user_id: str, decision: Dict) -> AsyncGenerator[Dict, None]:
        """从interrupt恢复执行"""
        from langgraph.types import Command

        thread_id = f"{user_id}:{session_id}"
        config = self._build_config(thread_id)

        try:
            async for event in self.graph.astream(
                Command(resume=decision), config, stream_mode="updates"
            ):
                for node_name, node_output in event.items():
                    yield {"type": "node_update", "node": node_name, "data": node_output}
                    if isinstance(node_output, dict) and "current_stage" in node_output:
                        yield {"type": "stage_change", "stage": node_output["current_stage"]}
            yield {"type": "complete"}
        except Exception as e:
            logger.error("agent.executor.resume.error", error=str(e))
            yield {"type": "error", "message": str(e)}


agent_executor = AgentExecutor()
