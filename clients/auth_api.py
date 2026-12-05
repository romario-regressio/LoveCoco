from collections.abc import Mapping
from typing import Any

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


class AuthApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=AUTH_BASE_URL)

    def register_user(
        self,
        user_data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "POST",
            REGISTER,
            data=user_data,
            **kwargs,
        )

    def login_user(
        self,
        login_data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "POST",
            LOGIN,
            data=login_data,
            **kwargs,
        )

    def logout(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            LOGOUT,
            **kwargs,
        )

    def refresh_tokens(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            REFRESH_TOKENS,
            **kwargs,
        )

    def confirm_email(self, token: str, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            CONFIRM_EMAIL,
            params={"token": token},
            **kwargs,
        )

    def authenticate(self, user_creds: tuple[str, str], **kwargs: Any) -> None:
        email, password = user_creds
        response = self.login_user(
            {"email": email, "password": password}, **kwargs
        )
        assert response.status_code == 200
        token = response.json().get("accessToken")
        assert token, "Login response did not contain an access token"
        self.update_session_headers({"Authorization": f"Bearer {token}"})
