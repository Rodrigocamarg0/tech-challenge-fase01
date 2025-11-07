# Roteiro de Vídeo – Tech Challenge Fase 01

## 1. Abertura (30s)
- Apresente-se rapidamente.
- Explique o objetivo geral: construir um pipeline completo para coleta, disponibilização e monitoramento de dados de livros.

## 2. Visão Geral do Projeto (60s)
- Mostre o diagrama em `docs/architecture.md` e conte o fluxo:
  1. Scraper coleta dados do site Books to Scrape.
  2. CSV é carregado por uma API FastAPI que expõe endpoints REST e ML-ready.
  3. Painel Streamlit permite análises, monitoração de métricas/logs e teste de payloads de predição.

## 3. Como Reproduzir (90s)
- Pré-requisitos: Python 3.10+, Poetry.
- Comandos principais (mostre no terminal):
  ```bash
  poetry install
  make scrape   # gera data/raw/books.csv
  make api      # sobe a API em http://localhost:8000
  make dashboard
  make test
  ```
- Explique variáveis `.env` relevantes (`BOOKS_CSV_PATH`, `BOOKS_ADMIN_USERNAME/PASSWORD`, `BOOKS_JWT_SECRET`, `BOOKS_LOG_PATH`).

## 4. Demonstração dos Endpoints (2 min)
- Abra Swagger em `http://localhost:8000/api/docs`.
- Mostre os seguintes grupos:
  - **Catálogo**: `GET /api/v1/books`, `/api/v1/books/{id}`, `/search`, `/top-rated`, `/price-range`.
  - **Metadados**: `GET /api/v1/categories`, `/stats/overview`, `/stats/categories`, `/health`.
  - **Autenticação/Admin**: `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `POST /api/v1/scraping/trigger` (mostrar uso de token Bearer).
  - **ML-ready**: `GET /api/v1/ml/features`, `/ml/training-data`, `POST /api/v1/ml/predictions`.
  - **Observabilidade**: `GET /metrics` (exibir Prometheus text) + mencionar logs JSON gravados em `data/logs/api.log`.

## 5. Demo do Dashboard (1 min)
- Rode `make dashboard` e mostre:
  - Métricas renderizadas.
  - Logs estruturados.
  - Possibilidade de enviar payload `POST /api/v1/ml/predictions` a partir do painel.

## 6. Monitoramento e Segurança (45s)
- Comente que todas as requisições são logadas em JSON e persistidas no arquivo configurável.
- Explique que `/metrics` permite monitorar requests/latências sem depender de Grafana externo.
- Reforce que rotas sensíveis possuem JWT e que secrets ficam em `.env`.

## 7. Testes e Conclusão (45s)
- Mostre `poetry run pytest` e destaque os 20 testes cobrindo scraper, API, auth, ML e métricas.
- Resuma próximos passos sugeridos (banco de dados, CI/CD, alertas simples).
- Finalize agradecendo e convidando para acessar o repositório/contatar o time.
