"""
增强版 PPT 生成工具
封装智能内容渲染器为 LangChain Tool，供 Agent 调用
"""
import json
from typing import Optional
from pydantic import BaseModel, Field
from tools.base import BaseAgentTool
from tools.report_generation.content_renderer_v2 import smart_renderer
from tools.report_generation.style_manager import StyleManager


class GenerateReportInput(BaseModel):
    analysis_result: str = Field(description="分析结果JSON字符串，包含summary/key_findings/tables/charts/kpis等字段")
    title: str = Field(description="报表标题")
    scheme_name: str = Field(default="business_blue", description="配色方案：business_blue/tech_green/elegant_purple/minimal_gray")
    author: str = Field(default="", description="作者名称")
    data_file_path: str = Field(default="", description="原始数据文件路径，用于自动生成图表")


class GenerateReportTool(BaseAgentTool):
    """增强版报表生成工具：智能版式 + 自动图表 + 统一样式"""
    name: str = "generate_smart_report"
    description: str = "根据分析结果智能生成专业PPT报表，自动选择版式、生成图表、应用统一样式。支持4种配色方案。"
    args_schema: type = GenerateReportInput

    def execute(self, analysis_result: str, title: str, scheme_name: str = "business_blue",
                author: str = "", data_file_path: str = "") -> str:
        # 解析分析结果
        try:
            result_data = json.loads(analysis_result)
        except json.JSONDecodeError:
            result_data = {"summary": analysis_result, "key_findings": []}

        # 创建样式管理器
        style = StyleManager(scheme_name=scheme_name)

        # 使用智能渲染器生成报表
        renderer = type(smart_renderer)(style_manager=style)
        output_path = renderer.render(
            analysis_result=result_data,
            title=title,
            author=author,
            data_file_path=data_file_path if data_file_path else None,
        )

        from pptx import Presentation
        prs = Presentation(output_path)
        import os
        file_size = os.path.getsize(output_path)

        return json.dumps({
            "success": True,
            "presentation_path": output_path,
            "title": title,
            "slide_count": len(prs.slides),
            "file_size": file_size,
            "color_scheme": scheme_name,
            "message": f"报表生成成功，共{len(prs.slides)}页",
        }, ensure_ascii=False)


class ListColorSchemesTool(BaseAgentTool):
    """列出可用配色方案"""
    name: str = "list_color_schemes"
    description: str = "列出所有可用的PPT配色方案名称"

    def execute(self, **kwargs) -> str:
        schemes = StyleManager.list_schemes()
        return json.dumps({"schemes": schemes}, ensure_ascii=False)
