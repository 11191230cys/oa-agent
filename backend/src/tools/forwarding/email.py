import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict
from pydantic import BaseModel, Field
from tools.forwarding.base import BaseForwardTool
from infrastructure.config import settings


class EmailForwardInput(BaseModel):
    file_path: str = Field(description="要发送的文件路径")
    target: str = Field(description="目标邮箱地址，多个用逗号分隔")
    title: str = Field(default="", description="邮件主题")
    message: str = Field(default="", description="邮件正文")


class EmailForwardTool(BaseForwardTool):
    name: str = "email_forward"
    description: str = "通过SMTP邮件发送文件（需配置SMTP服务器）"
    args_schema: type = EmailForwardInput

    def send(self, file_path: str, target: str, title: str = "", message: str = "") -> Dict:
        if not settings.smtp_host or not settings.smtp_user:
            return {"success": False, "channel": "email", "error": "SMTP未配置", "target": target}

        if not os.path.exists(file_path):
            return {"success": False, "channel": "email", "error": f"文件不存在: {file_path}", "target": target}

        try:
            msg = MIMEMultipart()
            msg["From"] = f"{settings.smtp_from_name} <{settings.smtp_user}>"
            msg["To"] = target
            msg["Subject"] = title or "报表文件"

            msg.attach(MIMEText(message or "请查收附件中的报表。", "plain", "utf-8"))

            # 附件
            with open(file_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            filename = os.path.basename(file_path)
            part.add_header("Content-Disposition", f"attachment; filename*=UTF-8''{filename}")
            msg.attach(part)

            # 发送
            if settings.smtp_use_ssl:
                server = smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=30)
            else:
                server = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30)
                server.starttls()

            server.login(settings.smtp_user, settings.smtp_password)
            recipients = [t.strip() for t in target.split(",")]
            server.sendmail(settings.smtp_user, recipients, msg.as_string())
            server.quit()

            return {
                "success": True,
                "channel": "email",
                "target": target,
                "title": title,
                "file": os.path.basename(file_path),
            }
        except Exception as e:
            return {"success": False, "channel": "email", "error": str(e), "target": target}
