"""Fetch daily SEK/JPY exchange rates from the Riksbank for one month."""

import argparse
import calendar
import json
import os
from datetime import date
from pathlib import Path

import requests

BASE_URL = "https://api.riksbank.se/swea/v1/Observations"
SERIES = "SEKJPYPMI"  # SEK per 100 JPY

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
RAW_DIR = DATA_DIR / "raw" / "fx"


def month_range(year: int, month: int) -> tuple[date, date]:
    """Return the first and last day of a month."""
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def fetch_fx(year: int, month: int) -> Path:
    """Fetch one month of SEK/JPY rates and save them as JSON."""
    start, end = month_range(year, month)
    url = f"{BASE_URL}/{SERIES}/{start.isoformat()}/{end.isoformat()}"

    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()

    output = RAW_DIR / f"series={SERIES}" / f"month={start:%Y-%m}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch SEK/JPY rates for one month")
    parser.add_argument("year", type=int)
    parser.add_argument("month", type=int)
    args = parser.parse_args()

    path = fetch_fx(args.year, args.month)
    print(f"Saved {path}")