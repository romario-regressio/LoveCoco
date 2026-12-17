import allure
from requests import Session

from clients.auth_api import AuthApi
from clients.genres_api import GenresApi
from clients.movies_api import MoviesApi
from clients.payment_api import PaymentApi
from clients.user_api import UserApi
from config.base_urls import API_BASE_URL


class ApiManager:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.auth_api = AuthApi(session)
        self.user_api = UserApi(session)
        self.movies_api = MoviesApi(session, API_BASE_URL)
        self.genres_api = GenresApi(session, API_BASE_URL)
        self.payment_api = PaymentApi(session)

    @allure.step("Закрыть HTTP-сессию")
    def close_session(self) -> None:
        self.session.close()