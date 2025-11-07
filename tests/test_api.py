from __future__ import annotations

from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api.main import create_app
from api.dependencies import get_repository
from api.services.repository import BookRepository
from api.config import get_settings

FIXTURE_CSV = Path(__file__).parent / "fixtures" / "books.csv"


@pytest.fixture(autouse=True)
def configure_env(monkeypatch):
    monkeypatch.setenv("BOOKS_ADMIN_USERNAME", "testadmin")
    monkeypatch.setenv("BOOKS_ADMIN_PASSWORD", "s3cret")
    monkeypatch.setenv("BOOKS_JWT_SECRET", "super-secret-key")
    monkeypatch.setenv("BOOKS_CSV_PATH", str(FIXTURE_CSV))
    monkeypatch.setenv("BOOKS_LOG_PATH", "data/logs/test_api.log")
    get_settings.cache_clear()


@pytest.fixture()
def client(monkeypatch):
    repo = BookRepository(FIXTURE_CSV)
    app = create_app()
    app.dependency_overrides[get_repository] = lambda: repo
    with TestClient(app) as test_client:
        yield test_client


def test_list_books(client: TestClient):
    resp = client.get("/api/v1/books")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["total"] == 3
    assert len(payload["items"]) == 3


def test_get_book(client: TestClient):
    resp = client.get("/api/v1/books/1")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Alpha"


def test_search_books(client: TestClient):
    resp = client.get("/api/v1/books/search", params={"title": "ma"})
    assert resp.status_code == 200
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["title"] == "Gamma"


def test_categories(client: TestClient):
    resp = client.get("/api/v1/categories")
    names = [item["name"] for item in resp.json()]
    assert names == ["Mystery", "Travel"]


def test_stats_overview(client: TestClient):
    resp = client.get("/api/v1/stats/overview")
    data = resp.json()
    assert data["total_books"] == 3
    assert data["rating_distribution"] == {"3": 1, "4": 1, "5": 1}


def test_price_range(client: TestClient):
    resp = client.get("/api/v1/books/price-range", params={"min_price": 12, "max_price": 18})
    payload = resp.json()
    assert payload["total"] == 1
    assert payload["items"][0]["title"] == "Gamma"


def test_root_redirects_to_docs(client: TestClient):
    resp = client.get("/", follow_redirects=False)
    assert resp.status_code in {302, 307}
    assert resp.headers["location"] == "/api/docs"


def test_login_success(client: TestClient):
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "testadmin", "password": "s3cret"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data and "refresh_token" in data


def test_login_failure(client: TestClient):
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "wrong", "password": "bad"},
    )
    assert resp.status_code == 401


def test_refresh_and_protected_endpoint(monkeypatch, client: TestClient):
    from api.routers import admin as admin_router

    def fake_run(cmd, check, capture_output):
        class Result:
            stderr = b""

        return Result()

    monkeypatch.setattr(admin_router.subprocess, "run", fake_run)

    login = client.post(
        "/api/v1/auth/login",
        json={"username": "testadmin", "password": "s3cret"},
    ).json()

    refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login["refresh_token"]},
    )
    assert refresh.status_code == 200
    access_token = refresh.json()["access_token"]

    unauthorized = client.post("/api/v1/scraping/trigger")
    assert unauthorized.status_code == 401

    resp = client.post(
        "/api/v1/scraping/trigger",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Scraper triggered"


def test_ml_features(client: TestClient):
    resp = client.get("/api/v1/ml/features")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["total"] == 3
    assert payload["items"][0]["availability_count"] >= 0


def test_ml_training_data(client: TestClient):
    resp = client.get("/api/v1/ml/training-data")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["items"][0]["features"]["id"] == payload["items"][0]["id"]
    assert payload["items"][0]["target_rating"] == payload["items"][0]["features"]["rating"]


def test_ml_predictions(client: TestClient):
    resp = client.post(
        "/api/v1/ml/predictions",
        json={
            "model_name": "baseline",
            "predictions": [
                {"book_id": 1, "prediction": 0.9},
                {"book_id": 2, "prediction": 0.5},
            ],
        },
    )
    assert resp.status_code == 200
    assert resp.json()["accepted_ids"] == [1, 2]


def test_metrics_endpoint(client: TestClient):
    client.get("/api/v1/books")
    resp = client.get("/metrics")
    assert resp.status_code == 200
    assert "api_requests_total" in resp.text
