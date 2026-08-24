import json
import os
from agent.state import ReportAgentState
from domain.enums import AgentStage
from tools.data_analysis.pandas_tools import DescribeStatsTool, AggregateDataFrameTool
from tools.data_analysis.chart_tools import GenerateChartTool
from infrastructure.llm.factory import get_chat_llm
from langchain_core.messages import SystemMessage, HumanMessage
import structlog

logger = structlog.get_logger()


ANALYSIS_SUMMARY_PROMPT = """你是一个专业的数据分析师。根据以下数据统计结果，生成一份简洁的分析报告。

输出JSON格式：
{
  "summary": "分析摘要（2-3句话）",
  "key_findings": ["关键发现1", "关键发现2", "关键发现3"],
  "tables": [{"name": "表名", "headers": [], "rows": []}],
  "charts": [{"title": "图表名", "path": "图片路径"}]
}

只输出JSON，不要其他文字。
"""


def data_analysis_node(state: ReportAgentState) -> dict:
    """执行数据分析：直接调用工具 + LLM总结"""
    logger.info("node.data_analysis.start", session_id=state["session_id"])

    data_sources = state.get("data_sources", [])
    requirements = state.get("extracted_requirements", {})

    if not data_sources:
        return {
            "analysis_result": {"summary": "没有可用的数据文件", "key_findings": [], "tables": [], "charts": []},
            "current_stage": AgentStage.DATA_ANALYSIS.value,
            "error": {"code": "NO_DATA", "message": "没有可用的数据文件"},
        }

    try:
        primary_source = data_sources[0]
        file_path = primary_source.get("path", "")
        filename = primary_source.get("filename", "")

        # 1. 描述统计
        stats_tool = DescribeStatsTool()
        stats_result = stats_tool.execute(file_path=file_path)
        stats_data = json.loads(stats_result)

        # 2. 简单聚合（如果有数值列和分类列）
        aggregate_result = None
        columns = primary_source.get("columns", [])
        numeric_cols = [c for c, t in primary_source.get("dtypes", {}).items()
                        if t in ("int64", "float64", "int32", "float32")]
        cat_cols = [c for c in columns if c not in numeric_cols][:1]

        if cat_cols and numeric_cols:
            try:
                agg_tool = AggregateDataFrameTool()
                agg_result = agg_tool.execute(
                    file_path=file_path,
                    group_by=cat_cols,
                    agg_columns=[numeric_cols[0]],
                    agg_func="sum",
                )
                aggregate_result = json.loads(agg_result)
            except Exception as e:
                logger.warning("aggregate.failed", error=str(e))

        # 3. 生成图表
        chart_path = None
        if cat_cols and numeric_cols:
            try:
                chart_tool = GenerateChartTool()
                chart_result = chart_tool.execute(
                    file_path=file_path,
                    chart_type="bar",
                    x_column=cat_cols[0],
                    y_column=numeric_cols[0],
                    title=f"{filename} - {numeric_cols[0]}按{cat_cols[0]}分布",
                )
                chart_data = json.loads(chart_result)
                chart_path = chart_data.get("chart_path")
            except Exception as e:
                logger.warning("chart.failed", error=str(e))

        # 4. LLM总结
        llm = get_chat_llm()
        context = f"""
数据文件: {filename}
描述统计: {json.dumps(stats_data, ensure_ascii=False, default=str)[:2000]}
聚合结果: {json.dumps(aggregate_result, ensure_ascii=False, default=str)[:1000] if aggregate_result else '无'}
用户需求: {json.dumps(requirements, ensure_ascii=False)}
"""
        response = llm.invoke([
            SystemMessage(content=ANALYSIS_SUMMARY_PROMPT),
            HumanMessage(content=context),
        ])
        content = response.content if hasattr(response, "content") else str(response)

        try:
            analysis_result = json.loads(content.strip().strip("```json").strip("```"))
        except json.JSONDecodeError:
            analysis_result = {
                "summary": content[:500],
                "key_findings": [],
                "tables": [],
                "charts": [],
            }

        # 添加图表到结果
        if chart_path and os.path.exists(chart_path):
            if "charts" not in analysis_result:
                analysis_result["charts"] = []
            analysis_result["charts"].append({
                "title": f"{numeric_cols[0]}分布图表" if numeric_cols else "数据图表",
                "path": chart_path,
            })

        # 添加聚合表格
        if aggregate_result:
            if "tables" not in analysis_result:
                analysis_result["tables"] = []
            analysis_result["tables"].append({
                "name": f"按{cat_cols[0]}聚合",
                "headers": aggregate_result.get("columns", []),
                "rows": aggregate_result.get("rows", []),
            })

        logger.info("node.data_analysis.done", findings=len(analysis_result.get("key_findings", [])))

        return {
            "analysis_result": analysis_result,
            "current_stage": AgentStage.DATA_ANALYSIS.value,
        }

    except Exception as e:
        logger.error("node.data_analysis.error", error=str(e))
        return {
            "analysis_result": {"summary": f"分析失败: {str(e)}", "key_findings": [], "tables": [], "charts": []},
            "current_stage": AgentStage.DATA_ANALYSIS.value,
            "error": {"code": "ANALYSIS_FAILED", "message": str(e)},
        }
