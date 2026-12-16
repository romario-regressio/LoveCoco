from collections.abc import Mapping

from requests import Response, Session

from config.base_urls import AUTH_BASE_URL
from config.endpoints import CURRENT_USER, USER_BY_ID, USERS
from custom_requester.custom_requester import CustomRequester, QueryParams
from models.base_models import TestUser, UserUpdate
from models.common_models import PaginationQuery


class UserApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=AUTH_BASE_URL)

    def get_current_user(
        self, headers: Mapping[str, str] | None = None
    ) -> Response:
        return self.send_request("GET", CURRENT_USER, headers=headers)

    def get_user(
        self, user_locator: str, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "GET",
            USER_BY_ID.format(user_id=user_locator),
            expected_status=expected_status,
        )

    def get_users(self, params: PaginationQuery | QueryParams | None = None) -> Response:
        return self.send_request("GET", USERS, params=params)

    def create_user(
        self, data: TestUser, *, expected_status: int | None = 201
    ) -> Response:
        return self.send_request(
            "POST", USERS, data=data, expected_status=expected_status
        )

    def update_user(
        self, user_id: str, data: UserUpdate, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "PATCH",
            USER_BY_ID.format(user_id=user_id),
            data=data,
            expected_status=expected_status,
        )

    def delete_user(
        self, user_id: str, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "DELETE", USER_BY_ID.format(user_id=user_id), expected_status=expected_status
        )

    def delete_users(self, *user_ids: str) -> list[Response]:
        return [self.delete_user(user_id) for user_id in user_ids]
