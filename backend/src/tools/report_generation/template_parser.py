import json
from typing import Dict, List
from pptx import Presentation
from pptx.util import Emu


class TemplateParser:
    """解析PPT模板，提取版式、占位符、主题信息"""

    def parse(self, template_path: str) -> Dict:
        prs = Presentation(template_path)
        layouts = []

        for idx, layout in enumerate(prs.slide_layouts):
            placeholders = []
            for ph in layout.placeholders:
                placeholders.append({
                    "idx": ph.placeholder_format.idx,
                    "name": ph.name,
                    "type": str(ph.placeholder_format.type),
                    "left": ph.left,
                    "top": ph.top,
                    "width": ph.width,
                    "height": ph.height,
                })
            layouts.append({
                "layout_index": idx,
                "layout_name": layout.name,
                "placeholder_count": len(placeholders),
                "placeholders": placeholders,
            })

        # 提取主题色（从第一个幻灯片的背景或形状）
        theme_color = ""
        font_family = ""
        if prs.slides:
            slide = prs.slides[0]
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        if para.runs:
                            font = para.runs[0].font
                            if font.name:
                                font_family = font.name
                            if font.color and font.color.rgb:
                                theme_color = str(font.color.rgb)
                            break
                    if font_family:
                        break

        return {
            "slide_width": prs.slide_width,
            "slide_height": prs.slide_height,
            "slide_count": len(prs.slides),
            "layout_count": len(prs.slide_layouts),
            "layouts": layouts,
            "theme_color": theme_color,
            "font_family": font_family,
        }

    def to_json(self, template_path: str) -> str:
        return json.dumps(self.parse(template_path), ensure_ascii=False, default=str)


template_parser = TemplateParser()
