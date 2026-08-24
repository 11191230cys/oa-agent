"""
图表渲染器
使用 matplotlib 生成高质量图表，支持多种图表类型和统一样式
"""
import os
from typing import List, Dict, Optional
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from tools.report_generation.style_manager import StyleManager, default_style


def _rgb_to_hex(rgb) -> str:
    """RGBColor 转十六进制颜色字符串"""
    try:
        return f"#{str(rgb)}"
    except Exception:
        return "#6B7280"


class ChartRenderer:
    """专业图表渲染器"""

    def __init__(self, style_manager: StyleManager = None):
        self.style = style_manager or default_style
        self._setup_matplotlib_style()

    def _setup_matplotlib_style(self):
        """配置 matplotlib 全局样式"""
        scheme = self.style.scheme
        plt.rcParams.update({
            "font.family": ["SimHei", "Microsoft YaHei", "DejaVu Sans"],
            "axes.unicode_minus": False,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": _rgb_to_hex(scheme.border),
            "axes.labelcolor": _rgb_to_hex(scheme.text_secondary),
            "xtick.color": _rgb_to_hex(scheme.text_secondary),
            "ytick.color": _rgb_to_hex(scheme.text_secondary),
            "grid.color": "#f0f0f0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.5,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.spines.top": False,
            "axes.spines.right": False,
        })

    def _save_figure(self, fig, title: str = "chart") -> str:
        """保存图表到文件，返回路径"""
        output_dir = "data/reports"
        os.makedirs(output_dir, exist_ok=True)
        filename = f"chart_{abs(hash(title + str(np.random.rand())))}.png"
        filepath = os.path.join(output_dir, filename)
        fig.savefig(filepath, dpi=150, bbox_inches="tight", facecolor="white", edgecolor="none")
        plt.close(fig)
        return filepath

    def bar_chart(self, categories: List[str], values: List[float],
                  title: str = "", x_label: str = "", y_label: str = "",
                  horizontal: bool = False, color_index: int = 0,
                  value_labels: bool = True) -> str:
        """柱状图/条形图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = [_rgb_to_hex(self.style.get_chart_color(color_index + i)) for i in range(len(categories))]

        if horizontal:
            bars = ax.barh(categories, values, color=colors, height=0.6, edgecolor="none")
            ax.set_xlabel(x_label)
            if value_labels:
                for bar in bars:
                    width = bar.get_width()
                    ax.text(width + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                            f"{width:,.0f}", va="center", fontsize=10,
                            color=_rgb_to_hex(self.style.scheme.text_primary))
        else:
            bars = ax.bar(categories, values, color=colors, width=0.6, edgecolor="none")
            ax.set_ylabel(y_label)
            plt.xticks(rotation=30, ha="right")
            if value_labels:
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width() / 2, height + max(values) * 0.01,
                            f"{height:,.0f}", ha="center", va="bottom", fontsize=10,
                            color=_rgb_to_hex(self.style.scheme.text_primary))

        if title:
            ax.set_title(title, fontsize=14, fontweight="bold", pad=15,
                         color=_rgb_to_hex(self.style.scheme.text_primary))
        ax.margins(y=0.15)
        plt.tight_layout()
        return self._save_figure(fig, title or "bar_chart")

    def line_chart(self, x_data: List, y_series: Dict[str, List[float]],
                   title: str = "", x_label: str = "", y_label: str = "") -> str:
        """折线图（支持多条线）"""
        fig, ax = plt.subplots(figsize=(10, 6))
        for i, (name, values) in enumerate(y_series.items()):
            color = _rgb_to_hex(self.style.get_chart_color(i))
            ax.plot(x_data, values, marker="o", markersize=5, linewidth=2,
                    label=name, color=color, markerfacecolor="white", markeredgewidth=2)

        if title:
            ax.set_title(title, fontsize=14, fontweight="bold", pad=15,
                         color=_rgb_to_hex(self.style.scheme.text_primary))
        ax.set_xlabel(x_label)
        ax.set_ylabel(y_label)
        ax.legend(frameon=False, loc="best")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        return self._save_figure(fig, title or "line_chart")

    def pie_chart(self, labels: List[str], values: List[float],
                  title: str = "", donut: bool = True) -> str:
        """饼图/环形图"""
        fig, ax = plt.subplots(figsize=(8, 8))
        colors = [_rgb_to_hex(self.style.get_chart_color(i)) for i in range(len(labels))]
        explode = [0.03] * len(labels)

        wedges, texts, autotexts = ax.pie(
            values, labels=labels, colors=colors, autopct="%1.1f%%",
            startangle=90, explode=explode, pctdistance=0.85,
            wedgeprops=dict(width=0.4 if donut else None, edgecolor="white", linewidth=2),
            textprops=dict(fontsize=11, color=_rgb_to_hex(self.style.scheme.text_primary)),
        )
        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontweight("bold")
            autotext.set_fontsize(10)

        if title:
            ax.set_title(title, fontsize=14, fontweight="bold", pad=20,
                         color=_rgb_to_hex(self.style.scheme.text_primary))
        plt.tight_layout()
        return self._save_figure(fig, title or "pie_chart")

    def kpi_card(self, label: str, value: str, subtitle: str = "",
                  trend: float = None, color_index: int = 0) -> str:
        """KPI 指标卡片（生成图片）"""
        fig, ax = plt.subplots(figsize=(4, 2.5))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        card = FancyBboxPatch((0.02, 0.05), 0.96, 0.9,
                               boxstyle="round,pad=0.02",
                               facecolor=_rgb_to_hex(self.style.scheme.background),
                               edgecolor=_rgb_to_hex(self.style.scheme.border),
                               linewidth=1, zorder=1)
        ax.add_patch(card)

        accent = FancyBboxPatch((0.02, 0.88), 0.96, 0.07,
                                 boxstyle="round,pad=0.01",
                                 facecolor=_rgb_to_hex(self.style.get_chart_color(color_index)),
                                 edgecolor="none", zorder=2)
        ax.add_patch(accent)

        ax.text(0.5, 0.72, label, ha="center", va="center", fontsize=11,
                color=_rgb_to_hex(self.style.scheme.text_secondary), fontweight="medium")
        ax.text(0.5, 0.45, value, ha="center", va="center", fontsize=24,
                color=_rgb_to_hex(self.style.scheme.primary), fontweight="bold")
        if trend is not None:
            trend_text = f"{'↑' if trend >= 0 else '↓'} {abs(trend):.1f}%"
            trend_color = _rgb_to_hex(self.style.scheme.success) if trend >= 0 else _rgb_to_hex(self.style.scheme.danger)
            ax.text(0.5, 0.18, trend_text, ha="center", va="center", fontsize=12,
                    color=trend_color, fontweight="bold")
        elif subtitle:
            ax.text(0.5, 0.18, subtitle, ha="center", va="center", fontsize=10,
                    color=_rgb_to_hex(self.style.scheme.text_secondary))

        plt.tight_layout(pad=0)
        return self._save_figure(fig, f"kpi_{label}")

    def grouped_bar_chart(self, categories: List[str], series: Dict[str, List[float]],
                          title: str = "", x_label: str = "", y_label: str = "") -> str:
        """分组柱状图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        x = np.arange(len(categories))
        n_series = len(series)
        width = 0.8 / n_series

        for i, (name, values) in enumerate(series.items()):
            color = _rgb_to_hex(self.style.get_chart_color(i))
            offset = (i - n_series / 2 + 0.5) * width
            ax.bar(x + offset, values, width, label=name, color=color, edgecolor="none")

        ax.set_xticks(x)
        ax.set_xticklabels(categories, rotation=30, ha="right")
        ax.set_xlabel(x_label)
        ax.set_ylabel(y_label)
        if title:
            ax.set_title(title, fontsize=14, fontweight="bold", pad=15,
                         color=_rgb_to_hex(self.style.scheme.text_primary))
        ax.legend(frameon=False, loc="best")
        ax.margins(y=0.15)
        plt.tight_layout()
        return self._save_figure(fig, title or "grouped_bar")

    def stacked_bar_chart(self, categories: List[str], series: Dict[str, List[float]],
                          title: str = "", x_label: str = "", y_label: str = "") -> str:
        """堆叠柱状图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        bottom = np.zeros(len(categories))

        for i, (name, values) in enumerate(series.items()):
            color = _rgb_to_hex(self.style.get_chart_color(i))
            ax.bar(categories, values, bottom=bottom, label=name, color=color, edgecolor="white", linewidth=0.5)
            bottom += np.array(values)

        ax.set_xlabel(x_label)
        ax.set_ylabel(y_label)
        plt.xticks(rotation=30, ha="right")
        if title:
            ax.set_title(title, fontsize=14, fontweight="bold", pad=15,
                         color=_rgb_to_hex(self.style.scheme.text_primary))
        ax.legend(frameon=False, loc="best")
        plt.tight_layout()
        return self._save_figure(fig, title or "stacked_bar")

    def chart_from_dataframe(self, df: pd.DataFrame, chart_type: str = "bar",
                             x_col: str = None, y_cols: List[str] = None,
                             title: str = "") -> str:
        """从 DataFrame 自动生成图表"""
        if x_col is None:
            x_col = df.columns[0]
        if y_cols is None:
            y_cols = [c for c in df.columns if c != x_col and pd.api.types.is_numeric_dtype(df[c])][:4]

        categories = df[x_col].astype(str).tolist()

        if chart_type == "bar":
            if len(y_cols) == 1:
                return self.bar_chart(categories, df[y_cols[0]].tolist(), title=title, y_label=y_cols[0])
            else:
                series = {col: df[col].tolist() for col in y_cols}
                return self.grouped_bar_chart(categories, series, title=title)
        elif chart_type == "line":
            series = {col: df[col].tolist() for col in y_cols}
            return self.line_chart(categories, series, title=title)
        elif chart_type == "pie":
            values = df[y_cols[0]].tolist()
            return self.pie_chart(categories, values, title=title)
        elif chart_type == "stacked":
            series = {col: df[col].tolist() for col in y_cols}
            return self.stacked_bar_chart(categories, series, title=title)
        else:
            return self.bar_chart(categories, df[y_cols[0]].tolist(), title=title)


# 全局图表渲染器
chart_renderer = ChartRenderer()
