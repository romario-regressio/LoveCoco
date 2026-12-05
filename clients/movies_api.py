from collections.abc import Mapping
from typing import Any

from requests import Response, Session

from config.endpoints import MOVIE_BY_ID, MOVIES
from custom_requester.custom_requester import CustomRequester


class MoviesApi(CustomRequester):
    def __init__(self, session: Session, base_url: str) -> None:
        super().__init__(session=session, base_url=base_url)

    def get_movies(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            MOVIES,
            **kwargs,
        )

    def create_movie(
        self,
        data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "POST",
            MOVIES,
            data=data,
            **kwargs,
        )

    def get_movie(self, movie_id: int, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            MOVIE_BY_ID.format(movie_id=movie_id),
            **kwargs,
        )

    def delete_movie(self, movie_id: int, **kwargs: Any) -> Response:
        return self.send_request(
            "DELETE",
            MOVIE_BY_ID.format(movie_id=movie_id),
            **kwargs,
        )

    def update_movie(
        self,
        movie_id: int,
        data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "PATCH",
            MOVIE_BY_ID.format(movie_id=movie_id),
            data=data,
            **kwargs,
        )
