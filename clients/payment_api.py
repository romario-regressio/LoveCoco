from requests import Response, Session

from config.base_urls import PAYMENT_BASE_URL
from config.endpoints import (
    ALL_PAYMENTS,
    CREATE_PAYMENT,
    MY_PAYMENTS,
    USER_PAYMENTS,
)
from custom_requester.custom_requester import CustomRequester, QueryParams
from models.common_models import PaginationQuery
from models.payment_models import CreatePaymentRequest, PaymentWithoutCard


class PaymentApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=PAYMENT_BASE_URL)

    def create_payment(self, data: CreatePaymentRequest | PaymentWithoutCard) -> Response:
        return self.send_request("POST", CREATE_PAYMENT, data=data)

    def get_my_payments(self) -> Response:
        return self.send_request("GET", MY_PAYMENTS)

    def get_user_payments(self, user_id: str) -> Response:
        return self.send_request(
            "GET", USER_PAYMENTS.format(user_id=user_id)
        )

    def get_all_payments(
        self, params: PaginationQuery | QueryParams | None = None
    ) -> Response:
        return self.send_request("GET", ALL_PAYMENTS, params=params)
