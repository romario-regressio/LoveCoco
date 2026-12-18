"""Песочница. Запуск: python -m sandbox.playground"""
import sys

from pydantic import ConfigDict, ValidationError

from sandbox import payloads
from sandbox.models import Movie, MovieDetails, MoviesPage

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def title(text):
    print(f"\n{'=' * 15} {text} {'=' * 15}")

title("1. Один вызов разбирает всё дерево")
page = MoviesPage(**payloads.MOVIES_PAGE)

print("тип page.movies         :", type(page.movies).__name__)
print("тип page.movies[0]      :", type(page.movies[0]).__name__)
print("тип page.movies[0].genre:", type(page.movies[0].genre).__name__)
print("доступ через точку      :", page.movies[0].genre.name)
print("жанр второго фильма    :", page.movies[1].genre.name)
print("id жанра               :", page.movies[1].genre.id)


title("2. Три уровня вложенности")
details = MovieDetails(**payloads.MOVIE_DETAILS)
print("фильм               :", details.name)
print("жанр (уровень 2)    :", details.genre.name)
print("автор отзыва (ур. 3):", details.reviews[0].user.fullName)
print("createdAt стал      :", type(details.createdAt).__name__)
print("location стал       :", repr(details.location))

title("3. Ошибка внутри вложенной модели")
try:
    MoviesPage(**payloads.BROKEN_TYPES)
except ValidationError as e:
    print(e)
    print("\nloc-кортежи:")
    for err in e.errors():
        print("   ", err["loc"], "->", err["type"])

title("4. Поломка на третьем уровне")
try:
    MovieDetails(**payloads.BROKEN_DEEP)
except ValidationError as e:
    for err in e.errors():
        print("   ", ".".join(str(p) for p in err["loc"]), "->", err["msg"])

title("5. Пропала вложенная модель")
try:
    MoviesPage(**payloads.MISSING_NESTED)
except ValidationError as e:
    for err in e.errors():
        print("   ", err["loc"], "->", err["msg"])


title("6. extra: что делать с лишними полями")

class MovieIgnore(Movie):
    model_config = ConfigDict(extra="ignore")

class MoviesPageIgnore(MoviesPage):
    model_config = ConfigDict(extra="ignore")
    movies: list[MovieIgnore]

print("-- ignore --")
p_ignore = MoviesPageIgnore(**payloads.WITH_EXTRA_FIELDS)
print("   объект создался, totalRevenue доступен?", hasattr(p_ignore, "totalRevenue"))

class MoviesPageAllow(MoviesPageIgnore):
    model_config = ConfigDict(extra="allow")

print("-- allow --")
p_allow = MoviesPageAllow(**payloads.WITH_EXTRA_FIELDS)
print("   model_extra          :", p_allow.model_extra)
print("   доступ .totalRevenue :", p_allow.totalRevenue)

print("-- forbid --")
try:
    MoviesPage(**payloads.WITH_EXTRA_FIELDS)
except ValidationError as e:
    for err in e.errors():
        print("   ", err["loc"], "->", err["msg"])

title("7. strict: запрещаем приведение типов")

class StrictMovie(Movie):
    model_config = ConfigDict(strict=True)

sample = dict(payloads.MOVIES_PAGE["movies"][0])
sample["price"] = "130"

print("-- lax --")
price = Movie(**sample).price
print("   price ->", price, type(price).__name__)

print("-- strict --")
try:
    StrictMovie(**sample)
except ValidationError as e:
    for err in e.errors():
        print("   ", err["loc"], "->", err["msg"])
