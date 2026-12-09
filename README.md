# Japan Trip Planner

A data pipeline that finds the best week to visit Japan, based on weather,
holidays and the SEK/JPY exchange rate.

## Why I'm building this

I'm a data engineer and want to learn orchestration with Apache Airflow
and data processing with Apache Spark, using a question I actually care about.

## How it works (so far)

```mermaid
flowchart LR
    A[Open-Meteo API] -->|monthly DAG,<br/>one task per city| B[Airflow]
    B --> C[(data/raw/weather<br/>JSON per city and month)]
```

An Airflow DAG (`ingest_weather`) runs once per month and fetches daily
weather history from the [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
for Tokyo, Kyoto, Osaka and Sapporo. Each run covers exactly one month
(its *data interval*), and the DAG backfills automatically from January 2024.

Each city gets its own task through dynamic task mapping, so a failure in
one city can be retried without re-running the others.

The raw data is stored as one JSON file per city and month:

```
data/raw/weather/city=tokyo/month=2024-01.json
```

Each file is overwritten if the same month is fetched again, so re-runs
and retries never create duplicates (idempotent loads).

### Airflow concepts used

| Concept | Where |
|---|---|
| Data intervals (one run = one month) | `dags/ingest_weather.py` |
| Catchup / backfill from 2024 | `dags/ingest_weather.py` |
| Dynamic task mapping (one task per city) | `dags/ingest_weather.py` |
| Retries with delay | `dags/ingest_weather.py` |
| Idempotent writes, partitioned by city and month | `src/fetch_weather.py` |
| Config via environment variables (`DATA_DIR`) | `src/fetch_weather.py`, `docker-compose.yaml` |

## Project structure

```
japan-trip-planner/
├── dags/
│   ├── hello_world.py       # first DAG, used to learn the basics
│   └── ingest_weather.py    # monthly weather ingestion, one task per city
├── src/
│   └── fetch_weather.py     # fetch one city and one month from Open-Meteo
├── data/                    # local data (git-ignored)
├── docker-compose.yaml      # local Airflow in standalone mode
└── requirements.txt
```

The fetching logic lives in `src/` as plain Python, and the DAGs only
decide *when* it runs. That keeps the logic easy to run and test without Airflow.
The list of cities is defined once, in `src/fetch_weather.py`.

## Getting started

**Requirements:** Docker with Docker Compose, Python 3.

```bash
git clone git@github.com:dinosoderlund/japan-trip-planner.git
cd japan-trip-planner
```

Check your user ID with `id -u`. If it isn't `1000`, change `user:` in
`docker-compose.yaml`, so the container can write to the `data/` folder.

Start Airflow:

```bash
docker compose up -d
```

Open http://localhost:8080 and turn on the `ingest_weather` DAG.
It will backfill every month since January 2024.

> Login is disabled for local development
> (`SIMPLE_AUTH_MANAGER_ALL_ADMINS`). Never do this on a server.

Stop it with `docker compose stop`.

### Run the fetch script without Airflow

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/fetch_weather.py kyoto 2024 2
```

## Roadmap

- [x] Fetch weather for one city and month with plain Python
- [x] Run Airflow locally with Docker
- [x] Monthly ingestion DAG with backfill and retries
- [x] All cities with dynamic task mapping
- [ ] SEK/JPY exchange rates from the Riksbank API
- [ ] Japanese public holidays (crowd indicator)
- [ ] Data quality checks
- [ ] Spark job: clean the raw data and compute a "best week" score
- [ ] Streamlit app to show the results

## Tech stack

Apache Airflow 3 · Python · Docker · *(coming: Apache Spark, Streamlit)*