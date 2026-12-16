from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, RootModel

from models.common_models import PageResponse


class PaymentRequest(BaseModel):
    movieId: int
    amount: int = Field(ge=1)


class PaymentCard(BaseModel):
    cardNumber: str
    cardHolder: str
    expirationDate: str
    securityCode: int


class CreatePaymentRequest(PaymentRequest):
    card: PaymentCard


class PaymentWithoutCard(PaymentRequest):
    """Негативный запрос с пропущенным или null-полем card."""

    card: None = None


class PaymentResponse(BaseModel):
    id: int
    userId: str
    movieId: int
    status: Literal["SUCCESS", "INVALID_CARD", "ERROR"]
    amount: int
    total: int
    createdAt: datetime


class PaymentsResponse(RootModel[list[PaymentResponse]]):
    pass


class PaymentsPage(PageResponse):
    payments: list[PaymentResponse]
