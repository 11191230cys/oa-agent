import json
from langchain_core.messages import SystemMessage, HumanMessage
from agent.state import ReportAgentState
from infrastructure.llm.factory import get_chat_llm
from agent.prompts.intent_prompt import INTENT_SYSTEM_PROMPT
from domain.enums import IntentType, AgentStage
import structlog

logger = structlog.get_logger()


def intent_recognition_node(state: ReportAgentState) -> dict:
    """识别用户意图，提取报表需求"""
    logger.info("node.intent.start", session_id=state["session_id"])

    llm = get_chat_llm()
    messages = [
        SystemMessage(content=INTENT_SYSTEM_PROMPT),
        HumanMessage(content=state["user_query"]),
    ]

    response = llm.invoke(messages)
    content = response.content if hasattr(response, "content") else str(response)
    logger.debug("node.intent.response", content=content)

    try:
        result = json.loads(content.strip().strip("```json").strip("```"))
    except (json.JSONDecodeError, AttributeError):
        result = {"intent": IntentType.UNKNOWN.value, "confidence": 0.0, "requirements": {}}

    return {
        "intent": result.get("intent", IntentType.UNKNOWN.value),
        "intent_confidence": result.get("confidence", 0.0),
        "extracted_requirements": result.get("requirements", {}),
        "current_stage": AgentStage.INTENT_RECOGNITION.value,
    }
