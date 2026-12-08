"""Пайдаланушы профилі мен рөлдерді басқару бизнес-логикасы."""
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def get_user_or_404(self, user_id: uuid.UUID) -> User:
        user = self.user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError("Пайдаланушы табылмады")
        return user

    def update_profile(self, user: User, payload: UserUpdate) -> User:
        update_data = payload.model_dump(exclude_unset=True)
        return self.user_repo.update(user, update_data)

    def list_users(self, role: UserRole | None = None, skip: int = 0, limit: int = 100) -> list[User]:
        users = self.user_repo.get_all(skip=skip, limit=limit)
        if role is not None:
            users = [u for u in users if u.role == role]
        return users

    def set_role(self, target_user_id: uuid.UUID, new_role: UserRole) -> User:
        """Тек әкімшіге рұқсат етілген әрекет (router деңгейінде RBAC тексеріледі)."""
        user = self.get_user_or_404(target_user_id)
        return self.user_repo.update(user, {"role": new_role})

    def deactivate_user(self, target_user_id: uuid.UUID) -> User:
        user = self.get_user_or_404(target_user_id)
        return self.user_repo.update(user, {"is_active": False})
