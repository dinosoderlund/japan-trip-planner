"""Fetch monthly weather for all cities, with backfill from January 2024."""

from datetime import UTC, datetime, timedelta

from airflow.sdk import dag, task
from airflow.timetables.interval import CronDataIntervalTimetable

from src.fetch_weather import CITIES, fetch_weather


@dag(
    schedule=CronDataIntervalTimetable("@monthly", timezone="UTC"),
    start_date=datetime(2024, 1, 1, tzinfo=UTC),
    catchup=True,
    max_active_runs=2,
    default_args={
        "retries": 3,
        "retry_delay": timedelta(minutes=1),
    },
    tags=["ingestion", "weather"],
)
def ingest_weather():
    @task
    def fetch_city(city: str, data_interval_start=None):
        path = fetch_weather(city, data_interval_start.year, data_interval_start.month)
        print(f"Saved {path}")
        return str(path)

    fetch_city.expand(city=list(CITIES))


ingest_weather()