from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from infrastructure.database import get_db
from infrastructure.security import decode_access_token
from application.auth_service import auth_service
from common.exceptions import AuthError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = decode_access_token(token)
    if not payload:
        raise AuthError("无效的认证令牌")
    user_id = payload.get("sub")
    if not user_id:
        raise AuthError("无效的认证令牌")
    try:
        user = auth_service.get_user_by_id(db, int(user_id))
    except Exception:
        raise AuthError("用户不存在")
    if not user.is_active:
        raise AuthError("账户已被禁用")
    return user
