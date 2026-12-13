"""Database access functions (Create, Read, Update, Delete).

Keeping DB logic here, separate from the HTTP layer in routers/, makes each
piece easy to test and change on its own.
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import models, schemas


def create_movie(db: Session, data: schemas.MovieCreate) -> models.Movie:
    """Insert a new movie and return it."""
    movie = models.Movie(**data.model_dump())
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


def get_movie(db: Session, movie_id: int) -> models.Movie | None:
    """Return one movie, or None if it does not exist."""
    return db.get(models.Movie, movie_id)


def list_movies(
    db: Session,
    status: str | None = None,
    genre: str | None = None,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[models.Movie], int]:
    """Return a page of movies plus the total count, with optional filters."""
    query = select(models.Movie)
    if status:
        query = query.where(models.Movie.status == status)
    if genre:
        query = query.where(func.lower(models.Movie.genre) == genre.lower())
    if search:
        query = query.where(models.Movie.title.ilike(f"%{search}%"))

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(query.order_by(models.Movie.id).limit(limit).offset(offset)).all()
    return list(items), total or 0


def replace_movie(db: Session, movie: models.Movie, data: schemas.MovieCreate) -> models.Movie:
    """Overwrite every editable field of an existing movie (PUT semantics)."""
    for field, value in data.model_dump().items():
        setattr(movie, field, value)
    db.commit()
    db.refresh(movie)
    return movie


def delete_movie(db: Session, movie: models.Movie) -> None:
    """Remove a movie from the database."""
    db.delete(movie)
    db.commit()