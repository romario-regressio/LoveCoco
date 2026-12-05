from collections.abc import Mapping
from typing import Any

from requests import Response, Session

from config.base_urls import PAYMENT_BASE_URL
from config.endpoints import (
    ALL_PAYMENTS,
    CREATE_PAYMENT,
    MY_PAYMENTS,
    USER_PAYMENTS,
)
from custom_requester.custom_requester import CustomRequester


class PaymentApi(CustomRequester):
    def __init__(self, session: Session) -> None:
        super().__init__(session=session, base_url=PAYMENT_BASE_URL)

    def create_payment(
        self,
        data: Mapping[str, object],
        **kwargs: Any,
    ) -> Response:
        return self.send_request(
            "POST",
            CREATE_PAYMENT,
            data=data,
            **kwargs,
        )

    def get_my_payments(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            MY_PAYMENTS,
            **kwargs,
        )

    def get_user_payments(self, user_id: str, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            USER_PAYMENTS.format(user_id=user_id),
            **kwargs,
        )

    def get_all_payments(self, **kwargs: Any) -> Response:
        return self.send_request(
            "GET",
            ALL_PAYMENTS,
            **kwargs,
        )
