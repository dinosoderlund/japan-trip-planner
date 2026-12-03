"""Fetch daily historical weather for one city and one month from Open-Meteo api."""
import json
from pathlib import Path

import requests

URL = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 35.6895,
    "longitude": 139.6917,
    "start_date": "2025-04-01",
    "end_date": "2025-04-30",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,sunshine_duration",
    "timezone": "Asia/Tokyo",
}

response = requests.get(URL, params=params, timeout=30)
response.raise_for_status()
data = response.json()

output = Path("data/raw/weather/tokyo_2025-04.json")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(data, indent=2))

print(f"Saved {len(data['daily']['time'])} days to {output}")