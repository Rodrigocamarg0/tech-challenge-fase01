# Tech Challenge – Book Data Pipeline

This repository hosts the Phase 01 Tech Challenge solution. Step one is a robust scraper that ingests all books from [Books to Scrape](https://books.toscrape.com) and normalizes the data for downstream APIs and analytics.

## Quickstart

```bash
poetry install
poetry run python scripts/scrape_books.py --output data/raw/books.csv
# or use the make wrapper (default output goes to data/raw/books.csv)
make scrape
# boot the FastAPI server (http://127.0.0.1:8000/api/docs)
make api
# launch the Streamlit monitoring dashboard
make dashboard
# build and run everything via Docker Compose
docker compose up --build
# run unit tests (mocked scraper parsing, CSV writer, price handler)
make test
```

Key flags:
- `--limit 20` scrapes only the first 20 books (useful for smoke tests).
- `--delay 0.4` adjusts the throttle between HTTP requests to respect the target site.
Environment overrides are supported via the Makefile—e.g., `SCRAPE_LIMIT=20 make scrape`.

## Data Outputs

`data/raw/books.csv` contains one row per book with: `title`, `price_gbp`, `rating`, `availability`, `category`, `detail_page`, and `image_url`. Regenerate the file whenever you refresh the dataset; processed artifacts should sit under `data/processed/`.

## API Service

- Entry point: `api/main.py` exposes the FastAPI app.
- `make api` (or `poetry run uvicorn api.main:app --reload`) starts the server on port 8000. Swagger UI lives at `http://localhost:8000/api/docs` and Redoc at `/api/redoc`. Visiting `/` redirects to `/api/docs`.
- The API reads `data/raw/books.csv` by default. Override via `BOOKS_CSV_PATH=/path/to/books.csv make api`.
- Provided endpoints:
  - `GET /api/v1/books` – full catalogue.
  - `GET /api/v1/books/{id}` – single record.
  - `GET /api/v1/books/search` – filter by title/category.
  - `GET /api/v1/books/top-rated` – highest-rated books.
  - `GET /api/v1/books/price-range` – filter by price bounds.
  - `GET /api/v1/categories` – category list with counts.
  - `GET /api/v1/stats/overview|categories` – insight dashboards.
- `GET /api/v1/health` – status + source info.
- `POST /api/v1/auth/login|refresh` – obtain/refresh JWTs for admin users.
- `POST /api/v1/scraping/trigger` – protected endpoint that reruns the scraper.
- `GET /api/v1/ml/features` – feature vectors (price, rating, availability count, category).
- `GET /api/v1/ml/training-data` – feature + target pairs for supervised learning.
- `POST /api/v1/ml/predictions` – accept prediction payloads for auditing/feedback loops.
- `/metrics` – Prometheus-style counters/latency gauges for all routes (unauthenticated).

### Authentication

- Default admin credentials: `admin` / `changeme`. Override with `BOOKS_ADMIN_USERNAME` and `BOOKS_ADMIN_PASSWORD` environment variables (never commit secrets; use `.env`).
- JWT configuration: `BOOKS_JWT_SECRET`, `BOOKS_JWT_ALGORITHM`, `BOOKS_ACCESS_TOKEN_TTL`, `BOOKS_REFRESH_TOKEN_TTL`.
- Requests to `/api/v1/scraping/trigger` require a Bearer token issued from `/api/v1/auth/login`.

## Monitoring & Analytics

- Structured JSON logs for every request are emitted via `StructuredLoggingMiddleware`. Forward them to your log shipper of choice for observability.
- Performance metrics (request counts, average latency, per-path counters) are available at `/metrics` in Prometheus exposition format.
- Run `make dashboard` (Streamlit) to visualize category distributions, inspect `/metrics`, review the latest structured logs (read from `BOOKS_LOG_PATH`), and manually send ML predictions payloads. Override `BOOKS_API_URL`/`BOOKS_CSV_PATH`/`BOOKS_LOG_PATH` to point at remote deployments.

## Docker Deployment

1. Garanta que `data/raw/books.csv` exista (rode `make scrape` localmente ou execute `docker compose run api poetry run python scripts/scrape_books.py --output /app/data/raw/books.csv`).
2. Suba os serviços (API + dashboard):
   ```bash
   docker compose up --build
   ```
3. Endpoints expostos:
   - API: `http://localhost:8000/api/docs`
   - Dashboard: `http://localhost:8501`

O volume `./data` é montado em `/app/data`, preservando CSVs e logs (`BOOKS_LOG_PATH`). Ajuste variáveis no `docker-compose.yml` conforme necessário.

## Testing

`pytest` is configured via Poetry and runs without network calls by mocking HTML fixtures. Use `make test` for the full suite or `TEST_TARGET=tests/test_scrape_books.py make test` to scope a single module. Keep adding fixture-backed tests as the scraper evolves.

## Next Steps

- Add persistence (SQLite/Postgres) so writes/filters scale beyond CSV.
- Add CI jobs that run `make scrape` (with a low `SCRAPE_LIMIT`) and `make test` on every push.
- Document processed-data contracts once transformations and the API schema are in place.
