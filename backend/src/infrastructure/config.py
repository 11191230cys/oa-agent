import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

# .env文件在backend目录下（config.py在src/infrastructure/下）
_ENV_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    ".env"
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Enterprise Report Agent"
    app_env: str = "dev"
    debug: bool = True
    api_prefix: str = "/api/v1"

    jwt_secret_key: str = Field(default="change-me-in-production")
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    deepseek_api_key: str = Field(default="")
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_chat_model: str = "deepseek-chat"
    deepseek_embed_model: str = "deepseek-embed"
    llm_temperature: float = 0.3
    llm_max_tokens: int = 4096

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str = ""

    sqlite_path: str = "data/agent.db"

    chroma_persist_dir: str = "data/chroma"
    chroma_collection_name: str = "report_knowledge"

    storage_upload_dir: str = "data/uploads"
    storage_report_dir: str = "data/reports"
    storage_template_dir: str = "data/templates"
    max_upload_size_mb: int = 50

    feishu_app_id: str = ""
    feishu_app_secret: str = ""

    dingtalk_app_key: str = ""
    dingtalk_app_secret: str = ""

    smtp_host: str = ""
    smtp_port: int = 465
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_use_ssl: bool = True
    smtp_from_name: str = "报表机器人"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
