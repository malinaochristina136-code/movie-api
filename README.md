# Movie Watchlist API

A RESTful API (FastAPI + SQLite) for managing a personal movie watchlist, with full CRUD, filtering, pagination, tests and OpenAPI documentation.

```bash
python -m venv .venv
.venv\Scripts\activate             # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload      # then open http://127.0.0.1:8000/docs
pytest -v                          # run the unit tests
```

| Method | URL | Purpose |
|--------|-----|---------|
| POST | `/api/v1/movies` | Create a movie |
| GET | `/api/v1/movies` | List movies (filter: `status`, `genre`, `search`; page: `limit`, `offset`) |
| GET | `/api/v1/movies/{id}` | Get one movie |
| PUT | `/api/v1/movies/{id}` | Replace a movie |
| DELETE | `/api/v1/movies/{id}` | Delete a movie |

Documentation
- [User Guide](USER_GUIDE.md): overview, architecture diagram, setup, design choices
- [OpenAPI spec](docs/openapi.json): the API contract (also live at `/docs` and `/openapi.json`)


## CI/CD Pipeline

**Tools:** GitHub Actions (CI/CD) + Render (deployment target, Docker).

**Live URL:** https://movie-api-wetf.onrender.com

**Manual trigger:** GitHub repo → Actions → CI/CD → Run workflow.

**What the pipeline does:**
Push to main → Install dependencies → Run tests (pytest) → Build Docker image → Push image to GHCR → Trigger Render deploy → Health check (GET /health)

- If any test fails, the pipeline stops and nothing is deployed.
- Deployment only runs on the `main` branch.
- Pushes to `feature/*` branches run build and tests only.