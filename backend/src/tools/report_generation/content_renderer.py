import json
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from tools.base import BaseAgentTool
from tools.report_generation.pptx_builder import CreatePresentationTool, AddSlideTool
from infrastructure.config import settings


class RenderAnalysisToSlidesInput(BaseModel):
    analysis_result: str = Field(description="分析结果JSON，包含summary/key_findings/tables/charts")
    title: str = Field(description="报表标题")
    template_path: Optional[str] = Field(default=None, description="模板路径")


class RenderAnalysisToSlidesTool(BaseAgentTool):
    name: str = "render_analysis_to_slides"
    description: str = "将分析结果自动渲染为完整PPT报表（标题页+摘要+数据表格+图表页）"
    args_schema: type = RenderAnalysisToSlidesInput

    def execute(self, analysis_result: str, title: str, template_path: str = None) -> str:
        data = json.loads(analysis_result)
        creator = CreatePresentationTool()
        adder = AddSlideTool()

        # 1. 创建PPT（标题页）
        create_result = json.loads(creator.execute(title=title, template_path=template_path))
        ppt_path = create_result["presentation_path"]

        # 2. 摘要页
        summary = data.get("summary", "暂无摘要")
        adder.execute(
            presentation_path=ppt_path,
            layout_index=1,
            title="分析摘要",
            content=summary,
        )

        # 3. 关键发现页
        findings = data.get("key_findings", [])
        if findings:
            content = "\n".join([f"• {f}" for f in findings])
            adder.execute(
                presentation_path=ppt_path,
                layout_index=1,
                title="关键发现",
                content=content,
            )

        # 4. 数据表格页
        tables = data.get("tables", [])
        for i, table in enumerate(tables):
            adder.execute(
                presentation_path=ppt_path,
                layout_index=5,
                title=f"数据表 {i+1}: {table.get('name', '')}",
                table_data=json.dumps({"headers": table.get("headers", []), "rows": table.get("rows", [])}, ensure_ascii=False),
            )

        # 5. 图表页
        charts = data.get("charts", [])
        for i, chart in enumerate(charts):
            chart_path = chart.get("path", "")
            adder.execute(
                presentation_path=ppt_path,
                layout_index=5,
                title=f"图表 {i+1}: {chart.get('title', '')}",
                image_path=chart_path if chart_path else None,
            )

        from pptx import Presentation
        prs = Presentation(ppt_path)
        return json.dumps({
            "presentation_path": ppt_path,
            "title": title,
            "slide_count": len(prs.slides),
        }, ensure_ascii=False)
