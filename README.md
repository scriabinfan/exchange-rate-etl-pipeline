# Exchange Rate ETL Pipeline
## What does it do?
    1. Python extracts exchange-rate API data
    2. Python transforms it lightly
    3. Python loads it into PostgreSQL table: raw_exchange_rates
    4. dbt reads raw_exchange_rates
    5. dbt creates cleaned/modelled tables:
    - stg_exchange_rates
    - mart_latest_rates
    6. Streamlit reads from PostgreSQL/dbt output

## Project Goals

- Apply OOP principles
- Build Modular ETL pipeline
- Unit testing with pytest
- CI using GitHub Actions
- Streamlit dashboard
- Docker and Docker-compose

## Tech Stack

- Python
- pandas
- requests
- pytest
- Streamlit
- Git
- GitHub Actions

## Project Structure

```text
src/
├── config.py
├── extractor.py
├── transformer.py
├── loader.py
├── pipeline.py
└── main.py

tests/
└── unit/
    ├── test_transformer.py
    └── test_pipeline.py

app/
└── dashboard.py