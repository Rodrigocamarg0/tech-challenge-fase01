SCRAPE_OUTPUT ?= data/raw/books.csv
SCRAPE_DELAY ?= 0.25
SCRAPE_LIMIT ?=
TEST_TARGET ?=
UVICORN_HOST ?= 0.0.0.0
UVICORN_PORT ?= 8000

.PHONY: dashboard
dashboard:
	poetry run streamlit run dashboard/app.py

.PHONY: scrape
scrape:
	poetry run python scripts/scrape_books.py --output $(SCRAPE_OUTPUT) --delay $(SCRAPE_DELAY) $(if $(SCRAPE_LIMIT),--limit $(SCRAPE_LIMIT),)

.PHONY: test
test:
	poetry run pytest $(TEST_TARGET)

.PHONY: api
api:
	poetry run uvicorn api.main:app --host $(UVICORN_HOST) --port $(UVICORN_PORT)
