from typing import NotRequired, TypedDict


class RegisteredUser(TypedDict):
    id: str
    email: str
    fullName: str
    roles: list[str]
    verified: bool
    banned: bool


class NewUser(TypedDict):
    email: str
    fullName: str
    password: str
    verified: bool
    banned: bool


class UserUpdate(TypedDict):
    roles: list[str]
    verified: bool
    banned: bool


class MovieData(TypedDict, total=False):
    name: str
    imageUrl: str
    price: int | float
    description: str
    location: str
    published: bool
    genreId: int


class Movie(TypedDict):
    id: int
    name: str


class Genre(TypedDict):
    id: int
    name: str


class PaymentCard(TypedDict):
    cardNumber: str
    cardHolder: str
    expirationDate: str
    securityCode: int


class PaymentData(TypedDict):
    movieId: int
    amount: int
    card: NotRequired[PaymentCard]
