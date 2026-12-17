from http import HTTPStatus

import allure
import pytest
from pytest_check import check

from clients.api_manager import ApiManager
from db_requester.db_helpers import DBHelper
from models.common_models import ErrorResponse
from models.genre_models import GenreRequest, GenreResponse, GenresResponse


pytestmark = [
    pytest.mark.api,
    allure.epic("Cinescope API"),
    allure.feature("Жанры"),
]


@pytest.mark.smoke
@allure.title("Получение списка жанров")
def test_get_genres(api_manager: ApiManager, created_genre: GenreResponse) -> None:
    with allure.step("Запрашиваем список жанров"):
        response = api_manager.genres_api.get_genres()

    with allure.step("Проверяем, что тестовый жанр есть в списке"):
        assert response.status_code == HTTPStatus.OK
        genres = GenresResponse.model_validate_json(response.content)
        check.is_in(created_genre, genres.root)


@pytest.mark.smoke
@allure.title("Получение жанра по ID")
def test_get_genre(api_manager: ApiManager, created_genre: GenreResponse) -> None:
    with allure.step("Запрашиваем тестовый жанр по ID"):
        response = api_manager.genres_api.get_genre(created_genre.id)

    with allure.step("Сверяем ответ с данными созданного жанра"):
        assert response.status_code == HTTPStatus.OK
        check.equal(GenreResponse.model_validate_json(response.content), created_genre)


@pytest.mark.regression
@pytest.mark.db
@pytest.mark.parametrize("suffix", ["Adventure", "Приключения"], ids=["latin", "cyrillic"])
@allure.title("Создание жанра и проверка в БД ({param_id})")
def test_create_genre(
    admin_api: ApiManager,
    fake_genre: GenreRequest,
    genre_ids: list[int],
    db_helper: DBHelper,
    suffix: str,
) -> None:
    request = GenreRequest(name=f"{fake_genre.name} {suffix}")
    with allure.step("Создаём жанр и валидируем ответ"):
        response = admin_api.genres_api.create_genre(request, expected_status=HTTPStatus.CREATED)
        genre = GenreResponse.model_validate_json(response.content)
        genre_ids.append(genre.id)
        check.equal(genre.name, request.name)

    with allure.step("Сверяем ID и название жанра в БД"):
        stored = db_helper.get_genre_by_id(genre.id)
        assert stored is not None
        check.equal(stored.id, genre.id)
        check.equal(stored.name, genre.name)


@pytest.mark.regression
@allure.title("Удаление жанра")
def test_delete_genre(
    admin_api: ApiManager, api_manager: ApiManager, created_genre: GenreResponse, genre_ids: list[int]
) -> None:
    with allure.step("Удаляем тестовый жанр и снимаем его с автоочистки"):
        genre_id = created_genre.id
        deleted = admin_api.genres_api.delete_genre(genre_id, expected_status=HTTPStatus.OK)
        genre_ids.remove(genre_id)
    with allure.step("Проверяем, что удалённый жанр больше не находится по ID"):
        missing = api_manager.genres_api.get_genre(genre_id)

        assert missing.status_code == HTTPStatus.NOT_FOUND
        check.equal(GenreResponse.model_validate_json(deleted.content).id, genre_id)
        check.equal(ErrorResponse.model_validate_json(missing.content).message, "Жанр не найден")
