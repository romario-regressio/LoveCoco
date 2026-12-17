from datetime import UTC, datetime
from http import HTTPStatus

import allure
import pytest
from pytest_check import check
from pytest_mock import MockerFixture
from requests import Response

from clients.api_manager import ApiManager
from constants.roles import Roles
from db_requester.db_helpers import DBHelper
from models.base_models import CreatedUserId, LoginRequest, LoginResponse, RegisterUserResponse, TokenResponse
from models.base_models import TestUser as UserData
from models.common_models import ErrorResponse, MessageResponse


pytestmark = pytest.mark.api


@allure.epic("Cinescope API")
@allure.feature("Авторизация")
class TestAuth:
    @pytest.mark.smoke
    @pytest.mark.db
    @allure.title("Регистрация пользователя и проверка записи в БД")
    def test_register_user(
        self,
        api_manager: ApiManager,
        test_user: UserData,
        user_ids: list[str],
        db_helper: DBHelper,
    ) -> None:
        with allure.step("Регистрируем пользователя и валидируем ответ"):
            response = api_manager.auth_api.register_user(test_user, expected_status=HTTPStatus.CREATED)
            user_ids.append(CreatedUserId.model_validate_json(response.content).id)
            user = RegisterUserResponse.model_validate_json(response.content)

            check.equal(user.email, test_user.email)
            check.equal(user.fullName, test_user.fullName)
            check.is_true(user.id)
            check.is_in(Roles.USER, user.roles)

        with allure.step("Сверяем ID, данные и роль зарегистрированного пользователя в БД"):
            stored = db_helper.get_user_by_email(test_user.email)
            assert stored is not None
            check.equal(stored.id, user.id)
            check.equal(stored.full_name, user.fullName)
            check.equal(stored.roles, user.roles)

    @pytest.mark.regression
    @allure.title("Тест регистрации пользователя с помощью Mock")
    @allure.severity(allure.severity_level.MINOR)
    def test_register_user_mock(
        self, api_manager: ApiManager, test_user: UserData, mocker: MockerFixture
    ) -> None:
        with allure.step("Подменяем ответ register_user"):
            payload = RegisterUserResponse(
                id="test-user-id",
                email=test_user.email,
                fullName=test_user.fullName,
                verified=True,
                banned=False,
                roles=[Roles.USER],
                createdAt=datetime(2025, 1, 1, tzinfo=UTC),
            )
            mock_response = mocker.Mock(
                spec=Response, status_code=HTTPStatus.CREATED, content=payload.model_dump_json().encode()
            )
            register_user = mocker.patch.object(
                api_manager.auth_api, "register_user", return_value=mock_response
            )

        with allure.step("Получаем и валидируем ответ регистрации"):
            response = api_manager.auth_api.register_user(test_user, expected_status=HTTPStatus.CREATED)
            register_user.assert_called_once_with(test_user, expected_status=HTTPStatus.CREATED)
            user = RegisterUserResponse.model_validate_json(response.content)

        with allure.step("Проверяем поля пользователя"):
            with allure.step("Проверяем имя и email"):
                check.equal(user.fullName, test_user.fullName, "Не совпадает fullName")
                check.equal(user.email, test_user.email, "Не совпадает email")

            with allure.step("Проверяем, что пользователь не заблокирован"):
                check.equal(user.banned, False, "Поле banned должно быть False")

    @pytest.mark.smoke
    @allure.title("Вход зарегистрированного пользователя")
    def test_register_and_login_user(
        self, api_manager: ApiManager, registered_user: RegisterUserResponse, test_user: UserData
    ) -> None:
        with allure.step("Входим с данными зарегистрированного пользователя"):
            login_data = LoginRequest(email=test_user.email, password=test_user.password)
            response = api_manager.auth_api.login_user(login_data)

        with allure.step("Проверяем, что токен выдан для нужного пользователя"):
            assert response.status_code == HTTPStatus.OK
            result = LoginResponse.model_validate_json(response.content)
            assert result.accessToken
            check.equal(result.user.email, registered_user.email)
            check.equal(result.user.id, registered_user.id)

    @pytest.mark.regression
    @allure.title("После выхода токен обновления перестаёт работать")
    def test_logout(self, api_manager: ApiManager, authenticated_user: RegisterUserResponse) -> None:
        with allure.step("Выходим из системы и проверяем удаление cookie"):
            response = api_manager.auth_api.logout()

            assert response.status_code == HTTPStatus.OK
            check.is_true(MessageResponse.model_validate_json(response.content).message)
            check.is_false(
                "refresh_token" in api_manager.auth_api.session.cookies,
                "После выхода осталась cookie refresh_token",
            )
        with allure.step("Проверяем, что после выхода обновление токенов отклоняется"):
            response = api_manager.auth_api.refresh_tokens()
            assert response.status_code == HTTPStatus.UNAUTHORIZED
            check.equal(ErrorResponse.model_validate_json(response.content).statusCode, HTTPStatus.UNAUTHORIZED)

    @pytest.mark.regression
    @allure.title("Обновлённый токен даёт доступ к профилю")
    def test_refresh_tokens(
        self, api_manager: ApiManager, authenticated_user: RegisterUserResponse
    ) -> None:
        with allure.step("Обновляем токен и проверяем ответ сервера"):
            response = api_manager.auth_api.refresh_tokens()

            assert response.status_code == HTTPStatus.OK
            token = TokenResponse.model_validate_json(response.content)
        with allure.step("Запрашиваем профиль с новым токеном и сверяем ID"):
            api_manager.auth_api.set_access_token(token.accessToken)
            response = api_manager.user_api.get_current_user()

            assert response.status_code == HTTPStatus.OK
            check.equal(RegisterUserResponse.model_validate_json(response.content).id, authenticated_user.id)

    @pytest.mark.regression
    @pytest.mark.parametrize("token", ["invalid-test-token", "00000000-0000-0000-0000-000000000000"])
    @allure.title("Подтверждение почты с недействительным токеном")
    def test_confirm_email_with_invalid_token(self, api_manager: ApiManager, token: str) -> None:
        with allure.step("Отправляем недействительный токен подтверждения"):
            response = api_manager.auth_api.confirm_email(token)

        with allure.step("Проверяем код и причину отказа"):
            assert response.status_code == HTTPStatus.BAD_REQUEST
            check.equal(ErrorResponse.model_validate_json(response.content).message, "Неверный токен")
