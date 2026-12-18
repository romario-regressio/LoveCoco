from typing import List, Optional, Union


def multiply(a: int, b: int) -> int:
    return a * b


def sum_numbers(numbers: List[int]) -> int:
    return sum(numbers)


def find_user(user_id: int) -> Optional[str]:
    if user_id == 1:
        return "Пользователь найден"
    return None


def process_input(value: Union[int, str]) -> str:
    return f"Ты передал: {value}"


class User:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    def greet(self) -> str:
        return f"Привет, меня зовут {self.name}!"


def get_even_numbers(numbers: List[int]) -> List[int]:
    return [num for num in numbers if num % 2 == 0]


if __name__ == "__main__":
    print(multiply(2, 3))
    print(sum_numbers([1, 2, 3]))
    print(find_user(1))
    print(find_user(2))
    print(process_input(42))
    print(process_input("Python"))
    print(User("Артем", 25).greet())
    print(get_even_numbers([1, 2, 3, 4]))

    # Для проверки предупреждений IDE раскомментируйте вызовы по одному.
    # multiply("two", "three")
    # sum_numbers(["one", "two", "three"])
    # get_even_numbers(["one", "two", "three"])
