import os
import json
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from tools.base import BaseAgentTool
from infrastructure.config import settings


class CreatePresentationInput(BaseModel):
    title: str = Field(description="演示文稿标题")
    template_path: Optional[str] = Field(default=None, description="模板文件路径，不填使用默认空白模板")


class AddSlideInput(BaseModel):
    presentation_path: str = Field(description="已存在的PPT文件路径")
    layout_index: int = Field(default=0, description="版式索引")
    title: str = Field(default="", description="幻灯片标题")
    content: str = Field(default="", description="正文内容，支持换行")
    table_data: Optional[str] = Field(default=None, description="表格数据JSON：{\"headers\":[],\"rows\":[[...]]}")
    image_path: Optional[str] = Field(default=None, description="插入的图片路径")


class CreatePresentationTool(BaseAgentTool):
    name: str = "create_presentation"
    description: str = "创建新的PPT演示文稿，返回文件路径"
    args_schema: type = CreatePresentationInput

    def execute(self, title: str, template_path: str = None) -> str:
        os.makedirs(settings.storage_report_dir, exist_ok=True)
        if template_path and os.path.exists(template_path):
            prs = Presentation(template_path)
        else:
            prs = Presentation()
            # 默认16:9
            prs.slide_width = Inches(13.333)
            prs.slide_height = Inches(7.5)

        # 标题页
        slide_layout = prs.slide_layouts[0] if len(prs.slide_layouts) > 0 else prs.slide_layouts[6]
        slide = prs.slides.add_slide(slide_layout)
        if slide.shapes.title:
            slide.shapes.title.text = title
        else:
            txBox = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(11), Inches(1.5))
            tf = txBox.text_frame
            tf.text = title
            tf.paragraphs[0].font.size = Pt(44)
            tf.paragraphs[0].font.bold = True
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        output_path = os.path.join(settings.storage_report_dir, f"report_{abs(hash(title))}.pptx")
        prs.save(output_path)
        return json.dumps({"presentation_path": output_path, "title": title, "slide_count": 1}, ensure_ascii=False)


class AddSlideTool(BaseAgentTool):
    name: str = "add_slide"
    description: str = "向已有PPT添加幻灯片，支持标题、正文、表格、图片"
    args_schema: type = AddSlideInput

    def execute(self, presentation_path: str, layout_index: int = 0,
                title: str = "", content: str = "", table_data: str = None,
                image_path: str = None) -> str:
        prs = Presentation(presentation_path)
        layout = prs.slide_layouts[min(layout_index, len(prs.slide_layouts) - 1)]
        slide = prs.slides.add_slide(layout)

        # 标题
        if slide.shapes.title and title:
            slide.shapes.title.text = title

        # 正文
        if content:
            body = None
            for shape in slide.placeholders:
                if shape.placeholder_format.idx == 1:
                    body = shape
                    break
            if body:
                tf = body.text_frame
                tf.text = content
            else:
                txBox = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.5), Inches(5))
                txBox.text_frame.text = content

        # 表格
        if table_data:
            data = json.loads(table_data)
            headers = data.get("headers", [])
            rows = data.get("rows", [])
            if headers and rows:
                n_rows = len(rows) + 1
                n_cols = len(headers)
                left = Inches(0.8)
                top = Inches(2.5)
                width = Inches(11.5)
                height = Inches(0.5 * n_rows)
                table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
                table = table_shape.table
                for j, h in enumerate(headers):
                    cell = table.cell(0, j)
                    cell.text = str(h)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
                    for p in cell.text_frame.paragraphs:
                        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                        p.font.bold = True
                for i, row in enumerate(rows):
                    for j, val in enumerate(row):
                        if j < n_cols:
                            table.cell(i + 1, j).text = str(val)

        # 图片
        if image_path and os.path.exists(image_path):
            slide.shapes.add_picture(image_path, Inches(3), Inches(2), width=Inches(7))

        prs.save(presentation_path)
        return json.dumps({
            "presentation_path": presentation_path,
            "slide_count": len(prs.slides),
            "added_title": title,
        }, ensure_ascii=False)
