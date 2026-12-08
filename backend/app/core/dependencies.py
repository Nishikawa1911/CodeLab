"""
FastAPI dependency-лары: ағымдағы пайдаланушыны JWT токеннен алу және
рөлдер бойынша қолжетімділікті шектеу (RBAC).
"""
import uuid
from typing import Callable

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import TokenType, decode_token
from app.models.enums import UserRole
from app.models.user import User

# tokenUrl — тек Swagger UI-дың "Authorize" батырмасы үшін көрсетілім мекенжайы
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Authorization: Bearer <token> тақырыбынан JWT-ді оқиды, оны тексереді
    және сәйкес пайдаланушыны дерекқордан қайтарады.
    """
    if token is None:
        raise UnauthorizedError("Авторизация токені табылмады")

    try:
        payload = decode_token(token)
    except JWTError as exc:
        raise UnauthorizedError("Токен жарамсыз немесе мерзімі өткен") from exc

    if payload.get("type") != TokenType.ACCESS.value:
        raise UnauthorizedError("Бұл токен түрі рұқсат етілмейді")

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedError("Токен ішінде пайдаланушы идентификаторы жоқ")

    user = db.get(User, uuid.UUID(user_id))
    if user is None:
        raise UnauthorizedError("Пайдаланушы табылмады")
    if not user.is_active:
        raise ForbiddenError("Аккаунт бұғатталған")

    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    return current_user


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:
    """
    Белгілі бір рөлдерге ғана рұқсат беретін dependency генераторы.

    Қолданылуы:
        @router.get("/teacher-only")
        def handler(user: User = Depends(require_roles(UserRole.TEACHER, UserRole.ADMIN))):
            ...
    """

    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenError("Бұл әрекетке сізде рұқсат жоқ")
        return current_user

    return dependency


# Жиі қолданылатын дайын dependency-лар
require_student = require_roles(UserRole.STUDENT)
require_teacher = require_roles(UserRole.TEACHER, UserRole.ADMIN)
require_admin = require_roles(UserRole.ADMIN)
