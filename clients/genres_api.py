from collections.abc import Mapping

from requests import Response, Session

from config.endpoints import GENRE_BY_ID, GENRES
from custom_requester.custom_requester import CustomRequester
from models.genre_models import GenreRequest


class GenresApi(CustomRequester):
    def __init__(self, session: Session, base_url: str) -> None:
        super().__init__(session=session, base_url=base_url)

    def get_genres(self) -> Response:
        return self.send_request("GET", GENRES)

    def create_genre(
        self, data: GenreRequest | Mapping[str, str], *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "POST", GENRES, data=data, expected_status=expected_status
        )

    def get_genre(self, genre_id: int) -> Response:
        return self.send_request(
            "GET", GENRE_BY_ID.format(genre_id=genre_id)
        )

    def delete_genre(
        self, genre_id: int, *, expected_status: int | None = None
    ) -> Response:
        return self.send_request(
            "DELETE", GENRE_BY_ID.format(genre_id=genre_id), expected_status=expected_status
        )
