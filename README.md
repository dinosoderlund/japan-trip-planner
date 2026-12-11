# Japan Trip Planner

A data pipeline that finds the best week to visit Japan, based on weather,
holidays and the SEK/JPY exchange rate.

## Why I'm building this

I'm a data engineer and want to learn orchestration with Apache Airflow
and data processing with Apache Spark, using a question I actually care about.

## How it works (so far)

```mermaid
flowchart LR
    A[Open-Meteo API] -->|ingest_weather<br/>one task per city| C[(data/raw/weather)]
    B[Riksbank API] -->|ingest_fx| D[(data/raw/fx)]
```

Two Airflow DAGs run once per month. Each run covers exactly one month
(its *data interval*), and both DAGs backfill automatically from January 2024.

**Weather:** `ingest_weather` fetches daily weather history from the
[Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
for Tokyo, Kyoto, Osaka and Sapporo. Each city gets its own task through
dynamic task mapping, so a failure in one city can be retried without
re-running the others.

**Exchange rates:** `ingest_fx` fetches daily SEK/JPY rates from the
[Riksbank API](https://www.riksbank.se/en-gb/statistics/interest-rates-and-exchange-rates/retrieving-interest-rates-and-exchange-rates-via-api/)
(series `SEKJPYPMI`, SEK per 100 JPY, banking days only). The API is
rate-limited, so the DAG runs one month at a time and retries with
exponential backoff.

The raw data is stored as one JSON file per month (and city):

```
data/raw/weather/city=tokyo/month=2024-01.json
data/raw/fx/series=SEKJPYPMI/month=2024-01.json
```

Each file is overwritten if the same month is fetched again, so re-runs
and retries never create duplicates (idempotent loads).

### Airflow concepts used

| Concept | Where |
|---|---|
| Data intervals (one run = one month) | both DAGs |
| Catchup / backfill from 2024 | both DAGs |
| Dynamic task mapping (one task per city) | `dags/ingest_weather.py` |
| Retries with delay | both DAGs |
| Exponential backoff for a rate-limited API | `dags/ingest_fx.py` |
| Limiting concurrency with `max_active_runs` | both DAGs |
| Idempotent writes, partitioned by month | `src/` |
| Config via environment variables (`DATA_DIR`) | `src/`, `docker-compose.yaml` |

## Project structure

```
japan-trip-planner/
├── dags/
│   ├── hello_world.py       # first DAG, used to learn the basics
│   ├── ingest_weather.py    # monthly weather ingestion, one task per city
│   └── ingest_fx.py         # monthly SEK/JPY ingestion
├── src/
│   ├── fetch_weather.py     # fetch one city and one month from Open-Meteo
│   └── fetch_fx.py          # fetch one month of SEK/JPY rates
├── data/                    # local data (git-ignored)
├── docker-compose.yaml      # local Airflow in standalone mode
└── requirements.txt
```

The fetching logic lives in `src/` as plain Python, and the DAGs only
decide *when* it runs. That keeps the logic easy to run and test without Airflow.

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

Open http://localhost:8080 and turn on `ingest_weather` and `ingest_fx`.
They will backfill every month since January 2024.

> Login is disabled for local development
> (`SIMPLE_AUTH_MANAGER_ALL_ADMINS`). Never do this on a server.

Stop it with `docker compose stop`.

### Run the fetch scripts without Airflow

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/fetch_weather.py kyoto 2024 2
python src/fetch_fx.py 2024 2
```

## Roadmap

- [x] Fetch weather for one city and month with plain Python
- [x] Run Airflow locally with Docker
- [x] Monthly ingestion DAG with backfill and retries
- [x] All cities with dynamic task mapping
- [x] SEK/JPY exchange rates from the Riksbank API
- [ ] Japanese public holidays (crowd indicator)
- [ ] Data quality checks
- [ ] Spark job: clean the raw data and compute a "best week" score
- [ ] Streamlit app to show the results

## Tech stack

Apache Airflow 3 · Python · Docker · *(coming: Apache Spark, Streamlit)*