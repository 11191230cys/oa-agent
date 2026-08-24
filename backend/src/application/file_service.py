import os
import uuid
import pandas as pd
from sqlalchemy.orm import Session
from domain.entities import FileRecord
from domain.enums import FileType
from infrastructure.storage.local_storage import local_storage
from infrastructure.config import settings
from common.exceptions import InvalidFileTypeError, FileTooLargeError, NotFoundError


class FileService:
    def _detect_type(self, filename: str) -> str:
        ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
        type_map = {
            "csv": FileType.CSV.value,
            "xlsx": FileType.EXCEL.value, "xls": FileType.EXCEL.value,
            "pptx": FileType.PPTX.value,
            "pdf": FileType.PDF.value,
            "png": FileType.IMAGE.value, "jpg": FileType.IMAGE.value, "jpeg": FileType.IMAGE.value,
        }
        return type_map.get(ext, FileType.OTHER.value)

    def upload(self, db: Session, user_id: int, filename: str, content: bytes,
               session_id: int = None) -> FileRecord:
        file_type = self._detect_type(filename)
        file_size = len(content)

        if file_size > settings.max_upload_size_mb * 1024 * 1024:
            raise FileTooLargeError(f"文件大小超过限制 {settings.max_upload_size_mb}MB")

        storage_path = local_storage.save_upload(filename, content)

        row_count = 0
        column_info = []
        if file_type in (FileType.CSV.value, FileType.EXCEL.value):
            try:
                if file_type == FileType.CSV.value:
                    df = pd.read_csv(storage_path)
                else:
                    df = pd.read_excel(storage_path)
                row_count = len(df)
                column_info = [{"name": c, "type": str(t)} for c, t in df.dtypes.items()]
            except Exception:
                pass

        record = FileRecord(
            file_uuid=f"file-{uuid.uuid4().hex[:12]}",
            session_id=session_id,
            user_id=user_id,
            filename=filename,
            file_type=file_type,
            file_size=file_size,
            storage_path=storage_path,
            row_count=row_count,
            column_info_json=column_info.__repr__(),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_by_uuid(self, db: Session, file_uuid: str) -> FileRecord:
        record = db.query(FileRecord).filter(FileRecord.file_uuid == file_uuid).first()
        if not record:
            raise NotFoundError("文件不存在")
        return record

    def preview_data(self, db: Session, file_uuid: str, rows: int = 20) -> dict:
        record = self.get_by_uuid(db, file_uuid)
        if record.file_type not in (FileType.CSV.value, FileType.EXCEL.value):
            raise InvalidFileTypeError("仅支持CSV/Excel文件预览")

        if record.file_type == FileType.CSV.value:
            df = pd.read_csv(record.storage_path)
        else:
            df = pd.read_excel(record.storage_path)

        return {
            "file_uuid": record.file_uuid,
            "filename": record.filename,
            "total_rows": len(df),
            "columns": list(df.columns),
            "rows": df.head(rows).values.tolist(),
        }


file_service = FileService()
