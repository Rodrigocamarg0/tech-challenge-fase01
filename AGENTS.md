# Repository Guidelines

## Project Structure & Module Organization
Keep code discoverable and layered. Store automation under `scripts/` (e.g., `scripts/scrape_books.py` for the Books to Scrape crawler), API logic under `api/` (`api/main.py`, `api/routers/books.py`), and shared utilities in `core/`. Persist raw scrapes in `data/raw/books.csv`, cleansed tables in `data/processed/`, and database migrations in `infra/`. Architectural assets and Swagger exports live in `docs/`. Mirror this layout inside `tests/` (for example `tests/api/test_books.py`) to simplify targeted runs.

## Build, Test, and Development Commands
- `poetry install`: resolves and installs runtime + tooling into the managed virtualenv.
- `poetry run python scripts/scrape_books.py --output data/raw/books.csv`: executes the scraping pipeline and refreshes the raw dataset.
- `make scrape`: thin wrapper around the command above (use `SCRAPE_LIMIT=20` or `SCRAPE_DELAY=0.4` to tune runs).
- `make api`: starts the FastAPI app with `uvicorn api.main:app --reload`.
- `make format`: runs `black` and `isort` on all Python modules via `poetry run`.
- `make test`: executes pytest plus coverage; prefer `make test TARGET=tests/api` for focused suites.
- `make dashboard`: launches the Streamlit monitoring UI; requires the API running locally or exposed via `BOOKS_API_URL`.

## Coding Style & Naming Conventions
Python sources use 4‑space indentation, type hints on all public functions, and Google‑style docstrings for modules that orchestrate workflows. Favor pure functions in `core/` and dependency-injected classes inside `api/`. Adopt `snake_case` for modules and functions, `CamelCase` for classes, and descriptive file names (e.g., `books_repository.py`). Run `ruff check .` locally; zero lint warnings are required before opening a PR.

## Testing Guidelines
Target pytest coverage ≥85% for `scripts/` and `api/`. Collocate fixtures under `tests/fixtures/` and name test files after the unit under test (`test_scrape_pipeline.py`). Mock network and disk I/O so tests stay hermetic. Execute `make test` before every push; use `pytest -k "books"` when iterating on a specific endpoint. Attach coverage reports (`htmlcov/index.html`) to PRs that touch critical paths.

## Commit & Pull Request Guidelines
Use Conventional Commits (`feat: add stats endpoint`, `fix: handle empty price`). Bundle related changes; avoid “misc” commits. PRs must describe motivation, summarize functional impact, list new commands or env vars, and link to tracking issues or architecture docs. Include curl or HTTPie examples for new endpoints and screenshots of Swagger diffs when applicable. Seek at least one review for scraper changes and two for API contracts.

## Security & Configuration Tips
Never commit `.env` or credentials; rely on `.env.example` to document required keys (`DATABASE_URL`, `SCRAPER_DELAY_MS`, `BOOKS_CSV_PATH`, `BOOKS_ADMIN_USERNAME`, `BOOKS_ADMIN_PASSWORD`, `BOOKS_JWT_SECRET`). Sanitize scraped HTML before persistence, throttle outbound requests via `SCRAPER_MAX_QPS`, and rotate JWT secrets per environment. Ship structured request logs (JSON) to your observability stack and scrape the `/metrics` endpoint for performance dashboards. When deploying, ensure the FastAPI service reads the CSV path from the environment and that the health endpoint checks file freshness plus database connectivity once persistence is introduced.
