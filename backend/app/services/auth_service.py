"""
Аутентификация бизнес-логикасы: тіркелу, кіру, токенді жаңарту.

Logout JWT-де stateless болғандықтан серверде арнайы әрекет қажет етпейді —
клиент токенді жадынан өшіреді. Egер "black-list" қажет болса (мысалы,
компрометацияланған токенді мерзімінен бұрын жарамсыз ету), Redis негізінде
token blacklist қосуға болады — бұл TODO ретінде төменде белгіленген.
"""
import uuid

from jose import JWTError
from sqlalchemy.orm import Session

from app.core.exceptions import AlreadyExistsError, InvalidCredentialsError, UnauthorizedError
from app.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, TokenPair
from app.schemas.user import UserRead


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register(self, payload: RegisterRequest) -> AuthResponse:
        if self.user_repo.email_exists(payload.email):
            raise AlreadyExistsError("Бұл email мекенжайы бойынша аккаунт тіркелген")

        user = self.user_repo.create(
            {
                "email": payload.email.lower(),
                "hashed_password": hash_password(payload.password),
                "first_name": payload.first_name,
                "last_name": payload.last_name,
                "role": payload.role,
            }
        )
        return self._build_auth_response(user)

    def login(self, payload: LoginRequest) -> AuthResponse:
        user = self.user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise InvalidCredentialsError("Email немесе құпия сөз қате")
        if not user.is_active:
            raise InvalidCredentialsError("Аккаунт бұғатталған, әкімшіге хабарласыңыз")

        return self._build_auth_response(user)

    def refresh_access_token(self, refresh_token: str) -> TokenPair:
        try:
            payload = decode_token(refresh_token)
        except JWTError as exc:
            raise UnauthorizedError("Refresh токен жарамсыз немесе мерзімі өткен") from exc

        if payload.get("type") != TokenType.REFRESH.value:
            raise UnauthorizedError("Бұл токен refresh түрінде емес")

        user_id = payload.get("sub")
        user = self.user_repo.get_by_id(uuid.UUID(user_id)) if user_id else None
        if user is None or not user.is_active:
            raise UnauthorizedError("Пайдаланушы табылмады немесе бұғатталған")

        return TokenPair(
            access_token=create_access_token(str(user.id), user.role.value),
            refresh_token=create_refresh_token(str(user.id)),
        )

    @staticmethod
    def logout() -> None:
        """
        Stateless JWT схемасында logout клиент жағында токенді өшіру арқылы
        жүзеге асады. Бұл функция сервер жағында лог жазу/аудит үшін сақталған.
        """
        return None

    def _build_auth_response(self, user: User) -> AuthResponse:
        tokens = TokenPair(
            access_token=create_access_token(str(user.id), user.role.value),
            refresh_token=create_refresh_token(str(user.id)),
        )
        return AuthResponse(tokens=tokens, user=UserRead.model_validate(user))
