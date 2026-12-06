from collections.abc import Mapping

from requests import Response, Session

from config.base_urls import AUTH_BASE_URL
from config.endpoints import CURRENT_USER, USER_BY_ID, USERS
from custom_requester.custom_requester import CustomRequester, QueryParams
from data.api_types import NewUser, UserUpdate


class UserApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=AUTH_BASE_URL)

    def get_current_user(
        self, headers: Mapping[str, str] | None = None
    ) -> Response:
        return self.send_request("GET", CURRENT_USER, headers=headers)

    def get_user_info(self, user_id: str) -> Response:
        return self.send_request("GET", USER_BY_ID.format(user_id=user_id))

    def get_users(self, params: QueryParams | None = None) -> Response:
        return self.send_request("GET", USERS, params=params)

    def create_user(self, data: NewUser) -> Response:
        return self.send_request("POST", USERS, data=data)

    def update_user(self, user_id: str, data: UserUpdate) -> Response:
        return self.send_request(
            "PATCH", USER_BY_ID.format(user_id=user_id), data=data
        )

    def delete_user(self, user_id: str) -> Response:
        return self.send_request(
            "DELETE", USER_BY_ID.format(user_id=user_id)
        )

    def delete_users(self, *user_ids: str) -> list[Response]:
        return [self.delete_user(user_id) for user_id in user_ids]
