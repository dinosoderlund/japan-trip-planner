"""Fetch daily historical weather from Open-Meteo for one city and one month."""

import argparse
from pathlib import Path

from src.common import RAW_DIR, get_json, month_range, save_json

URL = "https://archive-api.open-meteo.com/v1/archive"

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

    data = get_json(URL, params=params)
    output = RAW_DIR / "weather" / f"city={city}" / f"month={start:%Y-%m}.json"
    return save_json(data, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch weather for one city and month")
    parser.add_argument("city", choices=CITIES.keys())
    parser.add_argument("year", type=int)
    parser.add_argument("month", type=int)
    args = parser.parse_args()

    path = fetch_weather(args.city, args.year, args.month)
    print(f"Saved {path}")