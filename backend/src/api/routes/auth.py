from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from infrastructure.database import get_db
from application.auth_service import auth_service
from api.deps import get_current_user
from domain.entities import User

router = APIRouter()


class RegisterRequest(BaseModel):
    username: str
    password: str
    display_name: str = ""
    email: str = ""


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    user = auth_service.register(db, req.username, req.password, req.display_name, req.email)
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "created_at": str(user.created_at),
    }


@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    return auth_service.login(db, req.username, req.password)


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "display_name": current_user.display_name,
        "email": current_user.email,
        "last_login_at": str(current_user.last_login_at) if current_user.last_login_at else None,
    }
