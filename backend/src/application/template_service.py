import uuid
from sqlalchemy.orm import Session
from domain.entities import Template, TemplateLayout, FileRecord
from tools.report_generation.template_parser import template_parser
from common.exceptions import NotFoundError


class TemplateService:
    def upload(self, db: Session, user_id: int, name: str, file_record_id: int,
               description: str = "") -> Template:
        template = Template(
            template_uuid=f"tpl-{uuid.uuid4().hex[:12]}",
            user_id=user_id,
            name=name,
            description=description,
            file_id=file_record_id,
            status="parsing",
        )
        db.add(template)
        db.commit()
        db.refresh(template)

        # 异步解析模板（MVP同步执行）
        try:
            file_record = db.query(FileRecord).filter(FileRecord.id == file_record_id).first()
            if file_record:
                parsed = template_parser.parse(file_record.storage_path)
                template.theme_color = parsed.get("theme_color", "")
                template.font_family = parsed.get("font_family", "")
                template.slide_count = parsed.get("slide_count", 0)
                template.status = "active"

                # 保存版式
                for layout in parsed.get("layouts", []):
                    tl = TemplateLayout(
                        template_id=template.id,
                        layout_index=layout["layout_index"],
                        layout_name=layout["layout_name"],
                        slide_width=parsed.get("slide_width", 0),
                        slide_height=parsed.get("slide_height", 0),
                        placeholders_json=str(layout.get("placeholders", [])),
                    )
                    db.add(tl)
                db.commit()
        except Exception as e:
            template.status = "failed"
            db.commit()

        return template

    def list_by_user(self, db: Session, user_id: int) -> list:
        return db.query(Template).filter(Template.user_id == user_id).order_by(Template.created_at.desc()).all()

    def get_by_uuid(self, db: Session, template_uuid: str) -> Template:
        tpl = db.query(Template).filter(Template.template_uuid == template_uuid).first()
        if not tpl:
            raise NotFoundError("模板不存在")
        return tpl

    def set_default(self, db: Session, template_uuid: str, user_id: int):
        db.query(Template).filter(Template.user_id == user_id).update({"is_default": 0})
        tpl = self.get_by_uuid(db, template_uuid)
        tpl.is_default = 1
        db.commit()

    def delete(self, db: Session, template_uuid: str, user_id: int):
        tpl = self.get_by_uuid(db, template_uuid)
        if tpl.user_id != user_id:
            raise NotFoundError("模板不存在")
        db.delete(tpl)
        db.commit()


template_service = TemplateService()
