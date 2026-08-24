import os
import uuid
from typing import Optional
from infrastructure.config import settings


class LocalStorage:
    """本地文件存储"""

    def _ensure_dir(self, path: str):
        os.makedirs(path, exist_ok=True)

    def save(self, directory: str, filename: str, content: bytes) -> str:
        """保存文件，返回相对路径"""
        self._ensure_dir(directory)
        safe_name = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(directory, safe_name)
        with open(filepath, "wb") as f:
            f.write(content)
        return filepath

    def save_upload(self, filename: str, content: bytes) -> str:
        return self.save(settings.storage_upload_dir, filename, content)

    def save_report(self, filename: str, content: bytes) -> str:
        return self.save(settings.storage_report_dir, filename, content)

    def save_template(self, filename: str, content: bytes) -> str:
        return self.save(settings.storage_template_dir, filename, content)

    def read(self, filepath: str) -> Optional[bytes]:
        if not os.path.exists(filepath):
            return None
        with open(filepath, "rb") as f:
            return f.read()

    def delete(self, filepath: str) -> bool:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False

    def get_size(self, filepath: str) -> int:
        return os.path.getsize(filepath) if os.path.exists(filepath) else 0


local_storage = LocalStorage()
