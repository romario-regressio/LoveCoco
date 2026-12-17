from http import HTTPStatus

import allure
from pydantic import SecretStr
from requests import Response, Session

from config.base_urls import AUTH_BASE_URL
from config.endpoints import (
    CONFIRM_EMAIL,
    LOGIN,
    LOGOUT,
    REFRESH_TOKENS,
    REGISTER,
)
from custom_requester.custom_requester import CustomRequester
from models.base_models import ConfirmEmailQuery, LoginRequest, LoginResponse, TestUser


class AuthApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=AUTH_BASE_URL)

    @allure.step("Зарегистрировать пользователя")
    def register_user(
        self,
        user_data: TestUser,
        *,
        expected_status: int | None = None,
    ) -> Response:
        return self.send_request(
            "POST", REGISTER, data=user_data, expected_status=expected_status
        )

    @allure.step("Войти в систему")
    def login_user(self, login_data: LoginRequest) -> Response:
        return self.send_request("POST", LOGIN, data=login_data, need_logging=False)

    @allure.step("Выйти из системы")
    def logout(self) -> Response:
        return self.send_request("GET", LOGOUT)

    @allure.step("Обновить токены")
    def refresh_tokens(self) -> Response:
        return self.send_request("GET", REFRESH_TOKENS, need_logging=False)

    def confirm_email(self, token: str) -> Response:
        with allure.step("Подтвердить почту"):
            return self.send_request(
                "GET", CONFIRM_EMAIL, params=ConfirmEmailQuery(token=token), need_logging=False
            )

    @allure.step("Авторизовать сессию")
    def authenticate(self, user_creds: LoginRequest) -> None:
        response = self.login_user(user_creds)
        assert response.status_code == HTTPStatus.OK
        login = LoginResponse.model_validate_json(response.content)
        self.set_access_token(login.accessToken)

    @allure.step("Устанавливаем токен для следующих запросов")
    def set_access_token(self, token: SecretStr) -> None:
        self.session.headers["Authorization"] = f"Bearer {token.get_secret_value()}"
