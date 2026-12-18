from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from sqlalchemy.dialects.postgresql import ENUM

from db_models.base import Base


class MovieDBModel(Base):
    """Модель фильма."""

    __tablename__ = "movies"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    description = Column(String, nullable=False)
    image_url = Column(String)
    location = Column(ENUM("MSK", "SPB", name="Location", create_type=False), nullable=False)
    published = Column(Boolean, nullable=False)
    rating = Column(Float, nullable=False)
    genre_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False)

    def to_dict(self) -> dict[str, object]:
        """Возвращает значения столбцов модели."""
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}

    def __repr__(self) -> str:
        return f"<Movie(id={self.id!r}, name={self.name!r}, price={self.price!r})>"
