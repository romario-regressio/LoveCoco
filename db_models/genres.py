from sqlalchemy import Column, Integer, String

from db_models.base import Base


class GenreDBModel(Base):
    __tablename__ = "genres"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
