"""Fetch monthly weather for Tokyo, with backfill from January 2024."""

from datetime import UTC, datetime, timedelta

from airflow.sdk import dag, task
from airflow.timetables.interval import CronDataIntervalTimetable

from src.fetch_weather import fetch_weather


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
    def fetch_tokyo(data_interval_start=None):
        year = data_interval_start.year
        month = data_interval_start.month
        path = fetch_weather("tokyo", year, month)
        print(f"Saved {path}")
        return str(path)

    fetch_tokyo()


ingest_weather()