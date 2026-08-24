from typing import TypedDict, List, Dict, Optional, Annotated
from langgraph.graph.message import add_messages


def merge_list(existing: Optional[List], new: Optional[List]) -> List:
    if existing is None:
        existing = []
    if new is None:
        new = []
    return existing + new


def update_dict(existing: Optional[Dict], new: Optional[Dict]) -> Dict:
    if existing is None:
        existing = {}
    if new is None:
        new = {}
    return {**existing, **new}


class ReportAgentState(TypedDict):
    # 会话标识
    session_id: str
    user_id: str
    thread_id: str

    # 用户输入
    user_query: str
    uploaded_files: Annotated[List[Dict], merge_list]
    conversation_history: Annotated[List[Dict], add_messages]

    # 意图识别
    intent: str
    intent_confidence: float
    extracted_requirements: Dict

    # 数据阶段
    data_sources: Annotated[List[Dict], merge_list]
    data_preview: Optional[Dict]
    data_quality_issues: Annotated[List[str], merge_list]

    # 分析阶段
    analysis_result: Optional[Dict]
    analysis_confirmed: Optional[bool]
    analysis_feedback: Optional[str]

    # 报表阶段
    report_template_id: Optional[str]
    report_file_path: Optional[str]
    report_preview_url: Optional[str]
    report_confirmed: Optional[bool]
    report_feedback: Optional[str]

    # 转发阶段
    forward_channels: Annotated[List[Dict], merge_list]
    forward_result: Optional[Dict]

    # 聊天回复（chat意图时生成）
    chat_response: Optional[str]

    # 系统
    current_stage: str
    error: Optional[Dict]
    metadata: Annotated[Dict, update_dict]
