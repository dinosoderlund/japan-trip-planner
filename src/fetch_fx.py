"""Fetch daily SEK/JPY exchange rates from the Riksbank for one month."""

import argparse
from pathlib import Path

from src.common import RAW_DIR, get_json, month_range, save_json

BASE_URL = "https://api.riksbank.se/swea/v1/Observations"
SERIES = "SEKJPYPMI"  # SEK per 100 JPY


def fetch_fx(year: int, month: int) -> Path:
    """Fetch one month of SEK/JPY rates and save them as JSON."""
    start, end = month_range(year, month)
    url = f"{BASE_URL}/{SERIES}/{start.isoformat()}/{end.isoformat()}"

    data = get_json(url)
    output = RAW_DIR / "fx" / f"series={SERIES}" / f"month={start:%Y-%m}.json"
    return save_json(data, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch SEK/JPY rates for one month")
    parser.add_argument("year", type=int)
    parser.add_argument("month", type=int)
    args = parser.parse_args()

    path = fetch_fx(args.year, args.month)
    print(f"Saved {path}")