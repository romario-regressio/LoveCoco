from collections.abc import Iterator
from http import HTTPStatus
from uuid import uuid4

import pytest
import requests
from requests import Session
from sqlalchemy.orm import Session as DBSession

from clients.api_manager import ApiManager
from constants.roles import Roles
from data.auth.register_data import get_register_payload
from models.base_models import CreatedUserId, LoginRequest, RegisterUserResponse, TestUser, UserUpdate
from models.genre_models import GenreRequest, GenreResponse
from models.movie_models import CreateMovieRequest, MovieResponse
from utils.data_generator import DataGenerator
from resources.user_creds import SuperAdminCreds
from entities.user import User
from db_models.user import UserDBModel
from db_requester.db_client import get_db_session
from db_requester.db_helpers import DBHelper


@pytest.fixture(scope="module")
def db_session() -> Iterator[DBSession]:
    with get_db_session() as session:
        yield session


@pytest.fixture(scope="function")
def db_helper(db_session: DBSession) -> DBHelper:
    return DBHelper(db_session)


@pytest.fixture(scope="function")
def created_test_user(db_helper: DBHelper) -> Iterator[UserDBModel]:
    user = db_helper.create_test_user(DataGenerator.generate_user_data())
    user_id = user.id
    try:
        yield user
    finally:
        db_helper.db_session.rollback()
        stored_user = db_helper.get_user_by_id(user_id)
        if stored_user is not None:
            db_helper.delete_user(stored_user)


@pytest.fixture
def api_manager() -> Iterator[ApiManager]:
    with Session() as session:
        yield ApiManager(session)


@pytest.fixture(scope="session")
def admin_api() -> Iterator[ApiManager]:
    with Session() as session:
        api = ApiManager(session)
        api.auth_api.authenticate(
            LoginRequest(email=SuperAdminCreds.USERNAME, password=SuperAdminCreds.PASSWORD)
        )
        yield api


@pytest.fixture
def user_ids(admin_api: ApiManager) -> Iterator[list[str]]:
    ids: list[str] = []
    try:
        yield ids
    finally:
        for user_id in ids:
            admin_api.user_api.delete_user(user_id, expected_status=HTTPStatus.OK)


@pytest.fixture
def registered_user(
    api_manager: ApiManager, test_user: TestUser, admin_api: ApiManager
) -> Iterator[RegisterUserResponse]:
    response = api_manager.auth_api.register_user(test_user, expected_status=HTTPStatus.CREATED)
    user_id = CreatedUserId.model_validate_json(response.content).id
    try:
        yield RegisterUserResponse.model_validate_json(response.content)
    finally:
        admin_api.user_api.delete_user(user_id, expected_status=HTTPStatus.OK)


@pytest.fixture
def authenticated_user(
    api_manager: ApiManager,
    registered_user: RegisterUserResponse,
    test_user: TestUser,
) -> RegisterUserResponse:
    api_manager.auth_api.authenticate(
        LoginRequest(email=test_user.email, password=test_user.password)
    )
    return registered_user


@pytest.fixture
def fake_movie() -> CreateMovieRequest:
    return CreateMovieRequest(
        name=DataGenerator.generate_random_movie_name(),
        imageUrl="https://example.com/image.png",
        price=DataGenerator.generate_random_price(),
        description=DataGenerator.generate_random_description(),
        location=DataGenerator.generate_random_location(),
        published=DataGenerator.generate_random_published(),
        genreId=DataGenerator.generate_random_genre_id(),
    )


@pytest.fixture
def movie_ids(super_admin: User) -> Iterator[list[int]]:
    ids: list[int] = []
    yield ids
    for movie_id in ids:
        super_admin.api.movies_api.delete_movie(movie_id, expected_status=HTTPStatus.OK)


@pytest.fixture
def created_movie(
    super_admin: User, fake_movie: CreateMovieRequest, movie_ids: list[int]
) -> MovieResponse:
    response = super_admin.api.movies_api.create_movie(
        fake_movie, expected_status=HTTPStatus.CREATED
    )
    movie = MovieResponse.model_validate_json(response.content)
    movie_ids.append(movie.id)
    return movie


@pytest.fixture
def genre_ids(admin_api: ApiManager) -> Iterator[list[int]]:
    ids: list[int] = []
    yield ids
    for genre_id in ids:
        admin_api.genres_api.delete_genre(genre_id, expected_status=HTTPStatus.OK)


@pytest.fixture
def fake_genre() -> GenreRequest:
    return GenreRequest(name=f"Test genre {uuid4().hex[:12]}")


@pytest.fixture
def created_genre(
    admin_api: ApiManager, fake_genre: GenreRequest, genre_ids: list[int]
) -> GenreResponse:
    response = admin_api.genres_api.create_genre(fake_genre, expected_status=HTTPStatus.CREATED)
    genre = GenreResponse.model_validate_json(response.content)
    genre_ids.append(genre.id)
    return genre


@pytest.fixture
def user_session():
    user_pool = []

    def _create_user_session():
        session = requests.Session()
        user_session = ApiManager(session)
        user_pool.append(user_session)
        return user_session

    yield _create_user_session

    for user in user_pool:
        user.close_session()


@pytest.fixture
def super_admin(user_session):
    new_session = user_session()

    super_admin = User(
        SuperAdminCreds.USERNAME,
        SuperAdminCreds.PASSWORD,
        [Roles.SUPER_ADMIN.value],
        new_session)

    super_admin.api.auth_api.authenticate(super_admin.creds)
    return super_admin


@pytest.fixture
def test_user() -> TestUser:
    random_password = DataGenerator.generate_random_password()

    return TestUser(
        email=DataGenerator.generate_random_email(),
        fullName=DataGenerator.generate_random_name(),
        password=random_password,
        passwordRepeat=random_password,
        roles=[Roles.USER]
    )


@pytest.fixture(scope="function")
def creation_user_data(test_user: TestUser) -> TestUser:
    return TestUser(**test_user.model_dump(exclude_unset=True), verified=True, banned=False)


@pytest.fixture
def common_user(user_session, super_admin, creation_user_data) -> Iterator[User]:
    new_session = user_session()

    common_user = User(
        creation_user_data.email,
        creation_user_data.password,
        [Roles.USER.value],
        new_session)

    response = super_admin.api.user_api.create_user(creation_user_data)
    user_id = CreatedUserId.model_validate_json(response.content).id
    try:
        RegisterUserResponse.model_validate_json(response.content)
        common_user.api.auth_api.authenticate(common_user.creds)
        yield common_user
    finally:
        super_admin.api.user_api.delete_user(user_id, expected_status=HTTPStatus.OK)


@pytest.fixture
def admin(user_session, super_admin) -> Iterator[User]:
    new_session = user_session()
    update = UserUpdate(roles=[Roles.ADMIN], verified=True, banned=False)
    user_data = TestUser(
        **get_register_payload().model_dump(exclude_unset=True),
        verified=update.verified,
        banned=update.banned,
    )
    admin = User(
        user_data.email,
        user_data.password,
        [role.value for role in update.roles],
        new_session)

    response = super_admin.api.user_api.create_user(user_data)
    user_id = CreatedUserId.model_validate_json(response.content).id
    try:
        RegisterUserResponse.model_validate_json(response.content)
        super_admin.api.user_api.update_user(user_id, update, expected_status=HTTPStatus.OK)
        admin.api.auth_api.authenticate(admin.creds)
        yield admin
    finally:
        super_admin.api.user_api.delete_user(user_id, expected_status=HTTPStatus.OK)
