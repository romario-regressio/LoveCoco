from collections.abc import Iterator
from uuid import uuid4

import pytest
from requests import Session

from clients.api_manager import ApiManager
from config.credentials import ADMIN_EMAIL, ADMIN_PASSWORD
from data.api_types import Genre, Movie, MovieData, RegisteredUser
from data.auth.register_data import get_register_payload
from utils.data_generator import DataGenerator


@pytest.fixture
def api_manager() -> Iterator[ApiManager]:
    with Session() as session:
        yield ApiManager(session)


@pytest.fixture(scope="session")
def admin_api() -> Iterator[ApiManager]:
    with Session() as session:
        api = ApiManager(session)
        api.auth_api.authenticate((ADMIN_EMAIL, ADMIN_PASSWORD))
        yield api


@pytest.fixture
def fake_user() -> dict[str, str]:
    return get_register_payload()


@pytest.fixture
def user_ids(admin_api: ApiManager) -> Iterator[list[str]]:
    ids: list[str] = []
    yield ids
    for response in admin_api.user_api.delete_users(*ids):
        assert response.status_code == 200


@pytest.fixture
def registered_user(
    api_manager: ApiManager, fake_user: dict[str, str], user_ids: list[str]
) -> RegisteredUser:
    response = api_manager.auth_api.register_user(fake_user)
    assert response.status_code == 201
    user = response.json()
    user_ids.append(user["id"])
    return user


@pytest.fixture
def authenticated_user(
    api_manager: ApiManager,
    registered_user: RegisteredUser,
    fake_user: dict[str, str],
) -> RegisteredUser:
    api_manager.auth_api.authenticate(
        (fake_user["email"], fake_user["password"])
    )
    return registered_user


@pytest.fixture
def fake_movie() -> MovieData:
    return {
        "name": DataGenerator.generate_random_movie_name(),
        "imageUrl": "https://example.com/image.png",
        "price": DataGenerator.generate_random_price(),
        "description": DataGenerator.generate_random_description(),
        "location": DataGenerator.generate_random_location(),
        "published": DataGenerator.generate_random_published(),
        "genreId": DataGenerator.generate_random_genre_id(),
    }


@pytest.fixture
def movie_ids(admin_api: ApiManager) -> Iterator[list[int]]:
    ids: list[int] = []
    yield ids
    for movie_id in ids:
        response = admin_api.movies_api.delete_movie(movie_id)
        assert response.status_code == 200


@pytest.fixture
def created_movie(
    admin_api: ApiManager, fake_movie: MovieData, movie_ids: list[int]
) -> Movie:
    response = admin_api.movies_api.create_movie(fake_movie)
    assert response.status_code == 201
    movie = response.json()
    movie_ids.append(movie["id"])
    return movie


@pytest.fixture
def genre_ids(admin_api: ApiManager) -> Iterator[list[int]]:
    ids: list[int] = []
    yield ids
    for genre_id in ids:
        response = admin_api.genres_api.delete_genre(genre_id)
        assert response.status_code == 200


@pytest.fixture
def fake_genre() -> dict[str, str]:
    return {"name": f"Test genre {uuid4().hex[:12]}"}


@pytest.fixture
def created_genre(
    admin_api: ApiManager, fake_genre: dict[str, str], genre_ids: list[int]
) -> Genre:
    response = admin_api.genres_api.create_genre(fake_genre)
    assert response.status_code == 201
    genre = response.json()
    genre_ids.append(genre["id"])
    return genre
