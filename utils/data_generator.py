import random
import uuid
from datetime import datetime, timezone

from faker import Faker

from constants.roles import Roles
from db_models.user import UserDBModel
from models.movie_models import Location

fake = Faker()


class DataGenerator:
    @staticmethod
    def generate_random_email() -> str:
        return f"cinescope-test-{uuid.uuid4().hex}@example.com"

    @staticmethod
    def generate_random_name() -> str:
        return f"{fake.first_name()} {fake.last_name()}"

    @staticmethod
    def generate_random_password() -> str:
        return f"Aa1!{uuid.uuid4().hex[:8]}"

    @staticmethod
    def generate_user_data() -> UserDBModel:
        """Генерирует данные для создания пользователя через БД."""
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        return UserDBModel(
            id=str(uuid.uuid4()),
            email=DataGenerator.generate_random_email(),
            full_name=DataGenerator.generate_random_name(),
            password=DataGenerator.generate_random_password(),
            created_at=now,
            updated_at=now,
            verified=False,
            banned=False,
            roles=[Roles.USER],
        )

    @staticmethod
    def generate_random_movie_name() -> str:
        return "Test Movie " + str(uuid.uuid4())

    @staticmethod
    def generate_random_price() -> int:
        return random.randint(100, 1000)

    @staticmethod
    def generate_random_description() -> str:
        descriptions = [
            "An exciting adventure",
            "A story about friendship",
            "A mysterious journey",
        ]
        return random.choice(descriptions)

    @staticmethod
    def generate_random_location() -> Location:
        return random.choice(["MSK", "SPB"])

    @staticmethod
    def generate_random_published() -> bool:
        return random.choice([True, False])

    @staticmethod
    def generate_random_genre_id() -> int:
        return random.choice([7, 8, 9, 10])
