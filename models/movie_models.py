from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from models.common_models import PageResponse, PaginationQuery


Location = Literal["MSK", "SPB"]


class MovieWithoutName(BaseModel):
    """Поля фильма без name для негативного запроса."""

    imageUrl: str | None
    price: int = Field(ge=1)
    description: str
    location: Location
    published: bool
    genreId: int


class CreateMovieRequest(MovieWithoutName):
    name: str = Field(min_length=1)


class UpdateMovieRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    imageUrl: str | None = None
    price: int | None = Field(default=None, ge=1)
    description: str | None = None
    location: Location | None = None
    published: bool | None = None
    genreId: int | None = None


class MoviesQuery(PaginationQuery):
    minPrice: int | None = None
    maxPrice: int | None = None
    locations: list[Location] | None = None
    genreId: int | None = None
    createdAt: Literal["asc", "desc"] | None = None


class MovieGenre(BaseModel):
    name: str


class MovieReviewAuthor(BaseModel):
    fullName: str


class MovieReview(BaseModel):
    userId: str
    text: str
    rating: int = Field(ge=0, le=5)
    createdAt: datetime
    user: MovieReviewAuthor


class MovieResponse(CreateMovieRequest):
    id: int = Field(strict=True)
    rating: float = Field(ge=0, le=5)
    createdAt: datetime
    genre: MovieGenre


class MovieDetails(MovieResponse):
    reviews: list[MovieReview]


class MoviesPage(PageResponse):
    movies: list[MovieResponse]
