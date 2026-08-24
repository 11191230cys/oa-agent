import json
import os
from agent.state import ReportAgentState
from domain.enums import AgentStage
from tools.report_generation.smart_report_tools import GenerateReportTool
import structlog

logger = structlog.get_logger()


def report_generation_node(state: ReportAgentState) -> dict:
    """根据分析结果生成PPT报表（使用增强版智能渲染器）"""
    logger.info("node.report_generation.start", session_id=state["session_id"])

    analysis_result = state.get("analysis_result", {})
    requirements = state.get("extracted_requirements", {})
    title = requirements.get("topic", "数据分析报表")
    data_sources = state.get("data_sources", [])
    data_file_path = data_sources[0].get("path", "") if data_sources else ""

    if not analysis_result:
        return {
            "current_stage": AgentStage.REPORT_GENERATION.value,
            "error": {"code": "NO_ANALYSIS", "message": "没有分析结果，无法生成报表"},
        }

    try:
        # 使用增强版智能报表生成工具
        tool = GenerateReportTool()
        result_str = tool.execute(
            analysis_result=json.dumps(analysis_result, ensure_ascii=False, default=str),
            title=title,
            scheme_name="business_blue",  # 默认商务蓝，后续可支持用户选择
            author="报表Agent",
            data_file_path=data_file_path,
        )
        result = json.loads(result_str)
        ppt_path = result.get("presentation_path", "")

        logger.info("node.report_generation.done",
                    path=ppt_path, slides=result.get("slide_count", 0),
                    size=result.get("file_size", 0))

        return {
            "report_file_path": ppt_path,
            "report_preview_url": f"/api/v1/reports/download/{os.path.basename(ppt_path)}",
            "current_stage": AgentStage.REPORT_GENERATION.value,
            "metadata": {
                "slide_count": result.get("slide_count", 0),
                "file_size": result.get("file_size", 0),
                "title": title,
                "color_scheme": result.get("color_scheme", "business_blue"),
            },
        }

    except Exception as e:
        logger.error("node.report_generation.error", error=str(e))
        return {
            "current_stage": AgentStage.REPORT_GENERATION.value,
            "error": {"code": "REPORT_GEN_FAILED", "message": str(e)},
        }
