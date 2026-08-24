from typing import List, Dict
from langchain_core.tools import BaseTool
from domain.enums import AgentStage


def _get_data_analysis_tools() -> List[BaseTool]:
    from .data_analysis.pandas_tools import (
        FilterDataFrameTool, AggregateDataFrameTool, PivotTableTool,
        DescribeStatsTool, CorrelationTool,
    )
    from .data_analysis.chart_tools import GenerateChartTool
    return [
        FilterDataFrameTool(),
        AggregateDataFrameTool(),
        PivotTableTool(),
        GenerateChartTool(),
        DescribeStatsTool(),
        CorrelationTool(),
    ]


def _get_report_generation_tools() -> List[BaseTool]:
    from .report_generation.pptx_builder import CreatePresentationTool, AddSlideTool
    from .report_generation.content_renderer import RenderAnalysisToSlidesTool
    from .report_generation.smart_report_tools import GenerateReportTool, ListColorSchemesTool
    return [
        GenerateReportTool(),       # 增强版智能报表生成（推荐）
        ListColorSchemesTool(),     # 配色方案查询
        CreatePresentationTool(),   # 基础PPT创建
        AddSlideTool(),             # 基础幻灯片添加
        RenderAnalysisToSlidesTool(),  # 基础内容渲染
    ]


def _get_forward_tools() -> List[BaseTool]:
    from .forwarding.feishu import FeishuForwardTool
    from .forwarding.dingtalk import DingTalkForwardTool
    from .forwarding.email import EmailForwardTool
    return [
        FeishuForwardTool(),
        DingTalkForwardTool(),
        EmailForwardTool(),
    ]


_STAGE_TOOLS_CACHE: Dict[str, List[BaseTool]] = {}


def get_tools_for_stage(stage: str) -> List[BaseTool]:
    """根据Agent阶段获取可用工具集"""
    if stage not in _STAGE_TOOLS_CACHE:
        if stage == AgentStage.DATA_ANALYSIS.value:
            _STAGE_TOOLS_CACHE[stage] = _get_data_analysis_tools()
        elif stage == AgentStage.REPORT_GENERATION.value:
            _STAGE_TOOLS_CACHE[stage] = _get_report_generation_tools()
        elif stage == AgentStage.CHANNEL_FORWARD.value:
            _STAGE_TOOLS_CACHE[stage] = _get_forward_tools()
        else:
            _STAGE_TOOLS_CACHE[stage] = []
    return _STAGE_TOOLS_CACHE[stage]


def get_all_tools() -> List[BaseTool]:
    """获取所有工具"""
    return (
        _get_data_analysis_tools()
        + _get_report_generation_tools()
        + _get_forward_tools()
    )
