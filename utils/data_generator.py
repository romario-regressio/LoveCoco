import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

class DataGenerator:

    @staticmethod
    def generate_firstname() -> str:
        """Случайное имя (строка)"""
        return fake.first_name()

    @staticmethod
    def generate_lastname() -> str:
        """Случайная фамилия (строка)"""
        return fake.last_name()

    @staticmethod
    def generate_total_price() -> int:
        """Целое число от 100 до 5000"""
        return fake.random_int(min=100, max=5000)

    @staticmethod
    def generate_deposit_paid() -> bool:
        """Случайный bool"""
        return fake.boolean()

    @staticmethod
    def generate_checkin_date() -> str:
        """Дату в диапазоне today..+30 дней в формате YYYY-MM-DD."""
        checkin_date = fake.date_between(start_date="today", end_date="+30d")
        return checkin_date.strftime("%Y-%m-%d")

    @staticmethod
    def generate_checkout_date(checkin: str) -> str:
        """Дату через 1–14 дней после checkin в формате YYYY-MM-DD."""
        # Превращаем переданную строку "2026-11-15" в объект даты
        checkin_obj = datetime.strptime(checkin, "%Y-%m-%d")
        # Прибавляем от 1 до 14 дней
        checkout_obj = checkin_obj + timedelta(days=random.randint(1, 14))
        # Возвращаем обратно строкой
        return checkout_obj.strftime("%Y-%m-%d")

    @staticmethod
    def generate_additional_needs() -> str:
        """Случайный элемент из списка услуг."""
        services = ["Breakfast", "Late Checkout", "Extra Bed", "Dinner"]
        return random.choice(services)

    @staticmethod
    def generate_random_password() -> str:
        return fake.password(length=12)

    @staticmethod
    def generate_random_email() -> str:
        return fake.email()

    @staticmethod
    def generate_random_name() -> str:
        return fake.name()
