from typing import Any

from clients.api_manager import ApiManager


def test_get_genres(
    api_manager: ApiManager, created_genre: dict[str, Any]
) -> None:
    response = api_manager.genres_api.get_genres()

    assert response.status_code == 200
    genres = response.json()

    assert any(genre["id"] == created_genre["id"] for genre in genres)


def test_get_genre(
    api_manager: ApiManager, created_genre: dict[str, Any]
) -> None:
    response = api_manager.genres_api.get_genre(created_genre["id"])

    assert response.status_code == 200
    genre = response.json()

    assert genre["id"] == created_genre["id"]
    assert genre["name"] == created_genre["name"]


def test_create_genre(
    admin_api: ApiManager, fake_genre: dict[str, str], genre_ids: list[int]
) -> None:
    response = admin_api.genres_api.create_genre(fake_genre)

    assert response.status_code == 201
    genre = response.json()
    genre_ids.append(genre["id"])

    assert genre["id"]
    assert genre["name"] == fake_genre["name"]


def test_delete_genre(
    admin_api: ApiManager,
    api_manager: ApiManager,
    created_genre: dict[str, Any],
    genre_ids: list[int],
) -> None:
    genre_id = created_genre["id"]
    deleted = admin_api.genres_api.delete_genre(genre_id)
    assert deleted.status_code == 200
    genre_ids.remove(genre_id)
    missing = api_manager.genres_api.get_genre(genre_id)

    assert missing.status_code == 404

    assert deleted.json()["id"] == genre_id
    assert missing.json()["message"] == "Жанр не найден"
