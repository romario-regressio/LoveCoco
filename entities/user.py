from clients.api_manager import ApiManager
from models.base_models import LoginRequest


class User:
    def __init__(self, email: str, password: str, roles: list, api: ApiManager):
        self.email = email
        self.password = password
        self.roles = roles
        self.api = api

    @property
    def creds(self) -> LoginRequest:
        return LoginRequest(email=self.email, password=self.password)