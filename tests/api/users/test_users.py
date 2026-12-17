import allure
import pytest
from pydantic import ValidationError
from pytest_check import check

from clients.api_manager import ApiManager
from constants.roles import Roles
from db_requester.db_helpers import DBHelper
from entities.user import User
from models.base_models import RegisterUserResponse, TestUser as UserData, UserResponse, UsersPage, UserUpdate
from models.common_models import EmptyResponse, ErrorResponse, PaginationQuery


pytestmark = [
    pytest.mark.api,
    allure.epic("Cinescope API"),
    allure.feature("Пользователи"),
]


@pytest.mark.smoke
@allure.title("Получение текущего пользователя")
def test_user_me(api_manager: ApiManager, authenticated_user: RegisterUserResponse) -> None:
    response = api_manager.user_api.get_current_user()

    assert response.status_code == 200
    user = RegisterUserResponse.model_validate_json(response.content)
    check.equal(user.email, authenticated_user.email)
    check.equal(user.id, authenticated_user.id)


@pytest.mark.regression
@pytest.mark.slow
@allure.title("Администратор получает одного и того же пользователя по ID и email")
def test_get_user_info(admin: User, super_admin: User, registered_user: RegisterUserResponse) -> None:
    admin_record = super_admin.api.user_api.get_user(admin.email, expected_status=200)
    admin_user = RegisterUserResponse.model_validate_json(admin_record.content)
    check.equal(admin_user.roles, [Roles.ADMIN])

    response_by_id = admin.api.user_api.get_user(registered_user.id, expected_status=200)
    response_by_email = admin.api.user_api.get_user(registered_user.email, expected_status=200)
    user_by_id = RegisterUserResponse.model_validate_json(response_by_id.content)
    user_by_email = RegisterUserResponse.model_validate_json(response_by_email.content)
    check.equal(user_by_id, user_by_email)
    check.equal(user_by_id.id, registered_user.id)
    check.equal(user_by_id.email, registered_user.email)


@pytest.mark.regression
@allure.title("Обычный пользователь получает 403 при запросе пользователя по email")
def test_get_user_by_id_common_user(common_user: User) -> None:
    response = common_user.api.user_api.get_user(common_user.email, expected_status=403)

    check.equal(ErrorResponse.model_validate_json(response.content).statusCode, 403)


@pytest.mark.smoke
@pytest.mark.parametrize("page_size", [1, 2])
@allure.title("Пагинация пользователей с размером страницы {page_size}")
def test_get_users(admin_api: ApiManager, page_size: int) -> None:
    response = admin_api.user_api.get_users(PaginationQuery(page=1, pageSize=page_size))

    assert response.status_code == 200
    page = UsersPage.model_validate_json(response.content)
    check.equal(page.page, 1)
    check.equal(page.pageSize, page_size)
    check.less_equal(len(page.users), page_size)


@pytest.mark.regression
@allure.title("Создание пользователя супер-администратором")
def test_create_user(super_admin: User, creation_user_data: UserData, user_ids: list[str]) -> None:
    response = super_admin.api.user_api.create_user(creation_user_data)
    created = RegisterUserResponse.model_validate_json(response.content)
    user_ids.append(created.id)

    check.equal(created.email, creation_user_data.email)
    check.equal(created.fullName, creation_user_data.fullName)
    check.equal(created.roles, creation_user_data.roles)
    check.is_(created.verified, True)
    check.is_(created.banned, False)


@pytest.mark.regression
@allure.title("Модель регистрации отклоняет email неверного формата")
def test_user_model_rejects_invalid_email() -> None:
    with pytest.raises(ValidationError, match="email"):
        UserData(email="не-почта", fullName="Иван", password="12345678", passwordRepeat="12345678")


@pytest.mark.regression
@pytest.mark.db
@allure.title("Обновление пользователя и проверка статуса в БД")
def test_update_user(
    admin_api: ApiManager, registered_user: RegisterUserResponse, db_helper: DBHelper
) -> None:
    user_id = registered_user.id
    verified = not registered_user.verified
    data = UserUpdate(roles=[Roles.USER], verified=verified, banned=False)

    with allure.step("Обновляем статус подтверждения через API"):
        response = admin_api.user_api.update_user(user_id, data, expected_status=200)
        user = UserResponse.model_validate_json(response.content)
        check.equal(user.email, registered_user.email)
        check.is_(user.verified, verified)

    with allure.step("Сверяем новый статус в API и PostgreSQL"):
        response = admin_api.user_api.get_user(user_id, expected_status=200)
        check.is_(RegisterUserResponse.model_validate_json(response.content).verified, verified)
        stored = db_helper.get_user_by_email(registered_user.email)
        assert stored is not None
        check.is_(stored.verified, verified)


@pytest.mark.regression
@allure.title("Удаление пользователя")
def test_delete_user(
    admin_api: ApiManager, registered_user: RegisterUserResponse, user_ids: list[str]
) -> None:
    user_id = registered_user.id
    deleted = admin_api.user_api.delete_user(user_id, expected_status=200)
    user_ids.remove(user_id)
    missing = admin_api.user_api.get_user(user_id, expected_status=200)

    check.equal(RegisterUserResponse.model_validate_json(deleted.content).id, user_id)
    check.equal(EmptyResponse.model_validate_json(missing.content), EmptyResponse())
