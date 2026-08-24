from fastapi import APIRouter
from api.routes.auth import router as auth_router
from api.routes.sessions import router as sessions_router
from api.routes.chat import router as chat_router
from api.routes.files import router as files_router
from api.routes.templates import router as templates_router
from api.routes.reports import router as reports_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_router.include_router(sessions_router, prefix="/sessions", tags=["会话"])
api_router.include_router(chat_router, prefix="/chat", tags=["对话"])
api_router.include_router(files_router, prefix="/files", tags=["文件"])
api_router.include_router(templates_router, prefix="/templates", tags=["模板"])
api_router.include_router(reports_router, prefix="/reports", tags=["报表"])
