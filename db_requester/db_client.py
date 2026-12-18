from sqlalchemy import URL, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from resources.db_creds import MoviesDbCreds


database_url = URL.create(
    "postgresql+psycopg2",
    username=MoviesDbCreds.USERNAME,
    password=MoviesDbCreds.PASSWORD,
    host=MoviesDbCreds.HOST,
    port=int(MoviesDbCreds.PORT) if MoviesDbCreds.PORT else None,
    database=MoviesDbCreds.DATABASE_NAME,
)
engine = create_engine(database_url, echo=False, connect_args={"connect_timeout": 5})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db_session() -> Session:
    """Создаёт новую сессию БД."""
    if not all((database_url.host, database_url.port, database_url.database,
                database_url.username, database_url.password)):
        raise RuntimeError("Заполни параметры DB_MOVIES_* в .env")
    return SessionLocal()


def connect_to_postgres() -> None:
    """Выводит версию сервера PostgreSQL."""
    with get_db_session() as session:
        version = session.execute(text("SELECT version()")).scalar_one()
        print(f"Версия PostgreSQL: {version}")


if __name__ == "__main__":
    connect_to_postgres()
