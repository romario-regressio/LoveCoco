from collections.abc import Mapping
from typing import Any

from requests import Response, Session

from config.base_urls import AUTH_BASE_URL
from config.endpoints import CURRENT_USER, USER_BY_ID, USERS
from custom_requester.custom_requester import CustomRequester


class UserApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=AUTH_BASE_URL)

    def get_current_user(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            CURRENT_USER,
            **kwargs,
        )

    def get_user_info(self, user_id: str, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            USER_BY_ID.format(user_id=user_id),
            **kwargs,
        )

    def get_users(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            USERS,
            **kwargs,
        )

    def create_user(
        self,
        data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "POST",
            USERS,
            data=data,
            **kwargs,
        )

    def update_user(
        self,
        user_id: str,
        data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "PATCH",
            USER_BY_ID.format(user_id=user_id),
            data=data,
            **kwargs,
        )

    def delete_user(self, user_id: str, **kwargs: Any) -> Response:
        return self.send_request(
            "DELETE",
            USER_BY_ID.format(user_id=user_id),
            **kwargs,
        )

    def delete_users(
        self, *user_ids: str, **kwargs: Any
    ) -> list[Response]:
        return [self.delete_user(user_id, **kwargs) for user_id in user_ids]
