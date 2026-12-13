"""Application entry point: creates the FastAPI app and wires everything up.

Run locally with:  uvicorn app.main:app --reload
Interactive docs:  http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import models  # noqa: F401  (import registers the tables on Base)
from .database import Base, engine
from .routers import movies


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup if they do not exist yet."""
    Base.metadata.create_all(bind=engine)
    yield


DESCRIPTION = """
A RESTful API for managing a personal movie watchlist.

Add movies you want to see, track what you are watching, and rate what you
have watched. All endpoints live under **/api/v1** and exchange JSON.

### Errors
* **404** - `{"detail": "Movie with id 99 not found"}`
* **422** - validation failure; `detail` is a list of
  `{loc, msg, type}` objects pointing at each invalid field.
"""

app = FastAPI(
    title="Movie Watchlist API",
    version="1.0.0",
    description=DESCRIPTION,
    lifespan=lifespan,
)

app.include_router(movies.router)


@app.get("/", include_in_schema=False)
def root():
    """Tiny landing response pointing developers to the docs."""
        return {"name": "Movie Watchlist API", "docs": "/docs", "version": "1.0.1"}

@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}