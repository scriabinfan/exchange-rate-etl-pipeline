# app/dashboard.py
import os
import pandas as pd
import psycopg2
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "exchange_rates_db"),
        user=os.getenv("POSTGRES_USER", "admin"),
        password=os.getenv("POSTGRES_PASSWORD", "admin"),
    )


@st.cache_data(ttl=300)
def load_latest_rates():
    query = """
        select
            rate_date,
            base_currency,
            target_currency,
            currency_pair,
            exchange_rate,
            inverse_exchange_rate,
            loaded_at
        from mart_latest_exchange_rates
        order by target_currency;
    """

    with get_connection() as connection:
        return pd.read_sql(query, connection)


@st.cache_data(ttl=300)
def load_raw_summary():
    query = """
        select
            count(*) as total_raw_rows,
            count(distinct target_currency) as target_currencies,
            min(date) as first_rate_date,
            max(date) as latest_rate_date
        from raw_exchange_rates;
    """

    with get_connection() as connection:
        return pd.read_sql(query, connection)


st.set_page_config(
    page_title="Exchange Rate Data Pipeline",
    page_icon="💱",
    layout="wide",
)

st.title("Exchange Rate Data Pipeline Dashboard")

st.write(
    "This dashboard reads exchange-rate data from PostgreSQL after it has been "
    "loaded by a Python ETL pipeline and transformed with dbt."
)

try:
    latest_rates = load_latest_rates()
    raw_summary = load_raw_summary()

    total_raw_rows = int(raw_summary.loc[0, "total_raw_rows"])
    target_currencies = int(raw_summary.loc[0, "target_currencies"])
    first_rate_date = raw_summary.loc[0, "first_rate_date"]
    latest_rate_date = raw_summary.loc[0, "latest_rate_date"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Raw rows", total_raw_rows)
    col2.metric("Target currencies", target_currencies)
    col3.metric("First date", str(first_rate_date))
    col4.metric("Latest date", str(latest_rate_date))

    st.divider()

    st.subheader("Latest Exchange Rates")

    selected_base = st.selectbox(
        "Base currency",
        sorted(latest_rates["base_currency"].unique()),
    )

    filtered_rates = latest_rates[
        latest_rates["base_currency"] == selected_base
    ]

    selected_currencies = st.multiselect(
        "Target currencies",
        options=sorted(filtered_rates["target_currency"].unique()),
        default=sorted(filtered_rates["target_currency"].unique())[:10],
    )

    filtered_rates = filtered_rates[
        filtered_rates["target_currency"].isin(selected_currencies)
    ]

    st.dataframe(filtered_rates, use_container_width=True)

    st.subheader("Exchange Rate Chart")

    chart_data = filtered_rates.set_index("currency_pair")["exchange_rate"]

    st.bar_chart(chart_data)

    st.subheader("Top 10 Highest Exchange Rates")

    top_10 = filtered_rates.sort_values(
        "exchange_rate",
        ascending=False,
    ).head(10)

    st.dataframe(top_10, use_container_width=True)

except Exception as error:
    st.error("Could not load data from PostgreSQL.")
    st.write("Check that Docker, PostgreSQL, Python ETL, and dbt have all run successfully.")
    st.exception(error)