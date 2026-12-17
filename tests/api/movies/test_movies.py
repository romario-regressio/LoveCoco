from collections.abc import Callable
from http import HTTPStatus

import allure
import pytest
from pytest_check import check

from clients.api_manager import ApiManager
from constants.roles import Roles
from db_requester.db_helpers import DBHelper
from entities.user import User
from models.common_models import ErrorResponse
from models.movie_models import (
    CreateMovieRequest,
    MovieDetails,
    MovieResponse,
    MoviesPage,
    MoviesQuery,
    MovieWithoutName,
    UpdateMovieRequest,
)
from utils.data_generator import DataGenerator


pytestmark = [
    pytest.mark.api,
    allure.epic("Cinescope API"),
    allure.feature("Фильмы"),
]


@pytest.mark.smoke
@allure.title("Получение страницы фильмов")
def test_get_movies(api_manager: ApiManager) -> None:
    with allure.step("Запрашиваем первую страницу из двух фильмов"):
        response = api_manager.movies_api.get_movies(MoviesQuery(page=1, pageSize=2))
        assert response.status_code == HTTPStatus.OK
        page = MoviesPage.model_validate_json(response.content)

    with allure.step("Сверяем номер страницы и ограничение на число фильмов"):
        check.equal(page.page, 1)
        check.equal(page.pageSize, 2)
        check.less_equal(len(page.movies), 2)


@pytest.mark.smoke
@allure.title("Получение фильма по ID")
def test_get_movie(api_manager: ApiManager, created_movie: MovieResponse) -> None:
    with allure.step("Запрашиваем карточку тестового фильма"):
        response = api_manager.movies_api.get_movie(created_movie.id)

    with allure.step("Сверяем ID и название с созданным фильмом"):
        assert response.status_code == HTTPStatus.OK
        movie = MovieDetails.model_validate_json(response.content)
        check.equal(movie.id, created_movie.id)
        check.equal(movie.name, created_movie.name)


@pytest.mark.regression
@pytest.mark.db
@allure.title("Создание фильма и проверка записи в PostgreSQL")
def test_create_movie(
    super_admin: User, fake_movie: CreateMovieRequest, movie_ids: list[int], db_helper: DBHelper
) -> None:
    with allure.step("Создаём фильм и валидируем ответ"):
        response = super_admin.api.movies_api.create_movie(fake_movie, expected_status=HTTPStatus.CREATED)
        movie = MovieResponse.model_validate_json(response.content)
        movie_ids.append(movie.id)
        check.equal(movie.name, fake_movie.name)
        check.equal(movie.imageUrl, fake_movie.imageUrl)
        check.equal(movie.price, fake_movie.price)
        check.equal(movie.description, fake_movie.description)
        check.equal(movie.location, fake_movie.location)
        check.equal(movie.published, fake_movie.published)
        check.equal(movie.genreId, fake_movie.genreId)

    with allure.step("Сверяем сохранённые поля фильма в БД"):
        stored = db_helper.get_movie_by_id(movie.id)
        assert stored is not None
        check.equal(stored.name, movie.name)
        check.equal(stored.price, movie.price)
        check.equal(stored.genre_id, movie.genreId)
        check.equal(stored.location, movie.location)


@pytest.mark.regression
@pytest.mark.slow
@allure.title("Фильм может создать супер-администратор, обычный пользователь получает 403")
def test_create_movie_common_user(
    common_user: User, super_admin: User, fake_movie: CreateMovieRequest, movie_ids: list[int]
) -> None:
    with allure.step("Проверяем, что обычному пользователю запрещено создать фильм"):
        denied = common_user.api.movies_api.create_movie(fake_movie)
        if denied.status_code == HTTPStatus.CREATED:
            movie_ids.append(MovieResponse.model_validate_json(denied.content).id)
        assert denied.status_code == HTTPStatus.FORBIDDEN
        check.equal(ErrorResponse.model_validate_json(denied.content).statusCode, HTTPStatus.FORBIDDEN)

    with allure.step("Проверяем, что супер-администратор может создать тот же фильм"):
        created = super_admin.api.movies_api.create_movie(fake_movie, expected_status=HTTPStatus.CREATED)
        movie = MovieResponse.model_validate_json(created.content)
        movie_ids.append(movie.id)
        check.equal(movie.name, fake_movie.name)


@pytest.mark.regression
@allure.title("Обновление названия фильма")
def test_update_movie(
    super_admin: User, api_manager: ApiManager, created_movie: MovieResponse
) -> None:
    movie_id = created_movie.id
    new_name = DataGenerator.generate_random_movie_name()

    with allure.step("Меняем название и проверяем ответ на обновление"):
        updated = super_admin.api.movies_api.update_movie(movie_id, UpdateMovieRequest(name=new_name))
        assert updated.status_code == HTTPStatus.OK
        check.equal(MovieResponse.model_validate_json(updated.content).name, new_name)

    with allure.step("Запрашиваем карточку и проверяем, что название сохранилось"):
        response = api_manager.movies_api.get_movie(movie_id)
        assert response.status_code == HTTPStatus.OK
        check.equal(MovieDetails.model_validate_json(response.content).name, new_name)


@pytest.mark.regression
@pytest.mark.parametrize(
    "user_fixture,expected_status",
    [
        pytest.param("common_user", HTTPStatus.FORBIDDEN, marks=pytest.mark.slow, id=Roles.USER.value),
        pytest.param("admin", HTTPStatus.FORBIDDEN, marks=pytest.mark.slow, id=Roles.ADMIN.value),
        pytest.param("super_admin", HTTPStatus.OK, id=Roles.SUPER_ADMIN.value),
    ],
)
@allure.title("Права на удаление фильма ({param_id})")
def test_delete_movie(
    request: pytest.FixtureRequest,
    user_fixture: str,
    expected_status: HTTPStatus,
    api_manager: ApiManager,
    created_movie: MovieResponse,
    movie_ids: list[int],
) -> None:
    user: User = request.getfixturevalue(user_fixture)
    movie_id = created_movie.id

    with allure.step(f"Отправляем DELETE от роли {user_fixture}"):
        deleted = user.api.movies_api.delete_movie(movie_id)
        if deleted.status_code == HTTPStatus.OK:
            movie_ids.remove(movie_id)
        assert deleted.status_code == expected_status

    with allure.step("Проверяем состояние фильма после запроса"):
        movie = api_manager.movies_api.get_movie(movie_id)
        if expected_status == HTTPStatus.OK:
            check.equal(MovieDetails.model_validate_json(deleted.content).id, movie_id)
            assert movie.status_code == HTTPStatus.NOT_FOUND
            check.equal(ErrorResponse.model_validate_json(movie.content).message, "Фильм не найден")
        else:
            check.equal(ErrorResponse.model_validate_json(deleted.content).statusCode, HTTPStatus.FORBIDDEN)
            assert movie.status_code == HTTPStatus.OK
            check.equal(MovieDetails.model_validate_json(movie.content).id, movie_id)


@pytest.mark.regression
@pytest.mark.parametrize(
    "filter_params,matches_filter",
    [
        (MoviesQuery(minPrice=100, maxPrice=500, createdAt="desc"),
         lambda movie: 100 <= movie.price <= 500),
        (MoviesQuery(locations=["MSK"], createdAt="desc"), lambda movie: movie.location == "MSK"),
        (MoviesQuery(genreId=7, createdAt="desc"), lambda movie: movie.genreId == 7),
    ],
    ids=["price", "location", "genre"],
)
@allure.title("Фильтрация страницы фильмов ({param_id})")
def test_get_movies_by_filter(
    api_manager: ApiManager,
    super_admin: User,
    fake_movie: CreateMovieRequest,
    movie_ids: list[int],
    filter_params: MoviesQuery,
    matches_filter: Callable[[MovieResponse], bool],
) -> None:
    matching_movie = CreateMovieRequest(
        name=fake_movie.name, imageUrl=fake_movie.imageUrl, description=fake_movie.description,
        price=250, location="MSK", genreId=7, published=True,
    )
    other_movie = CreateMovieRequest(
        name=DataGenerator.generate_random_movie_name(), imageUrl=fake_movie.imageUrl,
        description=fake_movie.description, price=750, location="SPB", genreId=8, published=True,
    )
    movies_api = super_admin.api.movies_api
    with allure.step("Создаём подходящий и неподходящий фильмы"):
        matching_response = movies_api.create_movie(matching_movie, expected_status=HTTPStatus.CREATED)
        matching = MovieResponse.model_validate_json(matching_response.content)
        movie_ids.append(matching.id)
        other_response = movies_api.create_movie(other_movie, expected_status=HTTPStatus.CREATED)
        other = MovieResponse.model_validate_json(other_response.content)
        movie_ids.append(other.id)

    with allure.step("Проверяем состав и поля отфильтрованной страницы"):
        response = api_manager.movies_api.get_movies(filter_params)
        assert response.status_code == HTTPStatus.OK
        page = MoviesPage.model_validate_json(response.content)
        returned_ids = {movie.id for movie in page.movies}
        check.is_in(matching.id, returned_ids)
        check.is_not_in(other.id, returned_ids)
        check.is_true(all(matches_filter(movie) for movie in page.movies))


@pytest.mark.regression
@allure.title("Ошибка при создании фильма без названия")
def test_create_movie_without_name(
    super_admin: User, fake_movie: CreateMovieRequest, movie_ids: list[int]
) -> None:
    with allure.step("Отправляем запрос без обязательного названия фильма"):
        data = MovieWithoutName(
            imageUrl=fake_movie.imageUrl,
            price=fake_movie.price,
            description=fake_movie.description,
            location=fake_movie.location,
            published=fake_movie.published,
            genreId=fake_movie.genreId,
        )
        response = super_admin.api.movies_api.create_movie(data)
        if response.status_code == HTTPStatus.CREATED:
            movie_ids.append(MovieResponse.model_validate_json(response.content).id)

    with allure.step("Проверяем, что API отклонил запрос из-за пустого названия"):
        assert response.status_code == HTTPStatus.BAD_REQUEST
        check.is_in("name should not be empty", ErrorResponse.model_validate_json(response.content).message)


@pytest.mark.regression
@allure.title("Ошибка при создании фильма с повторяющимся названием")
def test_create_duplicate_movie(
    super_admin: User, created_movie: MovieResponse, fake_movie: CreateMovieRequest
) -> None:
    with allure.step("Пытаемся создать фильм с уже занятым названием"):
        response = super_admin.api.movies_api.create_movie(fake_movie)

    with allure.step("Проверяем код конфликта и сообщение о дубликате"):
        assert response.status_code == HTTPStatus.CONFLICT
        error = ErrorResponse.model_validate_json(response.content)
        check.equal(error.message, "Фильм с таким названием уже существует")


@pytest.mark.regression
@allure.title("Получение отсутствующего фильма")
def test_get_missing_movie(api_manager: ApiManager) -> None:
    with allure.step("Запрашиваем фильм по отсутствующему ID"):
        response = api_manager.movies_api.get_movie(999999999)

    with allure.step("Проверяем, что API сообщает об отсутствии фильма"):
        assert response.status_code == HTTPStatus.NOT_FOUND
        check.equal(ErrorResponse.model_validate_json(response.content).message, "Фильм не найден")


@pytest.mark.regression
@allure.title("Обновление отсутствующего фильма")
def test_update_missing_movie(super_admin: User) -> None:
    with allure.step("Пытаемся изменить название фильма с отсутствующим ID"):
        data = UpdateMovieRequest(name=DataGenerator.generate_random_movie_name())
        response = super_admin.api.movies_api.update_movie(999999999, data)

    with allure.step("Проверяем, что API отклонил обновление отсутствующего фильма"):
        assert response.status_code == HTTPStatus.NOT_FOUND
        check.equal(ErrorResponse.model_validate_json(response.content).message, "Фильм не найден")


@pytest.mark.regression
@allure.title("Удаление отсутствующего фильма")
def test_delete_missing_movie(super_admin: User) -> None:
    with allure.step("Пытаемся удалить фильм с отсутствующим ID"):
        response = super_admin.api.movies_api.delete_movie(999999999)

    with allure.step("Проверяем, что API сообщает об отсутствии фильма"):
        assert response.status_code == HTTPStatus.NOT_FOUND
        check.equal(ErrorResponse.model_validate_json(response.content).message, "Фильм не найден")
