# Movie Watchlist API: User Guide

## 1. Project Overview

**The problem.** People keep their "movies to watch" lists in scattered places: notes apps, screenshots, memory. It is hard to see what is queued, what was finished, and what was actually good. The Movie Watchlist API gives a single, programmable home for that list. Any client (a web app, a phone app, a script) can add movies, track progress, rate what has been watched, and search or filter the list.

**Primary resource:** `movie`

| Field          | Type              | Required | Notes                                            |
|----------------|-------------------|----------|--------------------------------------------------|
| `id`           | integer           | auto     | Assigned by the server                           |
| `title`        | string (1-200)    | yes      |                                                  |
| `director`     | string (max 120)  | no       |                                                  |
| `genre`        | string (max 60)   | no       |                                                  |
| `release_year` | integer           | no       | 1888-2100                                        |
| `status`       | enum              | no       | `want_to_watch` (default), `watching`, `watched` |
| `rating`       | number 0-10       | no       | Only allowed when `status` is `watched`          |
| `notes`        | string (max 1000) | no       |                                                  |
| `created_at`   | datetime          | auto     |                                                  |
| `updated_at`   | datetime          | auto     |                                                  |

**Endpoints**

| Action      | Method   | URL                   | Success |
|-------------|----------|-----------------------|---------|
| Create      | `POST`   | `/api/v1/movies`      | 201     |
| Read (list) | `GET`    | `/api/v1/movies`      | 200     |
| Read (one)  | `GET`    | `/api/v1/movies/{id}` | 200     |
| Update      | `PUT`    | `/api/v1/movies/{id}` | 200     |
| Delete      | `DELETE` | `/api/v1/movies/{id}` | 204     |

The full machine-readable contract is in `docs/openapi.json` and is served live at `/docs` (Swagger UI) and `/openapi.json`.

## 2. Architecture

```
┌──────────┐   HTTP + JSON    ┌─────────────────────────────┐    SQL     ┌──────────────┐
│  Client  │ ───────────────► │        API Server           │ ─────────► │   Database   │
│ (browser,│                  │  FastAPI (uvicorn)          │            │  SQLite file │
│  curl,   │ ◄─────────────── │  routers → crud → models    │ ◄───────── │  (movies.db) │
│  Postman)│   JSON response  │  pydantic validates I/O     │   rows     │              │
└──────────┘                  └─────────────────────────────┘            └──────────────┘
```

Inside the API server, a request flows through four layers:

| Layer   | File                    | Responsibility                                            |
|---------|-------------------------|-----------------------------------------------------------|
| Routes  | `app/routers/movies.py` | Map HTTP method + URL to an action; return status codes   |
| Schemas | `app/schemas.py`        | Validate request JSON, shape response JSON, feed the docs |
| CRUD    | `app/crud.py`           | All database reads and writes                             |
| Models  | `app/models.py`         | The `movies` table definition                             |

To add a new resource, add a model, schemas, CRUD functions and a router file, then include the router in `main.py`.

## 3. Setup Instructions

Requires Python 3.10 or newer.

```bash
git clone <your-repo-url> movie-api
cd movie-api
python -m venv .venv
.venv\Scripts\activate             # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload      # creates movies.db on first start
```

The API is now at `http://127.0.0.1:8000`. Open `/docs` for the interactive Swagger UI.

Run the tests with `pytest -v`. They use an in-memory database and never touch `movies.db`.

Set `DATABASE_URL` to use a different database (default `sqlite:///./movies.db`).

## 4. Error Handling

| Status | When                                                                        | Body                                                                                   |
|--------|-----------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| 404    | No movie with that id (GET, PUT, DELETE)                                    | `{"detail": "Movie with id 99 not found"}`                                             |
| 422    | Missing/invalid field, bad query parameter, or rating on an unwatched movie | `{"detail": [{"type": "missing", "loc": ["body", "title"], "msg": "Field required"}]}` |

The 422 `loc` array tells the client exactly which field failed.

## 5. API Design Choices

- **Plural nouns, no verbs in URLs** (`/movies`, never `/getMovie`). The HTTP method carries the action, so five endpoints cover all of CRUD and the pattern is predictable.
- **`/api/v1` prefix.** Versioning in the path lets a future breaking change ship as `/api/v2` while existing clients keep working.
- **Correct status codes.** `201 Created` for POST, `204 No Content` for DELETE, `404` for a missing resource, `422` for invalid input.
- **`PUT` means full replace.** It is idempotent: sending the same body twice leaves the same result. A `PATCH` for partial updates would be a natural addition later.
- **Filtering and pagination via query parameters** (`status`, `genre`, `search`, `limit`, `offset`). A filtered list is still the same collection, so it belongs on `GET /movies` instead of new URLs. `limit` is capped at 100.
- **Business rule in the schema.** A movie cannot have a `rating` unless it is `watched`. Putting this in the validator means the rule holds on every route.
- **Consistent error shape.** Every 404 is `{"detail": "..."}`, produced by one helper.
- **Layered code** (routes / schemas / CRUD / models) so each file has one job. Swapping SQLite for PostgreSQL only touches `database.py`.
- **SQLite** needs no database server. FastAPI generates the OpenAPI spec from the same schemas used for validation, so the docs cannot drift from the code.

## 6. Known Limitations

- No authentication; every client shares one list.
- No `PATCH` (partial update).
- Tables are created at startup with `create_all`; a production system would use migrations (for example Alembic).