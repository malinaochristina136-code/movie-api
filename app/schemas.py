"""Pydantic schemas: define and validate request/response JSON shapes.

These also drive the generated OpenAPI documentation, so the examples and
descriptions here show up in Swagger UI.
"""
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class WatchStatus(str, Enum):
    """Allowed values for a movie's watch status."""

    want_to_watch = "want_to_watch"
    watching = "watching"
    watched = "watched"


class MovieBase(BaseModel):
    """Fields shared by create and update payloads."""

    title: str = Field(..., min_length=1, max_length=200, examples=["Inception"])
    director: str | None = Field(None, max_length=120, examples=["Christopher Nolan"])
    genre: str | None = Field(None, max_length=60, examples=["Sci-Fi"])
    release_year: int | None = Field(None, ge=1888, le=2100, examples=[2010])
    status: WatchStatus = Field(WatchStatus.want_to_watch, examples=["watched"])
    rating: float | None = Field(
        None, ge=0, le=10, description="Personal rating from 0 to 10.", examples=[9.0]
    )
    notes: str | None = Field(None, max_length=1000, examples=["Rewatch with subtitles."])

    @model_validator(mode="after")
    def rating_requires_watched(self):
        """A movie can only be rated once it has been watched."""
        if self.rating is not None and self.status != WatchStatus.watched:
            raise ValueError("rating can only be set when status is 'watched'")
        return self


class MovieCreate(MovieBase):
    """Body for POST /api/v1/movies and PUT /api/v1/movies/{id} (full replace)."""


class MovieRead(MovieBase):
    """Movie as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    created_at: datetime
    updated_at: datetime


class MovieList(BaseModel):
    """Paginated list response."""

    items: list[MovieRead]
    total: int = Field(..., description="Total movies matching the filters.", examples=[42])
    limit: int = Field(..., examples=[20])
    offset: int = Field(..., examples=[0])


class ErrorResponse(BaseModel):
    """Standard error body used by 404 responses."""

    detail: str = Field(..., examples=["Movie with id 99 not found"])