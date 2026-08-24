from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from infrastructure.database import get_db
from application.template_service import template_service
from application.file_service import file_service
from api.deps import get_current_user
from domain.entities import User

router = APIRouter()


@router.get("")
def list_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    templates = template_service.list_by_user(db, current_user.id)
    return {
        "items": [
            {
                "template_uuid": t.template_uuid,
                "name": t.name,
                "description": t.description,
                "is_default": bool(t.is_default),
                "theme_color": t.theme_color,
                "font_family": t.font_family,
                "slide_count": t.slide_count,
                "status": t.status,
                "created_at": str(t.created_at),
            }
            for t in templates
        ]
    }


@router.post("/upload")
async def upload_template(
    file: UploadFile = File(...),
    name: str = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    file_record = file_service.upload(db, current_user.id, file.filename, content)
    template = template_service.upload(db, current_user.id, name, file_record.id, description)
    return {
        "template_uuid": template.template_uuid,
        "name": template.name,
        "status": template.status,
        "slide_count": template.slide_count,
        "created_at": str(template.created_at),
    }


@router.put("/{template_uuid}/default")
def set_default_template(
    template_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    template_service.set_default(db, template_uuid, current_user.id)
    return {"success": True, "template_uuid": template_uuid, "is_default": True}


@router.delete("/{template_uuid}")
def delete_template(
    template_uuid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    template_service.delete(db, template_uuid, current_user.id)
    return {"success": True}
