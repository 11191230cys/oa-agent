from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.sql import func
from infrastructure.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    display_name = Column(String(128), default="")
    email = Column(String(128), default="")
    is_active = Column(Integer, default=1)
    last_login_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_uuid = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(256), default="新报表任务")
    status = Column(String(32), default="active", index=True)
    current_stage = Column(String(64), default="")
    intent = Column(String(64), default="")
    thread_id = Column(String(128), default="")
    error_message = Column(Text, default="")
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime, nullable=True)


class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(32), nullable=False)
    content = Column(Text, default="")
    tool_name = Column(String(128), default="")
    tool_call_id = Column(String(128), default="")
    token_count = Column(Integer, default=0)
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, server_default=func.now(), index=True)


class FileRecord(Base):
    __tablename__ = "files"
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_uuid = Column(String(64), unique=True, nullable=False, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(256), nullable=False)
    file_type = Column(String(32), default="other")
    file_size = Column(Integer, default=0)
    storage_path = Column(String(512), nullable=False)
    mime_type = Column(String(128), default="")
    row_count = Column(Integer, default=0)
    column_info_json = Column(Text, default="[]")
    created_at = Column(DateTime, server_default=func.now())


class Template(Base):
    __tablename__ = "templates"
    id = Column(Integer, primary_key=True, autoincrement=True)
    template_uuid = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(256), nullable=False)
    description = Column(Text, default="")
    file_id = Column(Integer, ForeignKey("files.id", ondelete="RESTRICT"), nullable=False)
    is_default = Column(Integer, default=0, index=True)
    theme_color = Column(String(32), default="")
    font_family = Column(String(128), default="")
    slide_count = Column(Integer, default=0)
    status = Column(String(32), default="active")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class TemplateLayout(Base):
    __tablename__ = "template_layouts"
    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="CASCADE"), nullable=False, index=True)
    layout_index = Column(Integer, nullable=False)
    layout_name = Column(String(256), default="")
    slide_width = Column(Float, default=0)
    slide_height = Column(Float, default=0)
    placeholders_json = Column(Text, default="[]")
    created_at = Column(DateTime, server_default=func.now())


class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, autoincrement=True)
    report_uuid = Column(String(64), unique=True, nullable=False, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(256), default="未命名报表")
    file_id = Column(Integer, ForeignKey("files.id", ondelete="RESTRICT"), nullable=False)
    slide_count = Column(Integer, default=0)
    file_size = Column(Integer, default=0)
    analysis_summary = Column(Text, default="")
    status = Column(String(32), default="generated", index=True)
    preview_url = Column(String(512), default="")
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ReportForwardRecord(Base):
    __tablename__ = "report_forward_records"
    id = Column(Integer, primary_key=True, autoincrement=True)
    report_id = Column(Integer, ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    channel_type = Column(String(32), nullable=False, index=True)
    target = Column(String(512), default="")
    target_name = Column(String(256), default="")
    status = Column(String(32), default="pending")
    response_json = Column(Text, default="{}")
    error_message = Column(Text, default="")
    created_at = Column(DateTime, server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(128), nullable=False, index=True)
    resource_type = Column(String(64), default="")
    resource_id = Column(String(128), default="")
    detail_json = Column(Text, default="{}")
    ip_address = Column(String(64), default="")
    created_at = Column(DateTime, server_default=func.now(), index=True)
