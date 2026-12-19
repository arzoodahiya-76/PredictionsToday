from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from backend.core.config import settings


database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.postgres_user,
    password=settings.postgres_password.get_secret_value(),
    host=settings.db_host,
    port=settings.db_port,
    database=settings.postgres_db
)


engine = create_engine(
    database_url,
    pool_pre_ping=True,
    connect_args={
        "connect_timeout": 5
    }
)