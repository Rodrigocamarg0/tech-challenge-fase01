from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

API_BASE = os.getenv("BOOKS_API_URL", "http://localhost:8000")
CSV_PATH = Path(os.getenv("BOOKS_CSV_PATH", "data/raw/books.csv"))
LOG_PATH = Path(os.getenv("BOOKS_LOG_PATH", "data/logs/api.log"))

st.set_page_config(page_title="Tech Challenge Dashboard", layout="wide")
st.title("📚 Tech Challenge – Monitoring & Analytics")


@st.cache_data(show_spinner=False)
def load_books() -> pd.DataFrame:
    if not CSV_PATH.exists():
        st.warning(f"CSV not found at {CSV_PATH}. Run the scraper first.")
        return pd.DataFrame()
    return pd.read_csv(CSV_PATH)


@st.cache_data(ttl=60, show_spinner=False)
def fetch_json(path: str):
    try:
        resp = requests.get(f"{API_BASE}{path}", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        st.error(f"Failed to reach API: {exc}")
        return None


@st.cache_data(ttl=30, show_spinner=False)
def fetch_text(path: str):
    try:
        resp = requests.get(f"{API_BASE}{path}", timeout=5)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as exc:
        st.error(f"Failed to reach API: {exc}")
        return None


books_df = load_books()
stats = fetch_json("/api/v1/stats/overview")
category_stats = fetch_json("/api/v1/stats/categories")
metrics_text = fetch_text("/metrics")

col1, col2, col3 = st.columns(3)
col1.metric("Books in CSV", len(books_df))
if stats:
    col2.metric("Average Price (£)", stats["average_price"])
    col3.metric("Avg Rating", sum(int(k) * v for k, v in stats["rating_distribution"].items()) / max(stats["total_books"], 1))

st.subheader("Category Breakdown")
if category_stats and category_stats["items"]:
    cat_df = pd.DataFrame(category_stats["items"])
    try:
        st.bar_chart(cat_df.set_index("category")["book_count"])
    except TypeError:
        st.warning("Chart rendering not supported in this environment; showing table instead.")
        st.dataframe(cat_df)
else:
    st.info("No category stats available yet.")

st.subheader("Recent Predictions")
pred_sample = st.text_area(
    "Paste sample predictions payload (JSON)",
    value='{"model_name": "demo", "predictions": [{"book_id": 1, "prediction": 0.7}]}',
)

if st.button("Send Predictions"):
    try:
        payload = json.loads(pred_sample)
        resp = requests.post(
            f"{API_BASE}/api/v1/ml/predictions",
            json=payload,
            timeout=5,
        )
        st.success(resp.json())
    except json.JSONDecodeError:
        st.error("Invalid JSON payload.")
    except requests.RequestException as exc:
        st.error(f"Failed to submit predictions: {exc}")

st.subheader("API Metrics")
if isinstance(metrics_text, str):
    st.code(metrics_text, language="text")
else:
    st.info("Metrics endpoint unavailable.")

st.subheader("Structured Logs (latest 200 lines)")

def load_logs(path: Path, limit: int = 200):
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as handle:
        lines = handle.readlines()[-limit:]
    entries = []
    for line in lines:
        try:
            entries.append(json.loads(line.strip()))
        except json.JSONDecodeError:
            continue
    return entries

log_entries = load_logs(LOG_PATH)
if log_entries:
    st.dataframe(log_entries)
else:
    st.info(f"No logs found at {LOG_PATH}. Generate traffic to populate them.")
