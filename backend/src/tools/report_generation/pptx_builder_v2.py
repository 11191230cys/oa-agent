"""
增强版 PPT 构建器
支持多种专业版式：标题页、目录、内容、表格、图表、KPI、两栏、结尾等
统一样式管理，工业级报表生成
"""
import os
from typing import List, Dict, Optional, Tuple, Any
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from tools.report_generation.style_manager import StyleManager, default_style
from infrastructure.config import settings


class PptxBuilder:
    """增强版 PPT 构建器"""

    def __init__(self, style_manager: StyleManager = None, template_path: str = None):
        self.style = style_manager or default_style
        self.layout = self.style.layout

        if template_path and os.path.exists(template_path):
            self.prs = Presentation(template_path)
        else:
            self.prs = Presentation()
            self.prs.slide_width = Inches(self.layout.slide_width)
            self.prs.slide_height = Inches(self.layout.slide_height)

    def _blank_slide(self):
        """添加空白幻灯片"""
        layout = self.prs.slide_layouts[6]  # 空白版式
        return self.prs.slides.add_slide(layout)

    def _add_textbox(self, slide, left: float, top: float, width: float, height: float,
                      text: str, font_size: int = 14, bold: bool = False,
                      color: RGBColor = None, align: int = PP_ALIGN.LEFT,
                      font_name: str = None, anchor: int = MSO_ANCHOR.TOP):
        """添加文本框"""
        txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = txBox.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        p = tf.paragraphs[0]
        p.text = text
        p.alignment = align
        run = p.runs[0]
        run.font.name = font_name or self.style.fonts.body_font
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color or self.style.scheme.text_primary
        return txBox

    def _add_shape(self, slide, shape_type, left: float, top: float,
                    width: float, height: float, fill_color: RGBColor = None,
                    line_color: RGBColor = None, line_width: float = 1):
        """添加形状"""
        shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top),
                                        Inches(width), Inches(height))
        if fill_color:
            shape.fill.solid()
            shape.fill.fore_color.rgb = fill_color
        else:
            shape.fill.background()
        if line_color:
            shape.line.color.rgb = line_color
            shape.line.width = Pt(line_width)
        else:
            shape.line.fill.background()
        return shape

    def _add_page_header(self, slide, title: str, page_num: int = None):
        """添加页面页眉（标题 + 装饰线）"""
        # 标题
        self._add_textbox(slide, self.layout.margin_left, self.layout.margin_top,
                          self.layout.content_width, 0.5, title,
                          font_size=self.style.fonts.heading_size, bold=True,
                          color=self.style.scheme.primary)
        # 装饰线
        self._add_shape(slide, MSO_SHAPE.RECTANGLE,
                       self.layout.margin_left, self.layout.margin_top + 0.55,
                       1.2, 0.04, fill_color=self.style.scheme.accent)
        # 页码
        if page_num:
            self._add_textbox(slide, self.layout.slide_width - 1.2,
                             self.layout.slide_height - 0.4, 0.8, 0.3,
                             f"{page_num}", font_size=10,
                             color=self.style.scheme.text_secondary, align=PP_ALIGN.RIGHT)

    # ============ 版式 1: 标题页 ============
    def add_title_slide(self, title: str, subtitle: str = "",
                         author: str = "", date: str = "") -> int:
        """标题页"""
        slide = self._blank_slide()
        # 背景装饰
        self._add_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0,
                       self.layout.slide_width, self.layout.slide_height,
                       fill_color=self.style.scheme.primary)
        # 装饰条
        self._add_shape(slide, MSO_SHAPE.RECTANGLE, 0, self.layout.slide_height * 0.62,
                       self.layout.slide_width, 0.08, fill_color=self.style.scheme.accent)

        # 主标题
        self._add_textbox(slide, 1, self.layout.slide_height * 0.3,
                          self.layout.slide_width - 2, 1.2, title,
                          font_size=self.style.fonts.title_size, bold=True,
                          color=RGBColor(0xFF, 0xFF, 0xFF), align=PP_ALIGN.CENTER,
                          anchor=MSO_ANCHOR.MIDDLE)
        # 副标题
        if subtitle:
            self._add_textbox(slide, 1, self.layout.slide_height * 0.48,
                              self.layout.slide_width - 2, 0.6, subtitle,
                              font_size=self.style.fonts.subtitle_size,
                              color=RGBColor(0xFF, 0xFF, 0xFF), align=PP_ALIGN.CENTER,
                              anchor=MSO_ANCHOR.MIDDLE)
        # 作者和日期
        footer_parts = [p for p in [author, date] if p]
        if footer_parts:
            self._add_textbox(slide, 1, self.layout.slide_height * 0.72,
                              self.layout.slide_width - 2, 0.4, "  |  ".join(footer_parts),
                              font_size=12, color=RGBColor(0xFF, 0xFF, 0xFF),
                              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        return len(self.prs.slides)

    # ============ 版式 2: 目录页 ============
    def add_toc_slide(self, items: List[str], title: str = "目录") -> int:
        """目录页"""
        slide = self._blank_slide()
        self._add_page_header(slide, title)

        top = self.layout.content_top + 0.3
        for i, item in enumerate(items):
            y = top + i * 0.55
            # 序号
            self._add_textbox(slide, self.layout.margin_left + 0.5, y,
                              0.6, 0.4, f"{i+1:02d}", font_size=20, bold=True,
                              color=self.style.scheme.accent, align=PP_ALIGN.LEFT)
            # 标题
            self._add_textbox(slide, self.layout.margin_left + 1.3, y + 0.05,
                              self.layout.content_width - 2, 0.4, item,
                              font_size=16, color=self.style.scheme.text_primary)
            # 分隔线
            if i < len(items) - 1:
                self._add_shape(slide, MSO_SHAPE.RECTANGLE,
                               self.layout.margin_left + 1.3, y + 0.48,
                               self.layout.content_width - 2, 0.01,
                               fill_color=self.style.scheme.border)
        return len(self.prs.slides)

    # ============ 版式 3: 内容页（标题+正文+项目符号） ============
    def add_content_slide(self, title: str, content: str,
                          bullets: List[str] = None, page_num: int = None) -> int:
        """内容页"""
        slide = self._blank_slide()
        self._add_page_header(slide, title, page_num)

        top = self.layout.content_top + 0.3
        if content:
            self._add_textbox(slide, self.layout.margin_left, top,
                              self.layout.content_width, 1.0, content,
                              font_size=self.style.fonts.body_size,
                              color=self.style.scheme.text_secondary)
            top += 1.2

        if bullets:
            txBox = slide.shapes.add_textbox(Inches(self.layout.margin_left), Inches(top),
                                               Inches(self.layout.content_width),
                                               Inches(self.layout.content_height - (top - self.layout.content_top) - 0.3))
            tf = txBox.text_frame
            tf.word_wrap = True
            for i, bullet in enumerate(bullets):
                if i == 0:
                    p = tf.paragraphs[0]
                else:
                    p = tf.add_paragraph()
                p.text = f"▸  {bullet}"
                p.font.size = Pt(self.style.fonts.body_size)
                p.font.color.rgb = self.style.scheme.text_primary
                p.font.name = self.style.fonts.body_font
                p.space_after = Pt(8)
        return len(self.prs.slides)

    # ============ 版式 4: 数据表格页 ============
    def add_table_slide(self, title: str, headers: List[str], rows: List[List[Any]],
                        caption: str = "", page_num: int = None) -> int:
        """数据表格页"""
        slide = self._blank_slide()
        self._add_page_header(slide, title, page_num)

        n_rows = len(rows) + 1
        n_cols = len(headers)
        table_width = self.layout.content_width
        table_height = min(n_rows * self.layout.table_row_height + 0.2, self.layout.content_height - 0.8)
        left = self.layout.margin_left
        top = self.layout.content_top + 0.3

        table_shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top),
                                               Inches(table_width), Inches(table_height))
        table = table_shape.table

        # 表头
        for j, h in enumerate(headers):
            cell = table.cell(0, j)
            cell.text = str(h)
            cell.fill.solid()
            cell.fill.fore_color.rgb = self.style.scheme.primary
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for run in p.runs:
                    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    run.font.bold = True
                    run.font.size = Pt(self.style.fonts.body_size)
                    run.font.name = self.style.fonts.body_font

        # 数据行
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                if j < n_cols:
                    cell = table.cell(i + 1, j)
                    cell.text = str(val)
                    if i % 2 == 1:
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor(0xF9, 0xFA, 0xFB)
                    for p in cell.text_frame.paragraphs:
                        p.alignment = PP_ALIGN.CENTER
                        for run in p.runs:
                            run.font.size = Pt(self.style.fonts.caption_size + 1)
                            run.font.color.rgb = self.style.scheme.text_primary
                            run.font.name = self.style.fonts.body_font

        # 注释
        if caption:
            self._add_textbox(slide, left, top + table_height + 0.15,
                              table_width, 0.3, caption, font_size=self.style.fonts.caption_size,
                              color=self.style.scheme.text_secondary, align=PP_ALIGN.CENTER)
        return len(self.prs.slides)

    # ============ 版式 5: 图表页 ============
    def add_chart_slide(self, title: str, image_path: str,
                        caption: str = "", page_num: int = None) -> int:
        """图表页"""
        slide = self._blank_slide()
        self._add_page_header(slide, title, page_num)

        if os.path.exists(image_path):
            # 计算图片位置（居中，保持比例）
            img_width = self.layout.content_width * 0.85
            img_left = self.layout.margin_left + (self.layout.content_width - img_width) / 2
            img_top = self.layout.content_top + 0.4
            slide.shapes.add_picture(image_path, Inches(img_left), Inches(img_top),
                                      width=Inches(img_width))

        if caption:
            self._add_textbox(slide, self.layout.margin_left,
                             self.layout.slide_height - 0.7,
                             self.layout.content_width, 0.3, caption,
                             font_size=self.style.fonts.caption_size,
                             color=self.style.scheme.text_secondary, align=PP_ALIGN.CENTER)
        return len(self.prs.slides)

    # ============ 版式 6: KPI 卡片页 ============
    def add_kpi_slide(self, title: str, kpis: List[Dict[str, Any]],
                      page_num: int = None) -> int:
        """KPI 指标卡片页
        kpis: [{"label": "销售额", "value": "¥1.2M", "trend": 12.5, "subtitle": "同比"}]
        """
        slide = self._blank_slide()
        self._add_page_header(slide, title, page_num)

        n = len(kpis)
        card_width = (self.layout.content_width - (n - 1) * self.layout.spacing_md) / n
        card_height = 2.2
        card_top = self.layout.content_top + 0.8

        for i, kpi in enumerate(kpis):
            left = self.layout.margin_left + i * (card_width + self.layout.spacing_md)
            color = self.style.get_chart_color(i)

            # 卡片背景
            self._add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, left, card_top,
                           card_width, card_height, fill_color=RGBColor(0xFF, 0xFF, 0xFF),
                           line_color=self.style.scheme.border, line_width=1)
            # 顶部色条
            self._add_shape(slide, MSO_SHAPE.RECTANGLE, left + 0.15, card_top + 0.12,
                           card_width - 0.3, 0.06, fill_color=color)

            # 标签
            self._add_textbox(slide, left + 0.2, card_top + 0.35,
                              card_width - 0.4, 0.35, kpi.get("label", ""),
                              font_size=12, color=self.style.scheme.text_secondary,
                              align=PP_ALIGN.CENTER)
            # 数值
            self._add_textbox(slide, left + 0.2, card_top + 0.75,
                              card_width - 0.4, 0.7, kpi.get("value", ""),
                              font_size=self.style.fonts.number_size, bold=True,
                              color=self.style.scheme.primary, align=PP_ALIGN.CENTER,
                              font_name=self.style.fonts.number_font)
            # 趋势/副标题
            trend = kpi.get("trend")
            if trend is not None:
                trend_text = f"{'↑' if trend >= 0 else '↓'} {abs(trend):.1f}% {kpi.get('subtitle', '')}"
                trend_color = self.style.scheme.success if trend >= 0 else self.style.scheme.danger
                self._add_textbox(slide, left + 0.2, card_top + 1.55,
                                  card_width - 0.4, 0.4, trend_text,
                                  font_size=12, bold=True, color=trend_color,
                                  align=PP_ALIGN.CENTER)
            elif kpi.get("subtitle"):
                self._add_textbox(slide, left + 0.2, card_top + 1.55,
                                  card_width - 0.4, 0.4, kpi["subtitle"],
                                  font_size=11, color=self.style.scheme.text_secondary,
                                  align=PP_ALIGN.CENTER)
        return len(self.prs.slides)

    # ============ 版式 7: 两栏布局页 ============
    def add_two_column_slide(self, title: str,
                              left_title: str, left_content: str,
                              right_title: str, right_content: str,
                              page_num: int = None) -> int:
        """两栏布局页"""
        slide = self._blank_slide()
        self._add_page_header(slide, title, page_num)

        col_width = (self.layout.content_width - self.layout.spacing_lg) / 2
        col_top = self.layout.content_top + 0.3
        col_height = self.layout.content_height - 0.5

        # 左栏
        self._add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                       self.layout.margin_left, col_top, col_width, col_height,
                       fill_color=RGBColor(0xF9, 0xFA, 0xFB),
                       line_color=self.style.scheme.border, line_width=0.5)
        self._add_textbox(slide, self.layout.margin_left + 0.3, col_top + 0.2,
                          col_width - 0.6, 0.4, left_title,
                          font_size=16, bold=True, color=self.style.scheme.primary)
        self._add_textbox(slide, self.layout.margin_left + 0.3, col_top + 0.7,
                          col_width - 0.6, col_height - 0.9, left_content,
                          font_size=self.style.fonts.body_size,
                          color=self.style.scheme.text_primary)

        # 右栏
        right_left = self.layout.margin_left + col_width + self.layout.spacing_lg
        self._add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                       right_left, col_top, col_width, col_height,
                       fill_color=RGBColor(0xF9, 0xFA, 0xFB),
                       line_color=self.style.scheme.border, line_width=0.5)
        self._add_textbox(slide, right_left + 0.3, col_top + 0.2,
                          col_width - 0.6, 0.4, right_title,
                          font_size=16, bold=True, color=self.style.scheme.primary)
        self._add_textbox(slide, right_left + 0.3, col_top + 0.7,
                          col_width - 0.6, col_height - 0.9, right_content,
                          font_size=self.style.fonts.body_size,
                          color=self.style.scheme.text_primary)
        return len(self.prs.slides)

    # ============ 版式 8: 结尾页 ============
    def add_closing_slide(self, title: str = "感谢观看",
                          subtitle: str = "Thanks for Watching") -> int:
        """结尾页"""
        slide = self._blank_slide()
        self._add_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0,
                       self.layout.slide_width, self.layout.slide_height,
                       fill_color=self.style.scheme.primary)
        self._add_textbox(slide, 1, self.layout.slide_height * 0.38,
                          self.layout.slide_width - 2, 1.0, title,
                          font_size=44, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF),
                          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        self._add_textbox(slide, 1, self.layout.slide_height * 0.52,
                          self.layout.slide_width - 2, 0.5, subtitle,
                          font_size=20, color=self.style.scheme.accent,
                          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        return len(self.prs.slides)

    # ============ 保存 ============
    def save(self, output_path: str) -> str:
        """保存 PPT"""
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        self.prs.save(output_path)
        return output_path

    @property
    def slide_count(self) -> int:
        return len(self.prs.slides)
