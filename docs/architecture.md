# Tech Challenge – Arquitetura e Documentação

## Visão Geral

O projeto entrega um pipeline completo para ingestão dos dados do site Books to Scrape, disponibilização via API pública e monitoramento local.

1. **Scraper** (`scripts/scrape_books.py`): extrai todos os livros, normaliza os campos e grava `data/raw/books.csv`.
2. **API FastAPI** (`api/main.py`): carrega o CSV em memória via `BookRepository`, expõe rotas REST, autenticação JWT e endpoints ML-ready.
3. **Dashboard Streamlit** (`dashboard/app.py`): consome a API/CSV para gráficos, envia payloads de predição e mostra métricas/logs.

## Componentes e Fluxos
crea
```mermaid
flowchart LR
    A[Books to Scrape] -- HTTP scrape --> B[Scraper scripts/scrape_books.py]
    B -- CSV output --> C[data/raw/books.csv]
    C -- load --> D[FastAPI BookRepository]
    D -- REST responses --> E[API Clients]
    E -- auth requests --> F[JWT Auth Service]
    D -- ML endpoints --> G[ML Consumers]
    D -- Metrics/logs --> H[Monitoring Middleware]
    H -- Prometheus text --> I[/metrics]
    H -- JSON logs --> J[data/logs/api.log]
    C & D & I & J --> K[Streamlit Dashboard]
```

## Endpoints Principais

- `GET /api/v1/books` / `/{id}` / `/search` / `/top-rated` / `/price-range`
- `GET /api/v1/categories`, `/api/v1/stats/overview`, `/api/v1/stats/categories`, `/api/v1/health`
- `POST /api/v1/auth/login`, `/api/v1/auth/refresh`, `POST /api/v1/scraping/trigger`
- `GET /api/v1/ml/features`, `/api/v1/ml/training-data`, `POST /api/v1/ml/predictions`
- `GET /metrics` (Prometheus), root redirect para `/api/docs`

## Autenticação e Segurança

- Credenciais admin: `BOOKS_ADMIN_USERNAME` / `BOOKS_ADMIN_PASSWORD`
- JWT (HS256) com TTL configurável via `.env`
- `POST /api/v1/scraping/trigger` exige Bearer token; demais rotas são públicas

## Monitoramento & Analytics

- Logs estruturados em `data/logs/api.log`
- Métricas em `/metrics`
- Dashboard `make dashboard` lê CSV, métricas e logs para análises rápidas

## Workflows

1. `poetry install` → `make scrape`
2. `make api` para subir a API (Swagger em `/api/docs`)
3. `make dashboard` para visualizações e testes de payloads ML
4. `make test` (20 testes: scraper + API + auth + ML + métricas)
