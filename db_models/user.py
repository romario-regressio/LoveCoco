from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import ARRAY, ENUM

from constants.roles import Roles
from db_models.base import Base


class UserDBModel(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    email = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    verified = Column(Boolean, nullable=False)
    banned = Column(Boolean, nullable=False)
    roles = Column(ARRAY(ENUM(Roles, name="Role", create_type=False)))

    def to_dict(self) -> dict[str, object]:
        """Возвращает значения столбцов модели."""
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}

    def __repr__(self) -> str:
        return f"<User(id={self.id!r}, email={self.email!r})>"
