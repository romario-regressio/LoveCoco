from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from constants.roles import Roles
from models.common_models import PageResponse


EMAIL_PATTERN = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


class TestUser(BaseModel):
    """Тело запроса на создание пользователя (POST /register и POST /user)."""

    model_config = ConfigDict(hide_input_in_errors=True)

    email: str = Field(..., pattern=EMAIL_PATTERN, description="Email пользователя")
    fullName: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=8, max_length=20, repr=False)
    passwordRepeat: str = Field(..., min_length=8, max_length=20, repr=False)
    roles: list[Roles] = [Roles.USER]
    verified: Optional[bool] = None
    banned: Optional[bool] = None

    @field_validator("passwordRepeat")
    @classmethod
    def check_password_repeat(cls, value: str, info: ValidationInfo) -> str:
        """passwordRepeat обязан совпадать с password."""
        if "password" in info.data and value != info.data["password"]:
            raise ValueError("passwordRepeat не совпадает с password")
        return value


class UserResponse(BaseModel):
    """Общие поля пользователя в ответах API."""

    model_config = ConfigDict(hide_input_in_errors=True)

    email: str = Field(..., pattern=EMAIL_PATTERN)
    fullName: str = Field(..., min_length=1, max_length=100)
    verified: bool
    roles: list[Roles]
    createdAt: datetime
    banned: Optional[bool] = None


class RegisterUserResponse(UserResponse):
    """Данные пользователя с идентификатором."""

    id: str


class UserUpdate(BaseModel):
    roles: list[Roles]
    verified: bool
    banned: bool


class UsersPage(PageResponse):
    model_config = ConfigDict(hide_input_in_errors=True)

    users: list[RegisterUserResponse]


class LoginRequest(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    email: str
    password: str = Field(repr=False)


class TokenResponse(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    accessToken: str = Field(min_length=1, repr=False)
    expiresIn: int


class LoginResponse(TokenResponse):
    user: RegisterUserResponse


class ConfirmEmailQuery(BaseModel):
    token: str
