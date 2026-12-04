from datetime import datetime

from airflow.sdk import dag, task


@dag(
    schedule=None,
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["learning"],
)
def hello_world():
    @task
    def pick_destination():
        print("Picking a destination...")
        return "Kyoto"

    @task
    def plan_trip(city: str):
        print(f"Planning a trip to {city}!")

    plan_trip(pick_destination())


hello_world()