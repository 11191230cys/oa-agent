from langgraph.types import interrupt, Command
from agent.state import ReportAgentState
from domain.enums import AgentStage
import structlog

logger = structlog.get_logger()


def report_preview_node(state: ReportAgentState) -> Command:
    """报表预览确认节点：中断等待用户确认PPT"""
    logger.info("node.report_preview.interrupt", session_id=state["session_id"])

    user_decision = interrupt({
        "type": "report_preview",
        "stage": AgentStage.REPORT_PREVIEW.value,
        "message": "报表已生成，请预览并确认",
        "report_file_path": state.get("report_file_path"),
        "report_preview_url": state.get("report_preview_url"),
        "metadata": state.get("metadata", {}),
        "options": [
            {"action": "confirm", "label": "确认，进入转发"},
            {"action": "regenerate", "label": "修改后重新生成"},
            {"action": "back_to_analysis", "label": "返回修改数据分析"},
        ],
    })

    action = user_decision.get("action", "confirm")
    feedback = user_decision.get("feedback", "")

    logger.info("node.report_preview.resume", action=action, session_id=state["session_id"])

    if action == "confirm":
        return Command(
            update={"report_confirmed": True, "report_feedback": None},
            goto=AgentStage.CHANNEL_FORWARD.value,
        )
    elif action == "back_to_analysis":
        return Command(
            update={"report_confirmed": False, "report_feedback": feedback, "analysis_confirmed": False},
            goto=AgentStage.DATA_ANALYSIS.value,
        )
    else:
        return Command(
            update={"report_confirmed": False, "report_feedback": feedback},
            goto=AgentStage.REPORT_GENERATION.value,
        )
