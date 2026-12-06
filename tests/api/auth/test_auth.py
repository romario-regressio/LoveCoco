from clients.api_manager import ApiManager
from data.api_types import RegisteredUser


class TestAuth:
    def test_register_user(
        self,
        api_manager: ApiManager,
        fake_user: dict[str, str],
        user_ids: list[str],
    ) -> None:
        response = api_manager.auth_api.register_user(fake_user)

        assert response.status_code == 201
        user = response.json()
        user_ids.append(user["id"])

        assert user["email"] == fake_user["email"]
        assert user["fullName"] == fake_user["fullName"]
        assert user["id"]
        assert "USER" in user["roles"]

    def test_register_and_login_user(
        self,
        api_manager: ApiManager,
        registered_user: RegisteredUser,
        fake_user: dict[str, str],
    ) -> None:
        login_data = {
            "email": fake_user["email"],
            "password": fake_user["password"],
        }
        response = api_manager.auth_api.login_user(login_data)

        assert response.status_code == 200
        result = response.json()

        assert result["accessToken"]
        assert result["user"]["email"] == registered_user["email"]
        assert result["user"]["id"] == registered_user["id"]

    def test_logout(
        self, api_manager: ApiManager, authenticated_user: RegisteredUser
    ) -> None:
        response = api_manager.auth_api.logout()

        assert response.status_code == 200

        assert "refresh_token" not in api_manager.auth_api.session.cookies
        response = api_manager.auth_api.refresh_tokens()
        assert response.status_code == 401

    def test_refresh_tokens(
        self, api_manager: ApiManager, authenticated_user: RegisteredUser
    ) -> None:
        response = api_manager.auth_api.refresh_tokens()

        assert response.status_code == 200
        token = response.json()["accessToken"]
        assert token

        response = api_manager.user_api.get_current_user(
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        assert response.json()["id"] == authenticated_user["id"]

    def test_confirm_email_with_invalid_token(
        self, api_manager: ApiManager
    ) -> None:
        response = api_manager.auth_api.confirm_email("invalid-test-token")

        assert response.status_code == 400
        assert response.json()["message"] == "Неверный токен"
