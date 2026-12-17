import allure
from requests import Response, Session

from config.endpoints import MOVIE_BY_ID, MOVIES
from custom_requester.custom_requester import CustomRequester
from models.movie_models import MoviesQuery, MovieWithoutName, UpdateMovieRequest


class MoviesApi(CustomRequester):
    def __init__(self, session: Session, base_url: str) -> None:
        super().__init__(session=session, base_url=base_url)

    @allure.step("Получить страницу фильмов")
    def get_movies(self, params: MoviesQuery | None = None) -> Response:
        return self.send_request("GET", MOVIES, params=params)

    @allure.step("Создать фильм")
    def create_movie(
        self, data: MovieWithoutName, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "POST", MOVIES, data=data, expected_status=expected_status
        )

    @allure.step("Получить фильм")
    def get_movie(self, movie_id: int) -> Response:
        return self.send_request(
            "GET", MOVIE_BY_ID.format(movie_id=movie_id)
        )

    @allure.step("Удалить фильм")
    def delete_movie(
        self, movie_id: int, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "DELETE", MOVIE_BY_ID.format(movie_id=movie_id), expected_status=expected_status
        )

    @allure.step("Обновить фильм")
    def update_movie(
        self, movie_id: int, data: UpdateMovieRequest
    ) -> Response:
        return self.send_request(
            "PATCH", MOVIE_BY_ID.format(movie_id=movie_id), data=data
        )
