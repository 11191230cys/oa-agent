from agent.state import ReportAgentState
from domain.enums import AgentStage
import structlog

logger = structlog.get_logger()


def completed_node(state: ReportAgentState) -> dict:
    """完成节点：记录最终状态"""
    logger.info("node.completed", session_id=state["session_id"])
    return {
        "current_stage": AgentStage.COMPLETED.value,
        "metadata": {"completed": True},
    }


def failed_node(state: ReportAgentState) -> dict:
    """失败节点：记录错误"""
    error = state.get("error", {"message": "未知错误"})
    logger.error("node.failed", session_id=state["session_id"], error=error)
    return {
        "current_stage": AgentStage.FAILED.value,
        "error": error,
    }
