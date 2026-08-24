from langgraph.graph import StateGraph, START, END
from agent.state import ReportAgentState
from agent.nodes.intent import intent_recognition_node
from agent.nodes.data_collection import data_collection_node
from agent.nodes.data_analysis import data_analysis_node
from agent.nodes.data_confirmation import data_confirmation_node
from agent.nodes.report_generation import report_generation_node
from agent.nodes.report_preview import report_preview_node
from agent.nodes.channel_forward import channel_forward_node
from agent.nodes.chat_response import chat_response_node
from agent.nodes.terminal import completed_node, failed_node
from infrastructure.redis import get_redis_saver
from domain.enums import AgentStage, IntentType


def _route_after_intent(state: ReportAgentState) -> str:
    intent = state.get("intent")
    if intent == IntentType.REPORT_GENERATION.value:
        return AgentStage.DATA_COLLECTION.value
    elif intent in (IntentType.DATA_QUERY.value, IntentType.CHAT.value):
        return "chat_response"
    else:
        return AgentStage.FAILED.value


def _route_after_data_confirm(state: ReportAgentState) -> str:
    if state.get("analysis_confirmed") is True:
        return AgentStage.REPORT_GENERATION.value
    elif state.get("analysis_feedback"):
        return AgentStage.DATA_ANALYSIS.value
    else:
        return AgentStage.DATA_COLLECTION.value


def _route_after_report_preview(state: ReportAgentState) -> str:
    if state.get("report_confirmed") is True:
        return AgentStage.CHANNEL_FORWARD.value
    elif state.get("report_feedback"):
        feedback = state["report_feedback"].lower()
        if "数据" in feedback or "分析" in feedback:
            return AgentStage.DATA_ANALYSIS.value
        return AgentStage.REPORT_GENERATION.value
    return AgentStage.REPORT_GENERATION.value


def build_graph():
    builder = StateGraph(ReportAgentState)

    builder.add_node(AgentStage.INTENT_RECOGNITION.value, intent_recognition_node)
    builder.add_node("chat_response", chat_response_node)
    builder.add_node(AgentStage.DATA_COLLECTION.value, data_collection_node)
    builder.add_node(AgentStage.DATA_ANALYSIS.value, data_analysis_node)
    builder.add_node(AgentStage.DATA_CONFIRMATION.value, data_confirmation_node)
    builder.add_node(AgentStage.REPORT_GENERATION.value, report_generation_node)
    builder.add_node(AgentStage.REPORT_PREVIEW.value, report_preview_node)
    builder.add_node(AgentStage.CHANNEL_FORWARD.value, channel_forward_node)
    builder.add_node(AgentStage.COMPLETED.value, completed_node)
    builder.add_node(AgentStage.FAILED.value, failed_node)

    builder.add_edge(START, AgentStage.INTENT_RECOGNITION.value)

    builder.add_conditional_edges(
        AgentStage.INTENT_RECOGNITION.value,
        _route_after_intent,
        {
            "chat_response": "chat_response",
            AgentStage.DATA_COLLECTION.value: AgentStage.DATA_COLLECTION.value,
            AgentStage.FAILED.value: AgentStage.FAILED.value,
        },
    )

    builder.add_edge("chat_response", AgentStage.COMPLETED.value)

    builder.add_edge(AgentStage.DATA_COLLECTION.value, AgentStage.DATA_ANALYSIS.value)
    builder.add_edge(AgentStage.DATA_ANALYSIS.value, AgentStage.DATA_CONFIRMATION.value)

    builder.add_conditional_edges(
        AgentStage.DATA_CONFIRMATION.value,
        _route_after_data_confirm,
        {
            AgentStage.REPORT_GENERATION.value: AgentStage.REPORT_GENERATION.value,
            AgentStage.DATA_ANALYSIS.value: AgentStage.DATA_ANALYSIS.value,
            AgentStage.DATA_COLLECTION.value: AgentStage.DATA_COLLECTION.value,
        },
    )

    builder.add_edge(AgentStage.REPORT_GENERATION.value, AgentStage.REPORT_PREVIEW.value)

    builder.add_conditional_edges(
        AgentStage.REPORT_PREVIEW.value,
        _route_after_report_preview,
        {
            AgentStage.CHANNEL_FORWARD.value: AgentStage.CHANNEL_FORWARD.value,
            AgentStage.REPORT_GENERATION.value: AgentStage.REPORT_GENERATION.value,
            AgentStage.DATA_ANALYSIS.value: AgentStage.DATA_ANALYSIS.value,
        },
    )

    builder.add_edge(AgentStage.CHANNEL_FORWARD.value, AgentStage.COMPLETED.value)
    builder.add_edge(AgentStage.COMPLETED.value, END)
    builder.add_edge(AgentStage.FAILED.value, END)

    checkpointer = get_redis_saver()
    if not checkpointer:
        # Redis不可用时降级为内存checkpoint（支持人机回环，重启后状态丢失）
        from langgraph.checkpoint.memory import MemorySaver
        checkpointer = MemorySaver()
    graph = builder.compile(checkpointer=checkpointer)

    return graph


agent_graph = build_graph()
