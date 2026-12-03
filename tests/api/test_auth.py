class TestAuth:
    def test_register_user(self, registered_user, test_user):
        response_data = registered_user.json()

        assert response_data["email"] == test_user["email"]
        assert response_data["fullName"] == test_user["fullName"]
        assert "id" in response_data
        assert "USER" in response_data["roles"]

    def test_register_and_login_user(self, user_api_manager, registered_user, test_user):
        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]
        }
        response = user_api_manager.auth_api.login_user(login_data)
        response_data = response.json()

        assert response_data["accessToken"]
        assert response_data["user"]["email"] == test_user["email"]
        assert response_data["user"]["id"] == registered_user.json()["id"]
