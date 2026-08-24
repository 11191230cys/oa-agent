"""
智能内容渲染器
根据分析结果自动选择版式，生成完整专业报表
支持：标题页、目录、摘要、KPI卡片、数据表格、图表、关键发现、结尾
"""
import os
import json
from typing import Dict, List, Any, Optional
import pandas as pd
from tools.report_generation.pptx_builder_v2 import PptxBuilder
from tools.report_generation.chart_renderer import ChartRenderer, chart_renderer
from tools.report_generation.style_manager import StyleManager, default_style
from infrastructure.config import settings


class SmartContentRenderer:
    """智能内容渲染器"""

    def __init__(self, style_manager: StyleManager = None, chart_renderer: ChartRenderer = None):
        self.style = style_manager or default_style
        self.charts = chart_renderer or chart_renderer

    def render(self, analysis_result: Dict[str, Any], title: str,
               template_path: str = None, author: str = "",
               data_file_path: str = None) -> str:
        """
        根据分析结果智能生成完整报表
        返回生成的PPT文件路径
        """
        builder = PptxBuilder(style_manager=self.style, template_path=template_path)

        # 1. 标题页
        subtitle = analysis_result.get("subtitle", "数据分析报告")
        from datetime import datetime
        date_str = datetime.now().strftime("%Y年%m月%d日")
        builder.add_title_slide(title=title, subtitle=subtitle, author=author, date=date_str)

        # 2. 收集内容，自动生成目录
        toc_items = []
        if analysis_result.get("summary"):
            toc_items.append("分析摘要")
        if analysis_result.get("kpis") or self._extract_kpis(analysis_result):
            toc_items.append("核心指标")
        if analysis_result.get("tables"):
            toc_items.append("数据明细")
        if analysis_result.get("charts") or data_file_path:
            toc_items.append("数据图表")
        if analysis_result.get("key_findings"):
            toc_items.append("关键发现")
        toc_items.append("总结与建议")

        if len(toc_items) > 1:
            builder.add_toc_slide(toc_items)

        page_num = 2

        # 3. 分析摘要页
        summary = analysis_result.get("summary", "")
        if summary:
            bullets = analysis_result.get("summary_bullets", [])
            builder.add_content_slide("分析摘要", summary, bullets=bullets, page_num=page_num)
            page_num += 1

        # 4. KPI 卡片页
        kpis = analysis_result.get("kpis") or self._extract_kpis(analysis_result)
        if kpis:
            builder.add_kpi_slide("核心指标", kpis, page_num=page_num)
            page_num += 1

        # 5. 数据表格页
        tables = analysis_result.get("tables", [])
        for table in tables[:3]:  # 最多3个表格页
            headers = table.get("headers", [])
            rows = table.get("rows", [])
            if headers and rows:
                table_title = table.get("name", "数据明细")
                builder.add_table_slide(table_title, headers, rows[:15],
                                        caption=f"共 {len(rows)} 行数据，显示前15行" if len(rows) > 15 else "",
                                        page_num=page_num)
                page_num += 1

        # 6. 图表页（自动生成 + 已有图表）
        chart_images = []

        # 从数据文件自动生成图表
        if data_file_path and os.path.exists(data_file_path):
            auto_charts = self._auto_generate_charts(data_file_path, title)
            chart_images.extend(auto_charts)

        # 已有图表路径
        for chart in analysis_result.get("charts", []):
            path = chart.get("path", "")
            if path and os.path.exists(path):
                chart_images.append({"title": chart.get("title", "数据图表"), "path": path})

        for i, chart in enumerate(chart_images[:4]):  # 最多4个图表页
            builder.add_chart_slide(chart.get("title", f"图表 {i+1}"),
                                    chart["path"], page_num=page_num)
            page_num += 1

        # 7. 关键发现页
        findings = analysis_result.get("key_findings", [])
        if findings:
            # 分两栏显示发现
            mid = len(findings) // 2
            left_findings = findings[:mid]
            right_findings = findings[mid:]
            left_text = "\n\n".join([f"▸  {f}" for f in left_findings])
            right_text = "\n\n".join([f"▸  {f}" for f in right_findings])
            builder.add_two_column_slide("关键发现",
                                         "核心洞察", left_text,
                                         "补充发现", right_text,
                                         page_num=page_num)
            page_num += 1

        # 8. 总结与建议页
        conclusions = analysis_result.get("conclusions", [])
        recommendations = analysis_result.get("recommendations", [])
        if not conclusions and not recommendations:
            conclusions = [
                "数据整体趋势良好，核心指标稳步增长",
                "需关注异常波动项，建议深入分析原因",
            ]
            recommendations = [
                "建议建立常态化数据监控机制",
                "针对重点指标设置预警阈值",
                "定期生成分析报告供决策参考",
            ]

        concl_text = "\n\n".join([f"▸  {c}" for c in conclusions])
        rec_text = "\n\n".join([f"▸  {r}" for r in recommendations])
        builder.add_two_column_slide("总结与建议",
                                     "核心结论", concl_text,
                                     "行动建议", rec_text,
                                     page_num=page_num)

        # 9. 结尾页
        builder.add_closing_slide()

        # 保存
        output_dir = settings.storage_report_dir
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"report_{abs(hash(title + str(pd.Timestamp.now())))}.pptx")
        builder.save(output_path)

        return output_path

    def _extract_kpis(self, analysis_result: Dict) -> List[Dict]:
        """从分析结果中提取KPI"""
        kpis = analysis_result.get("kpis", [])
        if kpis:
            return kpis

        # 从统计数据中提取
        stats = analysis_result.get("statistics", {})
        if stats:
            extracted = []
            for key, value in list(stats.items())[:4]:
                if isinstance(value, (int, float)):
                    extracted.append({
                        "label": key,
                        "value": f"{value:,.0f}" if value >= 1000 else f"{value:.2f}",
                        "subtitle": "统计值",
                    })
            return extracted
        return []

    def _auto_generate_charts(self, data_file_path: str, title: str) -> List[Dict]:
        """从数据文件自动生成图表"""
        charts = []
        try:
            if data_file_path.endswith(".csv"):
                df = pd.read_csv(data_file_path)
            elif data_file_path.endswith((".xlsx", ".xls")):
                df = pd.read_excel(data_file_path)
            else:
                return charts

            # 识别列类型
            numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
            cat_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c]) and df[c].nunique() < 20]

            if not numeric_cols:
                return charts

            # 1. 柱状图：第一个分类列 vs 第一个数值列
            if cat_cols:
                agg = df.groupby(cat_cols[0])[numeric_cols[0]].sum().sort_values(ascending=False).head(10)
                chart_path = self.charts.bar_chart(
                    categories=agg.index.tolist(),
                    values=agg.values.tolist(),
                    title=f"{numeric_cols[0]}按{cat_cols[0]}分布",
                    y_label=numeric_cols[0],
                )
                charts.append({"title": f"{numeric_cols[0]}按{cat_cols[0]}分布", "path": chart_path})

            # 2. 饼图：占比分析
            if cat_cols and len(df) > 0:
                pie_data = df[cat_cols[0]].value_counts().head(8)
                chart_path = self.charts.pie_chart(
                    labels=pie_data.index.tolist(),
                    values=pie_data.values.tolist(),
                    title=f"{cat_cols[0]}占比分布",
                )
                charts.append({"title": f"{cat_cols[0]}占比分布", "path": chart_path})

            # 3. 折线图（如果有日期列）
            date_col = None
            for col in df.columns:
                if pd.api.types.is_datetime64_any_dtype(df[col]):
                    date_col = col
                    break
                try:
                    pd.to_datetime(df[col], infer_datetime_format=True)
                    if df[col].nunique() > 3:
                        date_col = col
                        break
                except Exception:
                    continue

            if date_col and numeric_cols:
                try:
                    df[date_col] = pd.to_datetime(df[date_col])
                    trend = df.groupby(date_col)[numeric_cols[0]].sum().sort_index()
                    if len(trend) > 2:
                        chart_path = self.charts.line_chart(
                            x_data=trend.index.strftime("%m-%d").tolist(),
                            y_series={numeric_cols[0]: trend.values.tolist()},
                            title=f"{numeric_cols[0]}趋势变化",
                            x_label=date_col,
                            y_label=numeric_cols[0],
                        )
                        charts.append({"title": f"{numeric_cols[0]}趋势变化", "path": chart_path})
                except Exception:
                    pass

        except Exception as e:
            print(f"自动生成图表失败: {e}")

        return charts


# 全局智能渲染器
smart_renderer = SmartContentRenderer()
