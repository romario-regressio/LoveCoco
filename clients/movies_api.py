from requests import Response, Session

from config.endpoints import MOVIE_BY_ID, MOVIES
from custom_requester.custom_requester import CustomRequester, QueryParams
from models.movie_models import CreateMovieRequest, MoviesQuery, MovieWithoutName, UpdateMovieRequest


class MoviesApi(CustomRequester):
    def __init__(self, session: Session, base_url: str) -> None:
        super().__init__(session=session, base_url=base_url)

    def get_movies(self, params: MoviesQuery | QueryParams | None = None) -> Response:
        return self.send_request("GET", MOVIES, params=params)

    def create_movie(
        self, data: MovieWithoutName, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "POST", MOVIES, data=data, expected_status=expected_status
        )

    def get_movie(self, movie_id: int) -> Response:
        return self.send_request(
            "GET", MOVIE_BY_ID.format(movie_id=movie_id)
        )

    def delete_movie(
        self, movie_id: int, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "DELETE", MOVIE_BY_ID.format(movie_id=movie_id), expected_status=expected_status
        )

    def update_movie(
        self, movie_id: int, data: UpdateMovieRequest | CreateMovieRequest
    ) -> Response:
        return self.send_request(
            "PATCH", MOVIE_BY_ID.format(movie_id=movie_id), data=data
        )
