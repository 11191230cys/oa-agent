"""
PPT 样式管理器
统一管理配色方案、字体、间距、布局常量，确保报表视觉一致性
"""
from dataclasses import dataclass, field
from typing import Dict, Tuple, List
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR


# ============ 内置配色方案 ============

@dataclass
class ColorScheme:
    """配色方案"""
    name: str
    primary: RGBColor       # 主色（标题、强调）
    secondary: RGBColor     # 副色（副标题、次要元素）
    accent: RGBColor        # 强调色（数据高亮、按钮）
    background: RGBColor    # 背景色
    text_primary: RGBColor  # 主文本色
    text_secondary: RGBColor # 次要文本色
    border: RGBColor        # 边框色
    success: RGBColor       # 成功色
    warning: RGBColor       # 警告色
    danger: RGBColor        # 危险色
    chart_palette: List[RGBColor] = field(default_factory=list)  # 图表调色板


# 预设配色方案
PRESET_SCHEMES: Dict[str, ColorScheme] = {
    "business_blue": ColorScheme(
        name="商务蓝",
        primary=RGBColor(0x1E, 0x3A, 0x8A),
        secondary=RGBColor(0x3B, 0x82, 0xF6),
        accent=RGBColor(0x06, 0xB6, 0xD4),
        background=RGBColor(0xFF, 0xFF, 0xFF),
        text_primary=RGBColor(0x1F, 0x29, 0x37),
        text_secondary=RGBColor(0x6B, 0x72, 0x80),
        border=RGBColor(0xE5, 0xE7, 0xEB),
        success=RGBColor(0x10, 0xB9, 0x81),
        warning=RGBColor(0xF5, 0x9E, 0x0B),
        danger=RGBColor(0xEF, 0x44, 0x44),
        chart_palette=[
            RGBColor(0x1E, 0x3A, 0x8A), RGBColor(0x3B, 0x82, 0xF6),
            RGBColor(0x06, 0xB6, 0xD4), RGBColor(0x10, 0xB9, 0x81),
            RGBColor(0xF5, 0x9E, 0x0B), RGBColor(0xEF, 0x44, 0x44),
            RGBColor(0x8B, 0x5C, 0xF6), RGBColor(0xEC, 0x48, 0x99),
        ],
    ),
    "tech_green": ColorScheme(
        name="科技绿",
        primary=RGBColor(0x06, 0x5F, 0x46),
        secondary=RGBColor(0x10, 0xB9, 0x81),
        accent=RGBColor(0x14, 0xB8, 0xA6),
        background=RGBColor(0xFF, 0xFF, 0xFF),
        text_primary=RGBColor(0x06, 0x4E, 0x3B),
        text_secondary=RGBColor(0x6B, 0x72, 0x80),
        border=RGBColor(0xD1, 0xFA, 0xE5),
        success=RGBColor(0x10, 0xB9, 0x81),
        warning=RGBColor(0xF5, 0x9E, 0x0B),
        danger=RGBColor(0xEF, 0x44, 0x44),
        chart_palette=[
            RGBColor(0x06, 0x5F, 0x46), RGBColor(0x10, 0xB9, 0x81),
            RGBColor(0x14, 0xB8, 0xA6), RGBColor(0x06, 0xB6, 0xD4),
            RGBColor(0x3B, 0x82, 0xF6), RGBColor(0x8B, 0x5C, 0xF6),
            RGBColor(0xF5, 0x9E, 0x0B), RGBColor(0xEF, 0x44, 0x44),
        ],
    ),
    "elegant_purple": ColorScheme(
        name="优雅紫",
        primary=RGBColor(0x5B, 0x21, 0xB6),
        secondary=RGBColor(0x8B, 0x5C, 0xF6),
        accent=RGBColor(0xA7, 0x8B, 0xFA),
        background=RGBColor(0xFF, 0xFF, 0xFF),
        text_primary=RGBColor(0x2E, 0x10, 0x65),
        text_secondary=RGBColor(0x6B, 0x72, 0x80),
        border=RGBColor(0xE9, 0xD5, 0xFF),
        success=RGBColor(0x10, 0xB9, 0x81),
        warning=RGBColor(0xF5, 0x9E, 0x0B),
        danger=RGBColor(0xEF, 0x44, 0x44),
        chart_palette=[
            RGBColor(0x5B, 0x21, 0xB6), RGBColor(0x8B, 0x5C, 0xF6),
            RGBColor(0xA7, 0x8B, 0xFA), RGBColor(0xEC, 0x48, 0x99),
            RGBColor(0xF5, 0x9E, 0x0B), RGBColor(0x06, 0xB6, 0xD4),
            RGBColor(0x10, 0xB9, 0x81), RGBColor(0xEF, 0x44, 0x44),
        ],
    ),
    "minimal_gray": ColorScheme(
        name="极简灰",
        primary=RGBColor(0x1F, 0x29, 0x37),
        secondary=RGBColor(0x4B, 0x55, 0x63),
        accent=RGBColor(0x6B, 0x72, 0x80),
        background=RGBColor(0xFF, 0xFF, 0xFF),
        text_primary=RGBColor(0x11, 0x18, 0x27),
        text_secondary=RGBColor(0x6B, 0x72, 0x80),
        border=RGBColor(0xE5, 0xE7, 0xEB),
        success=RGBColor(0x10, 0xB9, 0x81),
        warning=RGBColor(0xF5, 0x9E, 0x0B),
        danger=RGBColor(0xEF, 0x44, 0x44),
        chart_palette=[
            RGBColor(0x1F, 0x29, 0x37), RGBColor(0x4B, 0x55, 0x63),
            RGBColor(0x6B, 0x72, 0x80), RGBColor(0x9C, 0xA3, 0xAF),
            RGBColor(0xD1, 0xD5, 0xDB), RGBColor(0x3B, 0x82, 0xF6),
            RGBColor(0x10, 0xB9, 0x81), RGBColor(0xF5, 0x9E, 0x0B),
        ],
    ),
}


# ============ 字体配置 ============

@dataclass
class FontConfig:
    """字体配置"""
    title_font: str = "微软雅黑"
    heading_font: str = "微软雅黑"
    body_font: str = "微软雅黑"
    number_font: str = "Arial"  # 数字用等宽字体更美观

    title_size: int = 36       # 主标题
    subtitle_size: int = 20    # 副标题
    heading_size: int = 24     # 页面标题
    subheading_size: int = 18  # 小节标题
    body_size: int = 14        # 正文
    caption_size: int = 11     # 注释/说明
    number_size: int = 28       # 大数字（KPI卡片）


# ============ 布局常量 ============

@dataclass
class LayoutConfig:
    """布局常量（16:9 幻灯片，宽13.333英寸，高7.5英寸）"""
    slide_width: float = 13.333
    slide_height: float = 7.5

    margin_left: float = 0.6
    margin_right: float = 0.6
    margin_top: float = 0.5
    margin_bottom: float = 0.5

    content_width: float = slide_width - margin_left - margin_right  # 12.133
    content_height: float = slide_height - margin_top - margin_bottom  # 6.5

    # 标题区域
    title_top: float = 0.4
    title_height: float = 0.8

    # 内容区域（标题下方）
    content_top: float = 1.4
    content_area_height: float = slide_height - content_top - margin_bottom  # 5.6

    # KPI卡片
    kpi_card_width: float = 2.8
    kpi_card_height: float = 1.5
    kpi_card_gap: float = 0.3

    # 表格
    table_row_height: float = 0.35
    table_header_height: float = 0.45

    # 间距
    spacing_sm: float = 0.15
    spacing_md: float = 0.3
    spacing_lg: float = 0.5


# ============ 样式管理器 ============

class StyleManager:
    """PPT 样式管理器，统一管理配色、字体、布局"""

    def __init__(self, scheme_name: str = "business_blue"):
        self.scheme = PRESET_SCHEMES.get(scheme_name, PRESET_SCHEMES["business_blue"])
        self.fonts = FontConfig()
        self.layout = LayoutConfig()

    def set_scheme(self, scheme_name: str):
        """切换配色方案"""
        if scheme_name in PRESET_SCHEMES:
            self.scheme = PRESET_SCHEMES[scheme_name]

    @staticmethod
    def list_schemes() -> List[str]:
        """列出所有可用配色方案"""
        return list(PRESET_SCHEMES.keys())

    def get_chart_color(self, index: int) -> RGBColor:
        """获取图表调色板中的颜色（循环使用）"""
        palette = self.scheme.chart_palette
        return palette[index % len(palette)]

    def apply_title_style(self, paragraph, size: int = None, bold: bool = True):
        """应用标题样式到段落"""
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
        run.font.name = self.fonts.title_font
        run.font.size = Pt(size or self.fonts.title_size)
        run.font.bold = bold
        run.font.color.rgb = self.scheme.primary

    def apply_heading_style(self, paragraph, size: int = None):
        """应用页面标题样式"""
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
        run.font.name = self.fonts.heading_font
        run.font.size = Pt(size or self.fonts.heading_size)
        run.font.bold = True
        run.font.color.rgb = self.scheme.text_primary

    def apply_body_style(self, paragraph, size: int = None, color: RGBColor = None):
        """应用正文样式"""
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
        run.font.name = self.fonts.body_font
        run.font.size = Pt(size or self.fonts.body_size)
        run.font.color.rgb = color or self.scheme.text_secondary

    def apply_number_style(self, paragraph, size: int = None):
        """应用大数字样式（KPI）"""
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
        run.font.name = self.fonts.number_font
        run.font.size = Pt(size or self.fonts.number_size)
        run.font.bold = True
        run.font.color.rgb = self.scheme.primary

    def apply_caption_style(self, paragraph):
        """应用注释样式"""
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
        run.font.name = self.fonts.body_font
        run.font.size = Pt(self.fonts.caption_size)
        run.font.color.rgb = self.scheme.text_secondary
        run.font.italic = True


# 全局默认样式管理器
default_style = StyleManager()
