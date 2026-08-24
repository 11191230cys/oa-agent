from datetime import datetime
from sqlalchemy.orm import Session
from domain.entities import User
from infrastructure.security import hash_password, verify_password, create_access_token
from common.exceptions import AuthError, NotFoundError


class AuthService:
    def register(self, db: Session, username: str, password: str,
                 display_name: str = "", email: str = "") -> User:
        existing = db.query(User).filter(User.username == username).first()
        if existing:
            raise AuthError(f"用户名 {username} 已存在")

        user = User(
            username=username,
            password_hash=hash_password(password),
            display_name=display_name or username,
            email=email,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def login(self, db: Session, username: str, password: str) -> dict:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password_hash):
            raise AuthError("用户名或密码错误")
        if not user.is_active:
            raise AuthError("账户已被禁用")

        user.last_login_at = datetime.now()
        db.commit()

        token = create_access_token({"sub": str(user.id), "username": user.username})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "display_name": user.display_name,
            },
        }

    def get_user_by_id(self, db: Session, user_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("用户不存在")
        return user


auth_service = AuthService()
