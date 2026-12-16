from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db_models.genres import GenreDBModel
from db_models.movies import MovieDBModel
from db_models.payments import PaymentDBModel
from db_models.user import UserDBModel


class DBHelper:
    """Запросы к БД для тестов Cinescope."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session

    def create_test_user(self, user: UserDBModel) -> UserDBModel:
        self.db_session.add(user)
        self.db_session.commit()
        self.db_session.refresh(user)
        return user

    def get_user_by_id(self, user_id: str) -> UserDBModel | None:
        return self.db_session.get(UserDBModel, user_id)

    def get_user_by_email(self, email: str) -> UserDBModel | None:
        return self.db_session.query(UserDBModel).filter_by(email=email).first()

    def get_movie_by_name(self, name: str) -> MovieDBModel | None:
        return self.db_session.query(MovieDBModel).filter_by(name=name).first()

    def get_movie_by_id(self, movie_id: int) -> MovieDBModel | None:
        return self.db_session.query(MovieDBModel).filter_by(id=movie_id).first()

    def get_genre_by_id(self, genre_id: int) -> GenreDBModel | None:
        return self.db_session.get(GenreDBModel, genre_id, populate_existing=True)

    def count_payments(self, user_id: str, movie_id: int) -> int:
        query = select(func.count()).select_from(PaymentDBModel).filter_by(
            user_id=user_id, movie_id=movie_id
        )
        return self.db_session.execute(query).scalar_one()

    def user_exists_by_email(self, email: str) -> bool:
        return self.get_user_by_email(email) is not None

    def delete_user(self, user: UserDBModel) -> None:
        self.cleanup_test_data([user])

    def cleanup_test_data(self, objects_to_delete: list[UserDBModel | MovieDBModel]) -> None:
        for obj in objects_to_delete:
            self.db_session.delete(obj)
        self.db_session.commit()
