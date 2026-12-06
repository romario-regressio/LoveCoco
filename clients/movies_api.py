from requests import Response, Session

from config.endpoints import MOVIE_BY_ID, MOVIES
from custom_requester.custom_requester import CustomRequester, QueryParams
from data.api_types import MovieData


class MoviesApi(CustomRequester):
    def __init__(self, session: Session, base_url: str) -> None:
        super().__init__(session=session, base_url=base_url)

    def get_movies(self, params: QueryParams | None = None) -> Response:
        return self.send_request("GET", MOVIES, params=params)

    def create_movie(self, data: MovieData) -> Response:
        return self.send_request("POST", MOVIES, data=data)

    def get_movie(self, movie_id: int) -> Response:
        return self.send_request(
            "GET", MOVIE_BY_ID.format(movie_id=movie_id)
        )

    def delete_movie(self, movie_id: int) -> Response:
        return self.send_request(
            "DELETE", MOVIE_BY_ID.format(movie_id=movie_id)
        )

    def update_movie(self, movie_id: int, data: MovieData) -> Response:
        return self.send_request(
            "PATCH", MOVIE_BY_ID.format(movie_id=movie_id), data=data
        )
