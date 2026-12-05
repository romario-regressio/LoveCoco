from collections.abc import Mapping
from typing import Any

from requests import Response, Session

from config.endpoints import GENRE_BY_ID, GENRES
from custom_requester.custom_requester import CustomRequester


class GenresApi(CustomRequester):
    def __init__(self, session: Session, base_url: str) -> None:
        super().__init__(session=session, base_url=base_url)

    def get_genres(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            GENRES,
            **kwargs,
        )

    def create_genre(
        self,
        data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "POST",
            GENRES,
            data=data,
            **kwargs,
        )

    def get_genre(self, genre_id: int, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            GENRE_BY_ID.format(genre_id=genre_id),
            **kwargs,
        )

    def delete_genre(self, genre_id: int, **kwargs: Any) -> Response:
        return self.send_request(
            "DELETE",
            GENRE_BY_ID.format(genre_id=genre_id),
            **kwargs,
        )
