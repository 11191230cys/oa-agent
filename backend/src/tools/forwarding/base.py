from typing import Dict
from tools.base import BaseAgentTool


class BaseForwardTool(BaseAgentTool):
    """转发工具基类"""

    def send(self, file_path: str, target: str, title: str = "", message: str = "") -> Dict:
        """子类实现具体发送逻辑"""
        raise NotImplementedError

    def execute(self, **kwargs) -> str:
        import json
        result = self.send(**kwargs)
        return json.dumps(result, ensure_ascii=False, default=str)
