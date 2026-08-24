"""聊天回复节点：当意图为chat时，生成LLM文字回复"""
from langchain_core.messages import SystemMessage, HumanMessage
from agent.state import ReportAgentState
from infrastructure.llm.factory import get_chat_llm
from domain.enums import AgentStage
import structlog

logger = structlog.get_logger()

CHAT_SYSTEM_PROMPT = """你是一个企业数据报表助手。用户可能会问你一些关于报表、数据、功能使用的问题，或者只是闲聊。
请用简洁、专业、友好的中文回答。
如果用户的需求是生成报表或分析数据，请引导用户提供数据文件并说明具体需求。
"""


def chat_response_node(state: ReportAgentState) -> dict:
    """生成聊天回复"""
    logger.info("node.chat_response.start", session_id=state["session_id"])

    llm = get_chat_llm()
    messages = [
        SystemMessage(content=CHAT_SYSTEM_PROMPT),
        HumanMessage(content=state["user_query"]),
    ]

    try:
        response = llm.invoke(messages)
        content = response.content if hasattr(response, "content") else str(response)
    except Exception as e:
        logger.error("node.chat_response.error", error=str(e))
        content = f"抱歉，生成回复时出错：{str(e)}"

    logger.info("node.chat_response.done", content_length=len(content))

    return {
        "chat_response": content,
        "current_stage": AgentStage.COMPLETED.value,
    }
