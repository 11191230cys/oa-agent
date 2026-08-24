import os
from typing import Dict
from pydantic import BaseModel, Field
from tools.forwarding.base import BaseForwardTool
from infrastructure.config import settings


class DingTalkForwardInput(BaseModel):
    file_path: str = Field(description="要发送的文件路径")
    target: str = Field(description="目标：用户userId或群chatId")
    title: str = Field(default="", description="消息标题")
    message: str = Field(default="", description="附带消息文本")


class DingTalkForwardTool(BaseForwardTool):
    name: str = "dingtalk_forward"
    description: str = "通过钉钉发送文件和消息（需配置钉钉应用凭证）"
    args_schema: type = DingTalkForwardInput

    def send(self, file_path: str, target: str, title: str = "", message: str = "") -> Dict:
        if not settings.dingtalk_app_key or not settings.dingtalk_app_secret:
            return {"success": False, "channel": "dingtalk", "error": "钉钉应用未配置", "target": target}

        if not os.path.exists(file_path):
            return {"success": False, "channel": "dingtalk", "error": f"文件不存在: {file_path}", "target": target}

        # MVP：返回模拟结果，实际实现需调用钉钉OpenAPI
        return {
            "success": True,
            "channel": "dingtalk",
            "target": target,
            "title": title,
            "file": os.path.basename(file_path),
            "task_id": "mock_dingtalk_task_id",
            "note": "MVP模拟发送，需配置钉钉应用凭证后启用真实API",
        }
