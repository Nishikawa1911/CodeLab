"""Пайдаланушы профилі мен әкімшілік (RBAC) endpoint-тері."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import SuccessResponse
from app.schemas.user import UserRead, UserRoleUpdate, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=SuccessResponse[UserRead], summary="Өз профилімді алу")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return SuccessResponse(data=UserRead.model_validate(current_user))


@router.patch("/me", response_model=SuccessResponse[UserRead], summary="Өз профилімді өңдеу")
def update_my_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    updated = UserService(db).update_profile(current_user, payload)
    return SuccessResponse(data=UserRead.model_validate(updated))


@router.get(
    "",
    response_model=SuccessResponse[list[UserRead]],
    summary="Барлық пайдаланушылар тізімі (тек әкімші)",
)
def list_users(
    role: UserRole | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    users = UserService(db).list_users(role=role, skip=skip, limit=limit)
    return SuccessResponse(data=[UserRead.model_validate(u) for u in users])


@router.get(
    "/{user_id}",
    response_model=SuccessResponse[UserRead],
    summary="Пайдаланушы профилін ID бойынша алу (тек әкімші)",
)
def get_user(user_id: uuid.UUID, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = UserService(db).get_user_or_404(user_id)
    return SuccessResponse(data=UserRead.model_validate(user))


@router.patch(
    "/{user_id}/role",
    response_model=SuccessResponse[UserRead],
    summary="Пайдаланушы рөлін өзгерту (тек әкімші)",
)
def update_user_role(
    user_id: uuid.UUID,
    payload: UserRoleUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = UserService(db).set_role(user_id, payload.role)
    return SuccessResponse(data=UserRead.model_validate(user))


@router.delete(
    "/{user_id}",
    response_model=SuccessResponse[UserRead],
    summary="Пайдаланушыны бұғаттау (тек әкімші)",
)
def deactivate_user(user_id: uuid.UUID, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = UserService(db).deactivate_user(user_id)
    return SuccessResponse(data=UserRead.model_validate(user))
