import os
from fastapi import APIRouter, Depends, UploadFile, File, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from infrastructure.database import get_db
from application.file_service import file_service
from api.deps import get_current_user
from domain.entities import User

router = APIRouter()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    session_uuid: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    session_id = None
    if session_uuid:
        from application.session_service import session_service
        session = session_service.get_by_uuid(db, session_uuid)
        session_id = session.id

    record = file_service.upload(db, current_user.id, file.filename, content, session_id)
    return {
        "file_uuid": record.file_uuid,
        "filename": record.filename,
        "file_type": record.file_type,
        "file_size": record.file_size,
        "row_count": record.row_count,
        "created_at": str(record.created_at),
    }


@router.get("/{file_uuid}")
def download_file(
    file_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = file_service.get_by_uuid(db, file_uuid)
    if not os.path.exists(record.storage_path):
        return {"error": "文件不存在"}
    return FileResponse(record.storage_path, filename=record.filename)


@router.get("/{file_uuid}/preview")
def preview_file(
    file_uuid: str,
    rows: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return file_service.preview_data(db, file_uuid, rows)
