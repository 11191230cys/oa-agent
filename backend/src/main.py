import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# 确保src目录在路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from infrastructure.config import settings
from infrastructure.logging import setup_logging
from infrastructure.database import init_db
from api.routes import api_router
from common.exceptions import AppError

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    os.makedirs(os.path.dirname(settings.sqlite_path) if os.path.dirname(settings.sqlite_path) else ".", exist_ok=True)
    os.makedirs(settings.storage_upload_dir, exist_ok=True)
    os.makedirs(settings.storage_report_dir, exist_ok=True)
    os.makedirs(settings.storage_template_dir, exist_ok=True)
    os.makedirs(settings.chroma_persist_dir, exist_ok=True)
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局异常处理
@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(
        status_code=exc.http_status,
        content={"error": {"code": exc.code, "message": exc.message, "detail": exc.detail}},
    )


@app.exception_handler(Exception)
async def general_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "INTERNAL_ERROR", "message": str(exc), "detail": {}}},
    )


# 路由
app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/")
def root():
    return {"name": settings.app_name, "version": "0.1.0", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.debug)
