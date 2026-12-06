from clients.api_manager import ApiManager
from data.api_types import NewUser, RegisteredUser, UserUpdate


def test_user_me(
    api_manager: ApiManager, authenticated_user: RegisteredUser
) -> None:
    response = api_manager.user_api.get_current_user()

    assert response.status_code == 200
    user = response.json()

    assert user["email"] == authenticated_user["email"]
    assert user["id"] == authenticated_user["id"]


def test_get_user_info(
    admin_api: ApiManager, registered_user: RegisteredUser
) -> None:
    response = admin_api.user_api.get_user_info(registered_user["id"])

    assert response.status_code == 200
    user = response.json()

    assert user["email"] == registered_user["email"]
    assert user["id"] == registered_user["id"]


def test_get_users(admin_api: ApiManager) -> None:
    response = admin_api.user_api.get_users(params={"page": 1, "pageSize": 2})

    assert response.status_code == 200
    page = response.json()

    assert page["page"] == 1
    assert page["pageSize"] == 2
    assert len(page["users"]) <= 2


def test_create_user(
    admin_api: ApiManager, fake_user: dict[str, str], user_ids: list[str]
) -> None:
    data: NewUser = {
        "email": fake_user["email"],
        "fullName": fake_user["fullName"],
        "password": fake_user["password"],
        "verified": True,
        "banned": False,
    }
    response = admin_api.user_api.create_user(data)

    assert response.status_code == 201
    user = response.json()
    user_ids.append(user["id"])

    assert user["email"] == data["email"]
    assert user["fullName"] == data["fullName"]
    assert user["verified"] is True
    assert user["banned"] is False


def test_update_user(
    admin_api: ApiManager, registered_user: RegisteredUser
) -> None:
    user_id = registered_user["id"]
    verified = not registered_user["verified"]
    data: UserUpdate = {
        "roles": ["USER"], "verified": verified, "banned": False
    }
    response = admin_api.user_api.update_user(user_id, data)

    assert response.status_code == 200
    user = response.json()

    assert user["email"] == registered_user["email"]
    assert user["verified"] is verified

    response = admin_api.user_api.get_user_info(user_id)

    assert response.status_code == 200
    assert response.json()["verified"] is verified


def test_delete_user(
    admin_api: ApiManager, registered_user: RegisteredUser, user_ids: list[str]
) -> None:
    user_id = registered_user["id"]
    deleted = admin_api.user_api.delete_user(user_id)
    assert deleted.status_code == 200
    user_ids.remove(user_id)
    missing = admin_api.user_api.get_user_info(user_id)

    assert deleted.json()["id"] == user_id
    assert missing.status_code == 200
    assert missing.json() == {}
