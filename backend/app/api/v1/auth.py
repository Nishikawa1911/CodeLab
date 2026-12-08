"""Аутентификация endpoint-тері: /auth/register, /auth/login, /auth/logout, /auth/refresh."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, RefreshRequest, RegisterRequest, TokenPair
from app.schemas.common import SuccessResponse
from app.schemas.user import UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=SuccessResponse[AuthResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Жаңа пайдаланушыны тіркеу",
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    result = AuthService(db).register(payload)
    return SuccessResponse(data=result)


@router.post(
    "/login",
    response_model=SuccessResponse[AuthResponse],
    summary="Жүйеге кіру (email + құпия сөз)",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    result = AuthService(db).login(payload)
    return SuccessResponse(data=result)


@router.post(
    "/refresh",
    response_model=SuccessResponse[TokenPair],
    summary="Refresh token арқылы жаңа access token алу",
)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    tokens = AuthService(db).refresh_access_token(payload.refresh_token)
    return SuccessResponse(data=tokens)


@router.post(
    "/logout",
    response_model=SuccessResponse[dict],
    summary="Жүйеден шығу",
)
def logout(current_user: User = Depends(get_current_user)):
    """
    JWT stateless болғандықтан, нақты "өшіру" клиент жағында (токенді жадыдан
    тастау арқылы) орындалады. Бұл endpoint аудит/лог мақсатында сақталған.
    """
    return SuccessResponse(data={"logged_out": True})


@router.get(
    "/me",
    response_model=SuccessResponse[UserRead],
    summary="Ағымдағы авторизацияланған пайдаланушы профилі",
)
def get_me(current_user: User = Depends(get_current_user)):
    return SuccessResponse(data=UserRead.model_validate(current_user))
