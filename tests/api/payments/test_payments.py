from clients.api_manager import ApiManager
from data.api_types import Movie, PaymentData, RegisteredUser


def test_create_payment_without_card(
    api_manager: ApiManager,
    authenticated_user: RegisteredUser,
    created_movie: Movie,
) -> None:
    data: PaymentData = {"movieId": created_movie["id"], "amount": 1}

    response = api_manager.payment_api.create_payment(data)

    assert response.status_code == 400
    assert "Поле card должно быть объектом" in response.json()["message"]


def test_get_my_payments(
    api_manager: ApiManager, authenticated_user: RegisteredUser
) -> None:
    response = api_manager.payment_api.get_my_payments()

    assert response.status_code == 200
    payments = response.json()

    assert payments == []


def test_get_user_payments(
    admin_api: ApiManager, registered_user: RegisteredUser
) -> None:
    response = admin_api.payment_api.get_user_payments(registered_user["id"])

    assert response.status_code == 200
    payments = response.json()

    assert payments == []


def test_get_all_payments(admin_api: ApiManager) -> None:
    response = admin_api.payment_api.get_all_payments(
        params={"page": 1, "pageSize": 1}
    )

    assert response.status_code == 200
    page = response.json()

    assert page["page"] == 1
    assert page["pageSize"] == 1
    assert len(page["payments"]) <= 1
