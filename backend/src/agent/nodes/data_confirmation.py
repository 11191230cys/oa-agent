from langgraph.types import interrupt, Command
from agent.state import ReportAgentState
from domain.enums import AgentStage
import structlog

logger = structlog.get_logger()


def data_confirmation_node(state: ReportAgentState) -> Command:
    """数据确认节点：中断等待用户确认分析结果"""
    logger.info("node.data_confirmation.interrupt", session_id=state["session_id"])

    user_decision = interrupt({
        "type": "data_confirmation",
        "stage": AgentStage.DATA_CONFIRMATION.value,
        "message": "请确认以下数据分析结果是否正确",
        "analysis_result": state.get("analysis_result"),
        "data_preview": state.get("data_preview"),
        "data_quality_issues": state.get("data_quality_issues", []),
        "options": [
            {"action": "confirm", "label": "确认无误，生成报表"},
            {"action": "reanalyze", "label": "修改分析条件，重新分析"},
            {"action": "change_data", "label": "更换数据源"},
        ],
    })

    action = user_decision.get("action", "confirm")
    feedback = user_decision.get("feedback", "")

    logger.info("node.data_confirmation.resume", action=action, session_id=state["session_id"])

    if action == "confirm":
        return Command(
            update={"analysis_confirmed": True, "analysis_feedback": None},
            goto=AgentStage.REPORT_GENERATION.value,
        )
    elif action == "reanalyze":
        return Command(
            update={"analysis_confirmed": False, "analysis_feedback": feedback},
            goto=AgentStage.DATA_ANALYSIS.value,
        )
    else:
        return Command(
            update={"analysis_confirmed": False, "data_sources": [], "analysis_result": None},
            goto=AgentStage.DATA_COLLECTION.value,
        )
