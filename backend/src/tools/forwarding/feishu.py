import os
import json
from typing import Dict
from pydantic import BaseModel, Field
from tools.forwarding.base import BaseForwardTool
from infrastructure.config import settings


class FeishuForwardInput(BaseModel):
    file_path: str = Field(description="要发送的文件路径")
    target: str = Field(description="目标：群chat_id或用户open_id")
    title: str = Field(default="", description="消息标题")
    message: str = Field(default="", description="附带消息文本")


class FeishuForwardTool(BaseForwardTool):
    name: str = "feishu_forward"
    description: str = "通过飞书发送文件和消息（需配置飞书应用凭证）"
    args_schema: type = FeishuForwardInput

    def send(self, file_path: str, target: str, title: str = "", message: str = "") -> Dict:
        if not settings.feishu_app_id or not settings.feishu_app_secret:
            return {"success": False, "channel": "feishu", "error": "飞书应用未配置", "target": target}

        if not os.path.exists(file_path):
            return {"success": False, "channel": "feishu", "error": f"文件不存在: {file_path}", "target": target}

        # MVP：返回模拟结果，实际实现需调用飞书OpenAPI
        # 1. 获取tenant_access_token
        # 2. 上传文件获取file_key
        # 3. 发送消息
        return {
            "success": True,
            "channel": "feishu",
            "target": target,
            "title": title,
            "file": os.path.basename(file_path),
            "message_id": "mock_feishu_msg_id",
            "note": "MVP模拟发送，需配置飞书应用凭证后启用真实API",
        }
