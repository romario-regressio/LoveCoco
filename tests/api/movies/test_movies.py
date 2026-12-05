from typing import Any

from clients.api_manager import ApiManager
from utils.data_generator import DataGenerator


def test_get_movies(api_manager: ApiManager) -> None:
    response = api_manager.movies_api.get_movies(
        params={"page": 1, "pageSize": 2}
    )

    assert response.status_code == 200
    page = response.json()
    assert page["page"] == 1
    assert page["pageSize"] == 2
    assert isinstance(page["movies"], list)
    assert len(page["movies"]) <= 2


def test_get_movie(
    api_manager: ApiManager, created_movie: dict[str, Any]
) -> None:
    response = api_manager.movies_api.get_movie(created_movie["id"])

    assert response.status_code == 200
    movie = response.json()

    assert movie["id"] == created_movie["id"]
    assert movie["name"] == created_movie["name"]


def test_create_movie(
    admin_api: ApiManager, fake_movie: dict[str, Any], movie_ids: list[int]
) -> None:
    response = admin_api.movies_api.create_movie(fake_movie)

    assert response.status_code == 201
    movie = response.json()
    movie_ids.append(movie["id"])

    assert {field: movie[field] for field in fake_movie} == fake_movie


def test_update_movie(
    admin_api: ApiManager,
    api_manager: ApiManager,
    created_movie: dict[str, Any],
) -> None:
    movie_id = created_movie["id"]
    new_name = DataGenerator.generate_random_movie_name()

    updated = admin_api.movies_api.update_movie(movie_id, {"name": new_name})
    assert updated.status_code == 200

    response = api_manager.movies_api.get_movie(movie_id)

    assert response.status_code == 200
    assert response.json()["name"] == new_name


def test_delete_movie(
    admin_api: ApiManager,
    api_manager: ApiManager,
    created_movie: dict[str, Any],
    movie_ids: list[int],
) -> None:
    movie_id = created_movie["id"]

    deleted = admin_api.movies_api.delete_movie(movie_id)
    assert deleted.status_code == 200
    movie_ids.remove(movie_id)
    missing = api_manager.movies_api.get_movie(movie_id)

    assert missing.status_code == 404

    assert deleted.json()["id"] == movie_id
    assert missing.json()["message"] == "Фильм не найден"


def test_get_movies_by_price(
    api_manager: ApiManager,
    admin_api: ApiManager,
    fake_movie: dict[str, Any],
    movie_ids: list[int],
) -> None:
    data = {**fake_movie, "price": 250, "published": True}
    created = admin_api.movies_api.create_movie(data)
    assert created.status_code == 201
    movie = created.json()
    movie_ids.append(movie["id"])
    response = api_manager.movies_api.get_movies(
        params={"minPrice": 100, "maxPrice": 500, "createdAt": "desc"}
    )
    assert response.status_code == 200
    movies = response.json()["movies"]

    assert any(item["id"] == movie["id"] for item in movies)
    assert all(100 <= item["price"] <= 500 for item in movies)


def test_create_movie_without_name(
    admin_api: ApiManager, fake_movie: dict[str, Any]
) -> None:
    data = fake_movie.copy()
    data.pop("name")

    response = admin_api.movies_api.create_movie(data)

    assert response.status_code == 400
    assert "name should not be empty" in response.json()["message"]


def test_create_duplicate_movie(
    admin_api: ApiManager,
    created_movie: dict[str, Any],
    fake_movie: dict[str, Any],
) -> None:
    response = admin_api.movies_api.create_movie(fake_movie)

    assert response.status_code == 409
    message = response.json()["message"]
    assert message == "Фильм с таким названием уже существует"


def test_get_missing_movie(api_manager: ApiManager) -> None:
    response = api_manager.movies_api.get_movie(999999999)

    assert response.status_code == 404
    assert response.json()["message"] == "Фильм не найден"


def test_update_missing_movie(
    admin_api: ApiManager, fake_movie: dict[str, Any]
) -> None:
    response = admin_api.movies_api.update_movie(999999999, fake_movie)

    assert response.status_code == 404
    assert response.json()["message"] == "Фильм не найден"


def test_delete_missing_movie(admin_api: ApiManager) -> None:
    response = admin_api.movies_api.delete_movie(999999999)

    assert response.status_code == 404
    assert response.json()["message"] == "Фильм не найден"
