from http import HTTPStatus
import os
import sys
from collections.abc import Iterator
from datetime import UTC, datetime

import allure
import pytest
import requests
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from pytest_mock import MockerFixture

from test_services.service_fake_worldclockapi import WorldClockResponse, app as fake_clock_app
from test_services.service_what_is_today import DateTimeRequest, WhatIsTodayResponse, app as today_app


WORLD_CLOCK_URL = "http://worldclockapi.com/api/json/utc/now"
FAKE_CLOCK_PATH = "/fake/worldclockapi/api/json/utc/now"
WIREMOCK_CLOCK_PATH = "/wire/mock/api/json/utc/now"

pytestmark = [pytest.mark.api, pytest.mark.regression]


class WireMockRequest(BaseModel):
    method: str
    url: str


class WireMockHeaders(BaseModel):
    content_type: str = Field(default="application/json", serialization_alias="Content-Type")


class WireMockResponse(BaseModel):
    status: int
    jsonBody: WorldClockResponse
    headers: WireMockHeaders


class WireMockMapping(BaseModel):
    request: WireMockRequest
    response: WireMockResponse


class MappingId(BaseModel):
    id: str


class FakeClockQuery(BaseModel):
    at: str


def get_worldclockap_time() -> WorldClockResponse:
    response = requests.get(WORLD_CLOCK_URL, timeout=5)
    response.raise_for_status()
    return WorldClockResponse.model_validate_json(response.content)


@pytest.fixture
def today_client() -> Iterator[TestClient]:
    with TestClient(today_app) as client:
        yield client


@pytest.fixture
def fake_clock_client() -> Iterator[TestClient]:
    with TestClient(fake_clock_app) as client:
        yield client


@pytest.fixture
def wiremock_clock_url() -> Iterator[str]:
    base_url = os.getenv("WIREMOCK_URL")
    if not base_url:
        pytest.skip("Укажи WIREMOCK_URL для запущенного WireMock")

    base_url = base_url.rstrip("/")
    mappings_url = f"{base_url}/__admin/mappings"
    mapping = WireMockMapping(
        request=WireMockRequest(method="GET", url=WIREMOCK_CLOCK_PATH),
        response=WireMockResponse(
            status=HTTPStatus.OK,
            jsonBody=WorldClockResponse(
                id="1",
                currentDateTime="2025-03-08T00:00Z",
                utcOffset="00:00:00",
                isDayLightSavingsTime=False,
                dayOfTheWeek="Saturday",
                timeZoneName="UTC",
                currentFileTime=133858656000000000,
                ordinalDate="2025-067",
                serviceResponse=None,
            ),
            headers=WireMockHeaders(),
        ),
    )
    response = requests.post(mappings_url, json=mapping.model_dump(by_alias=True), timeout=5)
    response.raise_for_status()
    mapping_id = MappingId.model_validate_json(response.content).id
    try:
        yield f"{base_url}{WIREMOCK_CLOCK_PATH}"
    finally:
        requests.delete(f"{mappings_url}/{mapping_id}", timeout=5).raise_for_status()


def get_holiday(today_client: TestClient, current_date_time: str) -> str:
    request = DateTimeRequest(currentDateTime=current_date_time)
    response = today_client.post("/what_is_today", json=request.model_dump())
    assert response.status_code == HTTPStatus.OK
    return WhatIsTodayResponse.model_validate_json(response.content).message


def assert_current_utc_minute(current_date_time: str, started_at: datetime) -> None:
    actual = datetime.strptime(current_date_time, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
    earliest = started_at.replace(second=0, microsecond=0)
    latest = datetime.now(UTC).replace(second=0, microsecond=0)
    assert earliest <= actual <= latest


@allure.epic("Учебные примеры")
@allure.feature("HTTP-заглушки")
class TestTodayIsHolidayServiceAPI:
    @pytest.mark.skipif(
        os.getenv("RUN_LIVE_WORLDCLOCK") != "1", reason="Требуется внешний WorldClockAPI"
    )
    @allure.title("Живой WorldClockAPI возвращает текущую минуту UTC")
    def test_worldclockap(self) -> None:
        with allure.step("Получаем текущее время от WorldClockAPI"):
            started_at = datetime.now(UTC)
            world_clock = get_worldclockap_time()

        with allure.step("Проверяем, что сервис вернул текущую минуту UTC"):
            assert_current_utc_minute(world_clock.currentDateTime, started_at)

    @pytest.mark.skipif(
        os.getenv("RUN_LIVE_WORLDCLOCK") != "1", reason="Требуется внешний WorldClockAPI"
    )
    @allure.title("Сервис праздников обрабатывает дату живого WorldClockAPI")
    def test_what_is_today(self, today_client: TestClient) -> None:
        with allure.step("Получаем время и проверяем, что сервис вернул ответ о празднике"):
            world_clock = get_worldclockap_time()

            assert get_holiday(today_client, world_clock.currentDateTime)

    @allure.title("Новый год для даты, возвращённой Mock")
    def test_what_is_today_BY_MOCK(
        self, mocker: MockerFixture, today_client: TestClient
    ) -> None:
        with allure.step("Подменяем время на 1 января"):
            clock = mocker.patch(
                f"{__name__}.get_worldclockap_time",
                return_value=mocker.Mock(currentDateTime="2025-01-01T00:00Z"),
            )

        with allure.step("Проверяем, что сервис распознал Новый год и использовал заглушку"):
            world_clock = get_worldclockap_time()

            assert get_holiday(today_client, world_clock.currentDateTime) == "Новый год"
            clock.assert_called_once_with()

    @allure.title("День Победы для даты, возвращённой Stub")
    def test_what_is_today_BY_STUB(
        self, monkeypatch: pytest.MonkeyPatch, today_client: TestClient
    ) -> None:
        def stub_get_worldclockap_time() -> DateTimeRequest:
            return DateTimeRequest(currentDateTime="2025-05-09T00:00Z")

        with allure.step("Подменяем источник времени значением за 9 мая"):
            monkeypatch.setattr(
                sys.modules[__name__], "get_worldclockap_time", stub_get_worldclockap_time
            )

        with allure.step("Проверяем, что сервис распознал День Победы"):
            world_clock = get_worldclockap_time()

            assert get_holiday(today_client, world_clock.currentDateTime) == "День Победы"

    @allure.title("8 марта для даты, возвращённой WireMock")
    def test_what_is_today_BY_WIREMOCK(
        self, wiremock_clock_url: str, today_client: TestClient
    ) -> None:
        with allure.step("Получаем фиксированную дату из WireMock"):
            response = requests.get(wiremock_clock_url, timeout=5)
            response.raise_for_status()
            world_clock = WorldClockResponse.model_validate_json(response.content)

        with allure.step("Проверяем, что сервис распознал 8 марта"):
            assert get_holiday(today_client, world_clock.currentDateTime) == (
                "Международный женский день"
            )

    @allure.title("Fake API возвращает текущую минуту UTC")
    def test_fake_worldclockap(self, fake_clock_client: TestClient) -> None:
        with allure.step("Получаем текущее время от тестового сервиса"):
            started_at = datetime.now(UTC)
            response = fake_clock_client.get(FAKE_CLOCK_PATH)
            assert response.status_code == HTTPStatus.OK
            world_clock = WorldClockResponse.model_validate_json(response.content)

        with allure.step("Сверяем полученное время с текущей минутой UTC"):
            assert_current_utc_minute(world_clock.currentDateTime, started_at)

    @pytest.mark.parametrize(
        ("date", "expected_holiday"),
        [
            ("2025-02-13T21:43Z", "Сегодня нет праздников в России."),
            ("2025-11-04T00:00Z", "День народного единства"),
        ],
    )
    @allure.title("Сервис праздников обрабатывает дату Fake API ({param_id})")
    def test_fake_what_is_today(
        self,
        fake_clock_client: TestClient,
        today_client: TestClient,
        date: str,
        expected_holiday: str,
    ) -> None:
        with allure.step("Запрашиваем заданную дату у тестового сервиса"):
            response = fake_clock_client.get(FAKE_CLOCK_PATH, params=FakeClockQuery(at=date).model_dump())
            assert response.status_code == HTTPStatus.OK
            world_clock = WorldClockResponse.model_validate_json(response.content)

        with allure.step("Сравниваем результат с ожидаемым праздником"):
            assert get_holiday(today_client, world_clock.currentDateTime) == expected_holiday
