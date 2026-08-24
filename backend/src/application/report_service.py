import uuid
from sqlalchemy.orm import Session
from domain.entities import Report, FileRecord
from common.exceptions import NotFoundError


class ReportService:
    def list_by_user(self, db: Session, user_id: int, page: int = 1, page_size: int = 20) -> dict:
        query = db.query(Report).filter(Report.user_id == user_id)
        total = query.count()
        items = (
            query.order_by(Report.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return {"total": total, "page": page, "page_size": page_size, "items": items}

    def get_by_uuid(self, db: Session, report_uuid: str) -> Report:
        report = db.query(Report).filter(Report.report_uuid == report_uuid).first()
        if not report:
            raise NotFoundError("报表不存在")
        return report

    def get_file_path(self, db: Session, report_uuid: str) -> str:
        report = self.get_by_uuid(db, report_uuid)
        file_record = db.query(FileRecord).filter(FileRecord.id == report.file_id).first()
        if not file_record:
            raise NotFoundError("报表文件不存在")
        return file_record.storage_path

    def delete(self, db: Session, report_uuid: str, user_id: int):
        report = self.get_by_uuid(db, report_uuid)
        if report.user_id != user_id:
            raise NotFoundError("报表不存在")
        db.delete(report)
        db.commit()


report_service = ReportService()
