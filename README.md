## Data Pipeline Architecture
Objective is to replicate an actual ETL pipeline:

The project follows an ELT-style architecture:

1. Python extracts exchange-rate data from a public API.
2. Python loads the raw data into PostgreSQL.
3. dbt transforms the raw data into staging and mart models.
4. dbt tests validate data quality.
5. Streamlit is used for dashboard visualization.

## dbt Models

- `raw_exchange_rates`: Raw table loaded by Python.
- `stg_exchange_rates`: Cleaned staging model with standardized column names and data types.
- `mart_latest_exchange_rates`: Analytics-ready model containing the latest exchange rate for each currency pair.

## How to Run dbt

```bash
cd dbt/exchange_rates_dbt
dbt run
dbt test