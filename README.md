"""# Exchange Rate ETL Pipeline

Small data engineering project built to practice a realistic ELT workflow with Python, PostgreSQL, dbt, and Streamlit.

## Overview

The pipeline extracts exchange-rate data from a public API, stores the raw data in PostgreSQL, transforms it with dbt, and displays the results in a Streamlit dashboard.

Architecture: API -> Python ETL -> PostgreSQL -> dbt -> Streamlit

## Stack

- Python
- PostgreSQL
- Docker
- dbt
- pytest
- Streamlit
- GitHub Actions

## What it includes

- Object-oriented Python ETL structure
- API extraction with requests
- PostgreSQL loading with upsert logic
- dbt staging and mart models
- dbt data quality tests
- Python unit tests with pytest
- Streamlit dashboard for exploration
- Environment variables with .env

## Main dbt models

- raw_exchange_rates: raw data loaded by Python
- stg_exchange_rates: cleaned staging view
- mart_latest_exchange_rates: latest rate per currency pair
- mart_exchange_rate_changes: rate changes across available dates

## Run locally

Start PostgreSQL:

    docker compose up -d

Run the ETL:

    python -m src.main

Run dbt:

    cd dbt/exchange_rates_dbt
    dbt run
    dbt test
    cd ../..

Run Python tests:

    python -m pytest

Run the dashboard:

    python -m streamlit run app/dashboard.py

## Environment

Create a .env file from .env.example before running the project.
"""
