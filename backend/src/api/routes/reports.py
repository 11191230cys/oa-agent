import os
from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from infrastructure.database import get_db
from application.report_service import report_service
from api.deps import get_current_user
from domain.entities import User

router = APIRouter()


@router.get("")
def list_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = report_service.list_by_user(db, current_user.id, page, page_size)
    return {
        "total": result["total"],
        "page": result["page"],
        "page_size": result["page_size"],
        "items": [
            {
                "report_uuid": r.report_uuid,
                "title": r.title,
                "slide_count": r.slide_count,
                "file_size": r.file_size,
                "status": r.status,
                "analysis_summary": r.analysis_summary,
                "created_at": str(r.created_at),
            }
            for r in result["items"]
        ],
    }


@router.get("/{report_uuid}")
def get_report(
    report_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = report_service.get_by_uuid(db, report_uuid)
    return {
        "report_uuid": report.report_uuid,
        "title": report.title,
        "slide_count": report.slide_count,
        "file_size": report.file_size,
        "status": report.status,
        "analysis_summary": report.analysis_summary,
        "created_at": str(report.created_at),
    }


@router.get("/{report_uuid}/download")
def download_report(
    report_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    file_path = report_service.get_file_path(db, report_uuid)
    if not os.path.exists(file_path):
        return {"error": "文件不存在"}
    report = report_service.get_by_uuid(db, report_uuid)
    return FileResponse(file_path, filename=f"{report.title}.pptx")


@router.delete("/{report_uuid}")
def delete_report(
    report_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report_service.delete(db, report_uuid, current_user.id)
    return {"success": True}
