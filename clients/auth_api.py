from collections.abc import Mapping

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

    def register_user(
        self,
        user_data: Mapping[str, str] | TestUser,
        *,
        expected_status: int | None = None,
    ) -> Response:
        return self.send_request(
            "POST", REGISTER, data=user_data, expected_status=expected_status
        )

    def login_user(self, login_data: LoginRequest | Mapping[str, str]) -> Response:
        return self.send_request("POST", LOGIN, data=login_data, need_logging=False)

    def logout(self) -> Response:
        return self.send_request("GET", LOGOUT)

    def refresh_tokens(self) -> Response:
        return self.send_request("GET", REFRESH_TOKENS, need_logging=False)

    def confirm_email(self, token: str) -> Response:
        return self.send_request(
            "GET", CONFIRM_EMAIL, params=ConfirmEmailQuery(token=token), need_logging=False
        )

    def authenticate(self, user_creds: tuple[str, str]) -> None:
        email, password = user_creds
        response = self.login_user(LoginRequest(email=email, password=password))
        assert response.status_code == 200
        login = LoginResponse.model_validate_json(response.content)
        self.set_access_token(login.accessToken)

    def set_access_token(self, token: str) -> None:
        self.session.headers["Authorization"] = f"Bearer {token}"
