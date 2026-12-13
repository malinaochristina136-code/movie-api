"""Shared pytest fixtures.

Every test gets a brand-new in-memory SQLite database, so tests are isolated
from each other and never touch the real movies.db file.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    # StaticPool keeps one shared connection so the in-memory DB survives
    # across the multiple sessions a single request/test may open.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # Not used as a context manager, so the startup hook (which would create
    # tables on the real database) is skipped.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_movie():
    """A valid POST body reused across tests."""
    return {
        "title": "Inception",
        "director": "Christopher Nolan",
        "genre": "Sci-Fi",
        "release_year": 2010,
        "status": "watched",
        "rating": 9.0,
        "notes": "Great soundtrack.",
    }