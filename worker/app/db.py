import logging
from contextlib import contextmanager
logger = logging.getLogger(__name__)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import Config

engine = create_engine(
    f"mysql+mysqlconnector://{Config.MYSQL_USER}:{Config.MYSQL_PASSWORD}"
    f"@{Config.MYSQL_HOST}:{Config.MYSQL_PORT}/{Config.MYSQL_DATABASE}",
    pool_size=5,
    pool_recycle=3600,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, expire_on_commit=False, bind=engine)


@contextmanager
def get_db_connection():
    """
    DBAPI-level connection from the SQLAlchemy pool.
    """
    connection = engine.raw_connection()
    try:
        yield connection
    finally:
        connection.close()
