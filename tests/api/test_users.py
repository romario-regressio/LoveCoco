def test_user_me(user_api_manager, authenticated_user):
    response = user_api_manager.user_api.get_current_user()
    user_info = response.json()

    assert user_info["email"] == authenticated_user["email"]
    assert user_info["id"] == authenticated_user["id"]


def test_get_user_info(api_manager, registered_user):
    user = registered_user.json()
    response = api_manager.user_api.get_user_info(user["id"])
    user_info = response.json()

    assert user_info["email"] == user["email"]
    assert user_info["id"] == user["id"]
