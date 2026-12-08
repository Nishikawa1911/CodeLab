"""Аутентификацияға қатысты (register/login/token) схемалар."""
from pydantic import BaseModel, EmailStr, Field

from app.models.enums import UserRole
from app.schemas.user import UserRead


class RegisterRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=100, examples=["Аружан"])
    last_name: str = Field(min_length=1, max_length=100, examples=["Серікова"])
    email: EmailStr = Field(examples=["aruzhan@edu.kz"])
    password: str = Field(min_length=6, max_length=128, examples=["SuperSecret123"])
    role: UserRole = Field(default=UserRole.STUDENT)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class AuthResponse(BaseModel):
    """Login/Register сәтті болғанда токендер + пайдаланушы профилі бірге қайтады."""

    tokens: TokenPair
    user: UserRead
