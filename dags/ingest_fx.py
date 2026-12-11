"""Fetch monthly SEK/JPY exchange rates, with backfill from January 2024."""

from datetime import UTC, datetime, timedelta

from airflow.sdk import dag, task
from airflow.timetables.interval import CronDataIntervalTimetable

from src.fetch_fx import fetch_fx


@dag(
    schedule=CronDataIntervalTimetable("@monthly", timezone="UTC"),
    start_date=datetime(2024, 1, 1, tzinfo=UTC),
    catchup=True,
    max_active_runs=1,
    default_args={
        "retries": 4,
        "retry_delay": timedelta(minutes=1),
        "retry_exponential_backoff": True,
    },
    tags=["ingestion", "fx"],
)
def ingest_fx():
    @task
    def fetch(data_interval_start=None):
        path = fetch_fx(data_interval_start.year, data_interval_start.month)
        print(f"Saved {path}")
        return str(path)

    fetch()


ingest_fx()