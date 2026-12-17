import json
import logging
import os
from collections.abc import Mapping

import allure
import requests
from pydantic import BaseModel

SENSITIVE_FIELDS = frozenset((
    "authorization", "cookie", "set-cookie", "password", "passwordrepeat",
    "accesstoken", "refreshtoken", "token", "cardnumber", "cardholder",
    "expirationdate", "securitycode",
))


def redact(value: object) -> object:
    if isinstance(value, Mapping):
        return dict(
            (key, "[REDACTED]" if key.lower() in SENSITIVE_FIELDS else redact(item))
            for key, item in value.items()
        )
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def log_json(value: str, *, indent: int | None = None) -> str:
    try:
        return json.dumps(redact(json.loads(value)), indent=indent, ensure_ascii=False)
    except (ValueError, TypeError):
        return "[non-JSON body omitted]"


class CustomRequester:
    base_headers = requests.structures.CaseInsensitiveDict((
        ("Content-Type", "application/json"),
        ("Accept", "application/json"),
    ))

    def __init__(self, session: requests.Session, base_url: str) -> None:
        self.session = session
        self.base_url = base_url
        self.headers = self.base_headers.copy()
        self.session.headers.update(self.base_headers)
        self.logger = logging.getLogger(__name__)

    def send_request(
        self,
        method: str,
        endpoint: str,
        data: Mapping[str, object] | BaseModel | None = None,
        params: Mapping[str, object] | BaseModel | None = None,
        expected_status: int | None = None,
        need_logging: bool = True,
        *,
        headers: Mapping[str, str] | None = None,
    ) -> requests.Response:
        with allure.step("Отправить HTTP-запрос"):
            url = f"{self.base_url}{endpoint}"
            if isinstance(data, BaseModel):
                data = data.model_dump(mode="json", exclude_unset=True, by_alias=True)
            if isinstance(params, BaseModel):
                params = params.model_dump(
                    mode="json", exclude_unset=True, exclude_none=True, by_alias=True
                )

            response = self.session.request(
                method, url, json=data, params=params, headers=headers, timeout=15
            )

            if need_logging:
                self.log_request_and_response(response)

            if expected_status is not None:
                assert response.status_code == expected_status, (
                    f"Expected status {expected_status}, got {response.status_code}"
                )

            return response

    def update_session_headers(self, headers: Mapping[str, str]) -> None:
        with allure.step("Обновить заголовки сессии"):
            self.session.headers.update(headers)

    def log_request_and_response(self, response: requests.Response) -> None:
        with allure.step("Записать HTTP-запрос и ответ в лог"):
            try:
                request = response.request
                GREEN = '\033[32m'
                RED = '\033[31m'
                RESET = '\033[0m'

                full_test_name = f"pytest {os.environ.get('PYTEST_CURRENT_TEST', '').replace(' (call)', '')}"
                headers = " \\\n".join(
                    f"-H '{header}: {'[REDACTED]' if header.lower() in SENSITIVE_FIELDS else value}'"
                    for header, value in request.headers.items()
                )

                body = ""
                if hasattr(request, 'body') and request.body is not None:
                    if isinstance(request.body, bytes):
                        body = request.body.decode('utf-8')
                    elif isinstance(request.body, str):
                        body = request.body
                    body = f"-d '{log_json(body)}' \n" if body and body != '{}' else ''

                self.logger.info(f"\n{'=' * 40} REQUEST {'=' * 40}")
                self.logger.info(
                    f"{GREEN}{full_test_name}{RESET}\n"
                    f"curl -X {request.method} '{request.url}' \\\n"
                    f"{headers} \\\n"
                    f"{body}"
                )

                response_status = response.status_code
                is_success = response.ok
                response_data = log_json(response.text, indent=4) if response.text else ""

                self.logger.info(f"\n{'=' * 40} RESPONSE {'=' * 40}")
                if not is_success:
                    self.logger.info(
                        f"\tSTATUS_CODE: {RED}{response_status}{RESET}\n"
                        f"\tDATA: {RED}{response_data}{RESET}"
                    )
                else:
                    self.logger.info(
                        f"\tSTATUS_CODE: {GREEN}{response_status}{RESET}\n"
                        f"\tDATA:\n{response_data}"
                    )
                self.logger.info(f"{'=' * 80}\n")
            except Exception as e:
                self.logger.error(f"\nLogging failed: {type(e)} - {e}")
