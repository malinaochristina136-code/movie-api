"""Shared error helpers so every 404 has the same JSON shape: {"detail": "..."}."""
from fastapi import HTTPException, status


def movie_not_found(movie_id: int) -> HTTPException:
    """Build the 404 error for a missing movie."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Movie with id {movie_id} not found",
    )