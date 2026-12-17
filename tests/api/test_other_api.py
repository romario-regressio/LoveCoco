from datetime import datetime, timezone
from http import HTTPStatus
from uuid import uuid4

import allure
import pytest
from pytest_check import check
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from db_models.accounts import AccountTransactionTemplate
from db_models.genres import GenreDBModel
from db_models.movies import MovieDBModel
from db_models.user import UserDBModel
from db_requester.db_helpers import DBHelper
from entities.user import User
from models.common_models import ErrorResponse
from models.movie_models import CreateMovieRequest, MovieDetails, MovieResponse


pytestmark = pytest.mark.regression


@pytest.mark.db
@allure.epic("Cinescope API")
@allure.feature("Пользователи")
@allure.title("Чтение тестового пользователя из БД")
def test_db_requests(db_helper: DBHelper, created_test_user: UserDBModel) -> None:
    with allure.step("Читаем пользователя заново из БД и сверяем данные"):
        user_id = created_test_user.id
        email = created_test_user.email
        db_helper.db_session.expunge(created_test_user)

        user = db_helper.get_user_by_id(user_id)
        assert user is not None
        check.equal(user.email, email)
        check.is_true(db_helper.user_exists_by_email(email))


@pytest.mark.db
@pytest.mark.api
@allure.epic("Cinescope API")
@allure.feature("Фильмы")
@allure.title("Жизненный цикл фильма в PostgreSQL")
def test_create_and_delete_movie_db(
    super_admin: User, db_helper: DBHelper, fake_movie: CreateMovieRequest, movie_ids: list[int]
) -> None:
    with allure.step("Проверяем, что фильма с таким названием ещё нет"):
        assert db_helper.get_movie_by_name(fake_movie.name) is None

    with allure.step("Создаём фильм через API и сохраняем ID для очистки"):
        response = super_admin.api.movies_api.create_movie(fake_movie, expected_status=HTTPStatus.CREATED)
        movie_id = MovieResponse.model_validate_json(response.content).id
        movie_ids.append(movie_id)

    with allure.step("Сверяем запись фильма с данными запроса"):
        movie = db_helper.get_movie_by_id(movie_id)
        assert movie is not None
        check.equal(movie.name, fake_movie.name)

    with allure.step("Удаляем фильм через API и проверяем исчезновение записи из БД"):
        deleted = super_admin.api.movies_api.delete_movie(movie_id, expected_status=HTTPStatus.OK)
        movie_ids.remove(movie_id)
        check.equal(MovieDetails.model_validate_json(deleted.content).id, movie_id)

        check.is_none(db_helper.get_movie_by_id(movie_id))


@pytest.mark.db
@pytest.mark.api
@allure.epic("Cinescope API")
@allure.feature("Фильмы")
@allure.title("Удаление через API фильма, созданного напрямую в БД")
def test_delete_movie(
    super_admin: User, db_session: Session, db_helper: DBHelper, fake_movie: CreateMovieRequest
) -> None:
    with allure.step("Добавляем фильм напрямую в БД для проверки удаления через API"):
        genre_id = db_session.execute(
            select(GenreDBModel.id).order_by(GenreDBModel.id).limit(1)
        ).scalar_one()
        movie = MovieDBModel(
            name=fake_movie.name,
            price=fake_movie.price,
            description=fake_movie.description,
            image_url=fake_movie.imageUrl,
            location=fake_movie.location,
            published=True,
            rating=0.0,
            genre_id=genre_id,
            created_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        db_session.add(movie)
        db_session.flush()
        movie_id = movie.id
        db_session.commit()

    try:
        with allure.step("Подтверждаем наличие фильма и удаляем его через API"):
            assert db_helper.get_movie_by_id(movie_id) is not None
            deleted = super_admin.api.movies_api.delete_movie(movie_id, expected_status=HTTPStatus.OK)
            check.equal(MovieDetails.model_validate_json(deleted.content).id, movie_id)

        with allure.step("Проверяем отсутствие фильма в API и БД"):
            missing = super_admin.api.movies_api.get_movie(movie_id)
            assert missing.status_code == HTTPStatus.NOT_FOUND
            check.equal(ErrorResponse.model_validate_json(missing.content).message, "Фильм не найден")
            check.is_none(db_helper.get_movie_by_id(movie_id))
    finally:
        with allure.step("Удаляем тестовую запись, если она осталась после проверки"):
            db_session.rollback()
            db_session.execute(delete(MovieDBModel).where(MovieDBModel.id == movie_id))
            db_session.commit()


@pytest.mark.db
@pytest.mark.parametrize("amount", [101, 200])
@allure.epic("Тестирование транзакций")
@allure.feature("Переводы между счетами")
@allure.story("Недостаточно средств на счёте отправителя")
@allure.title("Отклонение перевода {amount} при недостатке средств")
@allure.description(
    "Стэн пытается перевести Бобу сумму, превышающую баланс 100. "
    "После отказа оба баланса проверяются повторным чтением из БД."
)
@allure.severity(allure.severity_level.CRITICAL)
def test_accounts_transaction_template(db_session: Session, amount: int) -> None:
    stan_id = f"Stan_{uuid4().hex}"
    bob_id = f"Bob_{uuid4().hex}"
    stan = AccountTransactionTemplate(user=stan_id, balance=100)
    bob = AccountTransactionTemplate(user=bob_id, balance=500)
    try:
        with allure.step("Создаём счета Стэна и Боба"):
            db_session.add_all([stan, bob])
            db_session.commit()

        with allure.step(f"Проверяем отказ в переводе {amount} при балансе 100"):
            with pytest.raises(ValueError, match="Недостаточно средств на счёте"):
                with db_session.begin():
                    assert (stan.balance, bob.balance) == (100, 500)
                    if stan.balance < amount:
                        raise ValueError("Недостаточно средств на счёте")
                    stan.balance -= amount
                    bob.balance += amount

        with allure.step("Повторно читаем балансы из БД и сравниваем с исходными"):
            db_session.refresh(stan, attribute_names=["balance"])
            db_session.refresh(bob, attribute_names=["balance"])
            check.equal(stan.balance, 100, "Баланс Стэна изменился")
            check.equal(bob.balance, 500, "Баланс Боба изменился")
    finally:
        with allure.step("Удаляем тестовые счета из БД"):
            db_session.rollback()
            db_session.execute(
                delete(AccountTransactionTemplate).where(
                    AccountTransactionTemplate.user.in_((stan_id, bob_id))
                )
            )
            db_session.commit()


@allure.epic("Учебные примеры")
@allure.feature("Повторные запуски")
@allure.title("Повторный запуск теста после первого падения")
@pytest.mark.flaky(reruns=3)
def test_with_retries(request: pytest.FixtureRequest) -> None:
    attempt = request.node.execution_count
    with allure.step(f"Проверяем результат попытки {attempt}"):
        assert attempt > 1, "Демонстрационное падение на первой попытке"
