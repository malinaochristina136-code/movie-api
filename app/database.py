"""Database setup: SQLAlchemy engine, session factory and declarative base.

SQLite is used because it is file-based and needs no server. The URL can be
overridden with the DATABASE_URL environment variable (the tests do this so
they never touch the real database file).
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./movies.db")

# check_same_thread=False is required for SQLite when FastAPI serves requests
# from multiple threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Base class for all ORM models."""


def get_db():
    """FastAPI dependency: yield a DB session and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()