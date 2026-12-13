"""Routes for the /api/v1/movies resource.

Each route maps one HTTP method to one CRUD action. Actions are never put in
the URL (no /deleteMovie); the method says what to do, the URL says to what.
"""
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db
from ..errors import movie_not_found

router = APIRouter(prefix="/api/v1/movies", tags=["Movies"])

# Reused in every route that looks a movie up by id.
NOT_FOUND = {404: {"model": schemas.ErrorResponse, "description": "Movie not found"}}


@router.post(
    "",
    response_model=schemas.MovieRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a movie",
    responses={422: {"description": "Validation error (missing or invalid fields)"}},
)
def create_movie(payload: schemas.MovieCreate, db: Session = Depends(get_db)):
    """Add a movie to the watchlist. Only `title` is required."""
    return crud.create_movie(db, payload)


@router.get(
    "",
    response_model=schemas.MovieList,
    summary="List movies",
    responses={422: {"description": "Invalid query parameter"}},
)
def list_movies(
    status: schemas.WatchStatus | None = Query(None, description="Filter by watch status"),
    genre: str | None = Query(None, description="Filter by genre (case-insensitive)"),
    search: str | None = Query(None, description="Substring match on title"),
    limit: int = Query(20, ge=1, le=100, description="Page size"),
    offset: int = Query(0, ge=0, description="Items to skip"),
    db: Session = Depends(get_db),
):
    """Return movies, optionally filtered and paginated."""
    items, total = crud.list_movies(
        db,
        status=status.value if status else None,
        genre=genre,
        search=search,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get(
    "/{movie_id}",
    response_model=schemas.MovieRead,
    summary="Get one movie",
    responses=NOT_FOUND,
)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    """Return a single movie by its id."""
    movie = crud.get_movie(db, movie_id)
    if movie is None:
        raise movie_not_found(movie_id)
    return movie


@router.put(
    "/{movie_id}",
    response_model=schemas.MovieRead,
    summary="Update a movie",
    responses={**NOT_FOUND, 422: {"description": "Validation error"}},
)
def update_movie(movie_id: int, payload: schemas.MovieCreate, db: Session = Depends(get_db)):
    """Replace a movie's fields. Send the full object, as with any PUT."""
    movie = crud.get_movie(db, movie_id)
    if movie is None:
        raise movie_not_found(movie_id)
    return crud.replace_movie(db, movie, payload)


@router.delete(
    "/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a movie",
    responses=NOT_FOUND,
)
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    """Delete a movie. Returns an empty 204 response on success."""
    movie = crud.get_movie(db, movie_id)
    if movie is None:
        raise movie_not_found(movie_id)
    crud.delete_movie(db, movie)
    return Response(status_code=status.HTTP_204_NO_CONTENT)