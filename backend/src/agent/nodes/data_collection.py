import os
import json
import pandas as pd
from agent.state import ReportAgentState
from domain.enums import AgentStage, FileType
import structlog

logger = structlog.get_logger()


def _detect_file_type(filename: str) -> str:
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext == "csv":
        return FileType.CSV.value
    elif ext in ("xlsx", "xls"):
        return FileType.EXCEL.value
    elif ext == "pptx":
        return FileType.PPTX.value
    elif ext == "pdf":
        return FileType.PDF.value
    elif ext in ("png", "jpg", "jpeg", "gif"):
        return FileType.IMAGE.value
    return FileType.OTHER.value


def data_collection_node(state: ReportAgentState) -> dict:
    """收集上传文件，加载数据，生成预览"""
    logger.info("node.data_collection.start", session_id=state["session_id"])

    data_sources = []
    data_preview = None
    quality_issues = []

    for f in state.get("uploaded_files", []):
        file_path = f.get("path", "")
        filename = f.get("filename", "")
        file_type = _detect_file_type(filename)

        if not os.path.exists(file_path):
            quality_issues.append(f"文件不存在: {filename}")
            continue

        source_info = {
            "filename": filename,
            "path": file_path,
            "file_type": file_type,
        }

        if file_type in (FileType.CSV.value, FileType.EXCEL.value):
            try:
                if file_type == FileType.CSV.value:
                    df = pd.read_csv(file_path)
                else:
                    df = pd.read_excel(file_path)

                source_info["row_count"] = len(df)
                source_info["columns"] = list(df.columns)
                source_info["dtypes"] = {c: str(t) for c, t in df.dtypes.items()}

                # 数据质量检查
                null_count = df.isnull().sum().sum()
                if null_count > 0:
                    quality_issues.append(f"{filename} 包含 {null_count} 个空值")
                duplicate_count = df.duplicated().sum()
                if duplicate_count > 0:
                    quality_issues.append(f"{filename} 包含 {duplicate_count} 行重复数据")

                # 预览（前5行）
                if data_preview is None:
                    data_preview = {
                        "filename": filename,
                        "columns": list(df.columns),
                        "rows": df.head(5).values.tolist(),
                        "total_rows": len(df),
                    }

            except Exception as e:
                quality_issues.append(f"读取 {filename} 失败: {str(e)}")

        data_sources.append(source_info)

    logger.info("node.data_collection.done", sources=len(data_sources), issues=len(quality_issues))

    return {
        "data_sources": data_sources,
        "data_preview": data_preview,
        "data_quality_issues": quality_issues,
        "current_stage": AgentStage.DATA_COLLECTION.value,
    }
