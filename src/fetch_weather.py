"""Fetch daily historical weather from Open-Meteo for one city and one month."""

import argparse
import calendar
import json
import os
from datetime import date
from pathlib import Path

import requests

URL = "https://archive-api.open-meteo.com/v1/archive"
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
RAW_DIR = DATA_DIR / "raw" / "weather"

CITIES = {
    "tokyo": {"lat": 35.6895, "lon": 139.6917},
    "kyoto": {"lat": 35.0116, "lon": 135.7681},
    "osaka": {"lat": 34.6937, "lon": 135.5023},
    "sapporo": {"lat": 43.0618, "lon": 141.3545},
}

DAILY_VARS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "sunshine_duration",
]


def month_range(year: int, month: int) -> tuple[date, date]:
    """Return the first and last day of a month."""
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def fetch_weather(city: str, year: int, month: int) -> Path:
    """Fetch one month of daily weather for one city and save it as JSON."""
    coords = CITIES[city]
    start, end = month_range(year, month)

    params = {
        "latitude": coords["lat"],
        "longitude": coords["lon"],
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": ",".join(DAILY_VARS),
        "timezone": "Asia/Tokyo",
    }

    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    output = RAW_DIR / f"city={city}" / f"month={start:%Y-%m}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch weather for one city and month")
    parser.add_argument("city", choices=CITIES.keys())
    parser.add_argument("year", type=int)
    parser.add_argument("month", type=int)
    args = parser.parse_args()

    path = fetch_weather(args.city, args.year, args.month)
    print(f"Saved {path}")