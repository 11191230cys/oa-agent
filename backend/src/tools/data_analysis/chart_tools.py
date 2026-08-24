import os
import json
from typing import List, Optional
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pydantic import BaseModel, Field
from tools.base import BaseAgentTool
from infrastructure.config import settings

# 中文字体配置
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


class GenerateChartInput(BaseModel):
    file_path: str = Field(description="数据文件路径")
    chart_type: str = Field(description="图表类型：bar/line/pie/scatter/histogram")
    x_column: str = Field(description="X轴列名")
    y_column: Optional[str] = Field(default=None, description="Y轴列名（饼图不需要）")
    title: str = Field(default="数据图表", description="图表标题")
    sheet_name: Optional[str] = Field(default=None)


def _read_file(file_path: str, sheet_name: str = None) -> pd.DataFrame:
    if file_path.endswith(".csv"):
        return pd.read_csv(file_path)
    return pd.read_excel(file_path, sheet_name=sheet_name or 0)


class GenerateChartTool(BaseAgentTool):
    name: str = "generate_chart"
    description: str = "生成数据图表（柱状图/折线图/饼图/散点图/直方图），返回图片路径"
    args_schema: type = GenerateChartInput

    def execute(self, file_path: str, chart_type: str, x_column: str,
                y_column: str = None, title: str = "数据图表", sheet_name: str = None) -> str:
        df = _read_file(file_path, sheet_name)
        os.makedirs(settings.storage_report_dir, exist_ok=True)
        output_path = os.path.join(settings.storage_report_dir, f"chart_{abs(hash(title))}.png")

        fig, ax = plt.subplots(figsize=(10, 6))

        if chart_type == "bar":
            ax.bar(df[x_column].astype(str), df[y_column])
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
        elif chart_type == "line":
            ax.plot(df[x_column], df[y_column], marker="o")
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
        elif chart_type == "pie":
            values = df[y_column] if y_column else df[x_column].value_counts()
            labels = df[x_column] if y_column else df[x_column].value_counts().index
            ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        elif chart_type == "scatter":
            ax.scatter(df[x_column], df[y_column])
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
        elif chart_type == "histogram":
            ax.hist(df[x_column], bins=20, edgecolor="black")
            ax.set_xlabel(x_column)
            ax.set_ylabel("频数")
        else:
            raise ValueError(f"不支持的图表类型: {chart_type}")

        ax.set_title(title)
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close(fig)

        return json.dumps({"chart_path": output_path, "chart_type": chart_type, "title": title}, ensure_ascii=False)
