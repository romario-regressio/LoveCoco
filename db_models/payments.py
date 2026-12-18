from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import ENUM

from db_models.base import Base


class PaymentDBModel(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, nullable=False)
    movie_id = Column(Integer, nullable=False)
    status = Column(ENUM("SUCCESS", "INVALID_CARD", "ERROR", name="Status", create_type=False))
    amount = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False)
