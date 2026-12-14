"""Helpers shared by all fetch scripts."""

import calendar
import json
import os
from datetime import date
from pathlib import Path

import requests

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
RAW_DIR = DATA_DIR / "raw"


def month_range(year: int, month: int) -> tuple[date, date]:
    """Return the first and last day of a month."""
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def get_json(url: str, params: dict | None = None):
    """GET a URL and return the JSON. Raises on HTTP errors so Airflow can retry."""
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def save_json(data, path: Path) -> Path:
    """Save data as JSON, creating folders if needed. Overwrites existing files."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))
    return path