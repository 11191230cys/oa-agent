import json
import os
from agent.state import ReportAgentState
from domain.enums import AgentStage, ChannelType
from tools.registry import get_tools_for_stage
import structlog

logger = structlog.get_logger()


def channel_forward_node(state: ReportAgentState) -> dict:
    """根据配置调用转发工具发送报表"""
    logger.info("node.channel_forward.start", session_id=state["session_id"])

    report_path = state.get("report_file_path", "")
    channels = state.get("forward_channels", [])
    requirements = state.get("extracted_requirements", {})
    title = requirements.get("topic", "数据分析报表")

    if not report_path or not os.path.exists(report_path):
        return {
            "current_stage": AgentStage.CHANNEL_FORWARD.value,
            "error": {"code": "NO_REPORT", "message": "报表文件不存在"},
            "forward_result": {"success": False, "error": "报表文件不存在"},
        }

    if not channels:
        # MVP：如果没有指定渠道，记录为本地保存完成
        return {
            "current_stage": AgentStage.CHANNEL_FORWARD.value,
            "forward_result": {
                "success": True,
                "message": "报表已生成并保存到本地，未配置转发渠道",
                "report_path": report_path,
                "channels": [],
            },
        }

    tools = get_tools_for_stage(AgentStage.CHANNEL_FORWARD.value)
    tool_map = {t.name: t for t in tools}

    results = []
    for ch in channels:
        ch_type = ch.get("type", "")
        target = ch.get("target", "")
        message = ch.get("message", "")

        tool_name_map = {
            ChannelType.FEISHU.value: "feishu_forward",
            ChannelType.DINGTALK.value: "dingtalk_forward",
            ChannelType.EMAIL.value: "email_forward",
        }
        tool_name = tool_name_map.get(ch_type)

        if not tool_name or tool_name not in tool_map:
            results.append({"channel": ch_type, "success": False, "error": "不支持的渠道"})
            continue

        try:
            tool = tool_map[tool_name]
            result_str = tool.execute(
                file_path=report_path,
                target=target,
                title=title,
                message=message,
            )
            results.append(json.loads(result_str))
        except Exception as e:
            results.append({"channel": ch_type, "success": False, "error": str(e)})

    all_success = all(r.get("success", False) for r in results)

    logger.info("node.channel_forward.done", total=len(results), success=all_success)

    return {
        "current_stage": AgentStage.CHANNEL_FORWARD.value,
        "forward_result": {
            "success": all_success,
            "total": len(results),
            "results": results,
        },
    }
