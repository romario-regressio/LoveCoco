import allure
import pytest
from pytest_check import check

from clients.api_manager import ApiManager
from db_requester.db_helpers import DBHelper
from models.base_models import RegisterUserResponse
from models.common_models import ErrorResponse, PaginationQuery
from models.movie_models import MovieResponse
from models.payment_models import PaymentsPage, PaymentsResponse, PaymentWithoutCard


pytestmark = [
    pytest.mark.api,
    allure.epic("Cinescope API"),
    allure.feature("Платежи"),
]


@pytest.mark.regression
@pytest.mark.slow
@pytest.mark.db
@pytest.mark.parametrize("send_null", [False, True], ids=["missing-card", "null-card"])
@allure.title("Запрос без карты отклоняется без записи платежа ({param_id})")
def test_create_payment_without_card(
    api_manager: ApiManager,
    authenticated_user: RegisterUserResponse,
    created_movie: MovieResponse,
    db_helper: DBHelper,
    send_null: bool,
) -> None:
    data = (
        PaymentWithoutCard(movieId=created_movie.id, amount=1, card=None)
        if send_null
        else PaymentWithoutCard(movieId=created_movie.id, amount=1)
    )
    with allure.step("Проверяем, что платежа за тестовый фильм ещё нет"):
        assert db_helper.count_payments(authenticated_user.id, created_movie.id) == 0

    with allure.step("Проверяем отказ API и отсутствие платежа в БД"):
        response = api_manager.payment_api.create_payment(data)
        assert response.status_code == 400
        error = ErrorResponse.model_validate_json(response.content)
        check.is_in("Поле card должно быть объектом", error.message)
        check.equal(db_helper.count_payments(authenticated_user.id, created_movie.id), 0)


@pytest.mark.smoke
@allure.title("Список платежей нового пользователя")
def test_get_my_payments(
    api_manager: ApiManager, authenticated_user: RegisterUserResponse
) -> None:
    response = api_manager.payment_api.get_my_payments()

    assert response.status_code == 200
    check.equal(PaymentsResponse.model_validate_json(response.content).root, [])


@pytest.mark.regression
@allure.title("Получение платежей по ID пользователя")
def test_get_user_payments(
    admin_api: ApiManager, registered_user: RegisterUserResponse
) -> None:
    response = admin_api.payment_api.get_user_payments(registered_user.id)

    assert response.status_code == 200
    check.equal(PaymentsResponse.model_validate_json(response.content).root, [])


@pytest.mark.smoke
@allure.title("Получение страницы платежей")
def test_get_all_payments(admin_api: ApiManager) -> None:
    response = admin_api.payment_api.get_all_payments(PaginationQuery(page=1, pageSize=1))

    assert response.status_code == 200
    page = PaymentsPage.model_validate_json(response.content)
    check.equal(page.page, 1)
    check.equal(page.pageSize, 1)
    check.less_equal(len(page.payments), 1)
