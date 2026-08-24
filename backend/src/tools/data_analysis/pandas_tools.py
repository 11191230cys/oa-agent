import io
import json
from typing import List, Dict, Any, Optional
import pandas as pd
from pydantic import BaseModel, Field
from tools.base import BaseAgentTool


# ============ 输入Schema ============

class FilterDataFrameInput(BaseModel):
    file_path: str = Field(description="数据文件路径（csv/excel）")
    conditions: str = Field(description="筛选条件，JSON格式，如 [{\"column\":\"区域\",\"op\":\"==\",\"value\":\"华东\"}]")
    sheet_name: Optional[str] = Field(default=None, description="Excel工作表名")


class AggregateDataFrameInput(BaseModel):
    file_path: str = Field(description="数据文件路径")
    group_by: List[str] = Field(description="分组列名列表")
    agg_columns: List[str] = Field(description="聚合列名列表")
    agg_func: str = Field(default="sum", description="聚合函数：sum/mean/count/min/max/median")
    sheet_name: Optional[str] = Field(default=None)


class PivotTableInput(BaseModel):
    file_path: str = Field(description="数据文件路径")
    index: List[str] = Field(description="行索引列")
    columns: List[str] = Field(description="列索引列")
    values: List[str] = Field(description="值列")
    agg_func: str = Field(default="sum")
    sheet_name: Optional[str] = Field(default=None)


class DescribeStatsInput(BaseModel):
    file_path: str = Field(description="数据文件路径")
    columns: Optional[List[str]] = Field(default=None, description="指定列，不填则全部数值列")
    sheet_name: Optional[str] = Field(default=None)


# ============ 工具实现 ============

def _read_file(file_path: str, sheet_name: str = None) -> pd.DataFrame:
    """统一读取csv/excel"""
    if file_path.endswith(".csv"):
        return pd.read_csv(file_path)
    elif file_path.endswith((".xlsx", ".xls")):
        return pd.read_excel(file_path, sheet_name=sheet_name or 0)
    else:
        raise ValueError(f"不支持的文件格式: {file_path}")


def _df_to_dict(df: pd.DataFrame, max_rows: int = 100) -> Dict:
    """DataFrame转可序列化字典"""
    preview = df.head(max_rows)
    return {
        "columns": list(df.columns),
        "rows": preview.values.tolist(),
        "total_rows": len(df),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }


class FilterDataFrameTool(BaseAgentTool):
    name: str = "filter_dataframe"
    description: str = "按条件筛选DataFrame数据，支持多条件组合"
    args_schema: type = FilterDataFrameInput

    def execute(self, file_path: str, conditions: str, sheet_name: str = None) -> str:
        df = _read_file(file_path, sheet_name)
        cond_list = json.loads(conditions)
        mask = pd.Series([True] * len(df))
        for cond in cond_list:
            col, op, val = cond["column"], cond["op"], cond["value"]
            if op == "==":
                mask &= df[col] == val
            elif op == "!=":
                mask &= df[col] != val
            elif op == ">":
                mask &= df[col] > val
            elif op == "<":
                mask &= df[col] < val
            elif op == ">=":
                mask &= df[col] >= val
            elif op == "<=":
                mask &= df[col] <= val
            elif op == "in":
                mask &= df[col].isin(val)
            elif op == "contains":
                mask &= df[col].astype(str).str.contains(str(val), na=False)
        result = df[mask]
        return json.dumps(_df_to_dict(result), ensure_ascii=False, default=str)


class AggregateDataFrameTool(BaseAgentTool):
    name: str = "aggregate_dataframe"
    description: str = "按指定列分组聚合数据（sum/mean/count等）"
    args_schema: type = AggregateDataFrameInput

    def execute(self, file_path: str, group_by: List[str], agg_columns: List[str],
                agg_func: str = "sum", sheet_name: str = None) -> str:
        df = _read_file(file_path, sheet_name)
        result = df.groupby(group_by)[agg_columns].agg(agg_func).reset_index()
        return json.dumps(_df_to_dict(result), ensure_ascii=False, default=str)


class PivotTableTool(BaseAgentTool):
    name: str = "pivot_table"
    description: str = "生成数据透视表"
    args_schema: type = PivotTableInput

    def execute(self, file_path: str, index: List[str], columns: List[str],
                values: List[str], agg_func: str = "sum", sheet_name: str = None) -> str:
        df = _read_file(file_path, sheet_name)
        pivot = pd.pivot_table(df, index=index, columns=columns, values=values, aggfunc=agg_func, fill_value=0)
        pivot = pivot.reset_index()
        return json.dumps(_df_to_dict(pivot), ensure_ascii=False, default=str)


class DescribeStatsTool(BaseAgentTool):
    name: str = "describe_stats"
    description: str = "生成数据描述性统计（均值/标准差/分位数等）"
    args_schema: type = DescribeStatsInput

    def execute(self, file_path: str, columns: List[str] = None, sheet_name: str = None) -> str:
        df = _read_file(file_path, sheet_name)
        if columns:
            df = df[columns]
        stats = df.describe(include="all").to_dict()
        return json.dumps(stats, ensure_ascii=False, default=str)


class CorrelationTool(BaseAgentTool):
    name: str = "correlation_analysis"
    description: str = "计算数值列之间的相关系数矩阵"
    args_schema: type = DescribeStatsInput

    def execute(self, file_path: str, columns: List[str] = None, sheet_name: str = None) -> str:
        df = _read_file(file_path, sheet_name)
        numeric_df = df.select_dtypes(include=["number"])
        if columns:
            numeric_df = numeric_df[[c for c in columns if c in numeric_df.columns]]
        corr = numeric_df.corr().to_dict()
        return json.dumps(corr, ensure_ascii=False, default=str)
