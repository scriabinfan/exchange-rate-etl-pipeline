# app/dashboard.py
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
import pandas as pd
import streamlit as st
from src.config import AppConfig
from src.database import PostgresConnection


config = AppConfig()
database = PostgresConnection(config)


def read_sql(query: str) -> pd.DataFrame:
    with database.connect() as connection:
        return pd.read_sql(query, connection)


@st.cache_data(ttl=300)
def table_exists(table_name: str) -> bool:
    query = """
        select exists (
            select 1
            from information_schema.tables
            where table_schema = 'public'
              and table_name = %s
        );
    """

    with database.connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (table_name,))
            return cursor.fetchone()[0]


@st.cache_data(ttl=300)
def get_table_columns(table_name: str) -> list[str]:
    query = """
        select column_name
        from information_schema.columns
        where table_schema = 'public'
          and table_name = %s
        order by ordinal_position;
    """

    with database.connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (table_name,))
            return [row[0] for row in cursor.fetchall()]


@st.cache_data(ttl=300)
def load_raw_summary() -> pd.DataFrame:
    query = """
        select
            count(*) as total_raw_rows,
            count(distinct date) as available_dates,
            count(distinct target_currency) as target_currencies,
            min(date) as first_rate_date,
            max(date) as latest_rate_date
        from raw_exchange_rates;
    """

    return read_sql(query)


@st.cache_data(ttl=300)
def load_staging_rates() -> pd.DataFrame:
    query = """
        select
            id,
            rate_date,
            base_currency,
            target_currency,
            exchange_rate,
            loaded_at
        from stg_exchange_rates
        order by rate_date desc, target_currency;
    """

    return read_sql(query)


@st.cache_data(ttl=300)
def load_latest_rates() -> pd.DataFrame:
    query = """
        select
            rate_date,
            base_currency,
            target_currency,
            exchange_rate,
            loaded_at
        from mart_latest_exchange_rates
        order by target_currency;
    """

    return read_sql(query)


@st.cache_data(ttl=300)
def load_change_rates() -> pd.DataFrame:
    query = """
        select *
        from mart_exchange_rate_changes;
    """

    return read_sql(query)


def convert_numeric_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    df = df.copy()

    for column in columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    return df


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if {"base_currency", "target_currency"}.issubset(df.columns):
        df["currency_pair"] = (
            df["base_currency"].astype(str)
            + "/"
            + df["target_currency"].astype(str)
        )

    if "exchange_rate" in df.columns:
        df["inverse_exchange_rate"] = 1 / df["exchange_rate"]

    return df


st.set_page_config(
    page_title="Exchange Rate Data Pipeline",
    page_icon="💱",
    layout="wide",
)

st.title("Exchange Rate Data Pipeline Dashboard")

st.write(
    "This dashboard reads exchange-rate data from PostgreSQL. "
    "Python loads raw API data, dbt creates staging and mart models, "
    "and Streamlit visualizes the final outputs."
)

try:
    raw_summary = load_raw_summary()
    staging_rates = load_staging_rates()
    latest_rates = load_latest_rates()

    staging_rates = convert_numeric_columns(staging_rates, ["exchange_rate"])
    latest_rates = convert_numeric_columns(latest_rates, ["exchange_rate"])
    latest_rates = add_derived_columns(latest_rates)

    total_raw_rows = int(raw_summary.loc[0, "total_raw_rows"])
    available_dates = int(raw_summary.loc[0, "available_dates"])
    target_currencies = int(raw_summary.loc[0, "target_currencies"])
    first_rate_date = raw_summary.loc[0, "first_rate_date"]
    latest_rate_date = raw_summary.loc[0, "latest_rate_date"]

    overall_average = latest_rates["exchange_rate"].mean()
    overall_variance = latest_rates["exchange_rate"].var()
    overall_std = latest_rates["exchange_rate"].std()

    col1, col2, col3, col4, col5, col6, col7, col8 = st.columns(8)

    col1.metric("Raw rows", total_raw_rows)
    col2.metric("Dates", available_dates)
    col3.metric("Currencies", target_currencies)
    col4.metric("First date", str(first_rate_date))
    col5.metric("Latest date", str(latest_rate_date))
    col6.metric("Avg rate", round(overall_average, 4))
    col7.metric("Variance", round(overall_variance, 4))
    col8.metric("Std dev", round(overall_std, 4))

    st.caption(
        "Average, variance, and standard deviation are calculated across target "
        "currencies in the latest exchange-rate mart table."
    )

    st.divider()

    st.subheader("Latest Exchange Rates")

    selected_base = st.selectbox(
        "Base currency",
        sorted(latest_rates["base_currency"].unique()),
    )

    filtered_latest = latest_rates[
        latest_rates["base_currency"] == selected_base
    ].copy()

    selected_currencies = st.multiselect(
        "Target currencies",
        options=sorted(filtered_latest["target_currency"].unique()),
        default=sorted(filtered_latest["target_currency"].unique())[:10],
    )

    filtered_latest = filtered_latest[
        filtered_latest["target_currency"].isin(selected_currencies)
    ].copy()

    if not filtered_latest.empty:
        selected_average = filtered_latest["exchange_rate"].mean()
        selected_variance = filtered_latest["exchange_rate"].var()
        selected_std = filtered_latest["exchange_rate"].std()
        selected_min = filtered_latest["exchange_rate"].min()
        selected_max = filtered_latest["exchange_rate"].max()

        m1, m2, m3, m4, m5 = st.columns(5)

        m1.metric("Selected avg", round(selected_average, 4))
        m2.metric("Selected variance", round(selected_variance, 4))
        m3.metric("Selected std dev", round(selected_std, 4))
        m4.metric("Selected min", round(selected_min, 4))
        m5.metric("Selected max", round(selected_max, 4))

    st.dataframe(filtered_latest, use_container_width=True)

    st.subheader("Latest Exchange Rate Chart")

    if not filtered_latest.empty:
        chart_data = filtered_latest.set_index("currency_pair")["exchange_rate"]
        st.bar_chart(chart_data)
    else:
        st.warning("No currencies selected.")

    st.divider()

    st.subheader("Top and Lowest Exchange Rates")

    left, right = st.columns(2)

    with left:
        st.write("Top 10 highest rates")
        top_10 = latest_rates.sort_values(
            "exchange_rate",
            ascending=False,
        ).head(10)
        st.dataframe(top_10, use_container_width=True)

    with right:
        st.write("Lowest 10 rates")
        lowest_10 = latest_rates.sort_values(
            "exchange_rate",
            ascending=True,
        ).head(10)
        st.dataframe(lowest_10, use_container_width=True)

    st.divider()

    st.subheader("Exchange Rate Changes")

    if not table_exists("mart_exchange_rate_changes"):
        st.info(
            "The table mart_exchange_rate_changes does not exist. "
            "Create it with dbt if you want daily change analysis."
        )
    else:
        change_columns = get_table_columns("mart_exchange_rate_changes")
        change_rates = load_change_rates()

        change_rates = convert_numeric_columns(
            change_rates,
            [
                "exchange_rate",
                "previous_exchange_rate",
                "rate_change",
                "rate_change_percent",
            ],
        )

        change_rates = add_derived_columns(change_rates)

        if "rate_date" in change_rates.columns:
            change_rates = change_rates.sort_values(
                by=["rate_date", "target_currency"],
                ascending=[False, True],
            )

        required_change_columns = {
            "rate_date",
            "base_currency",
            "target_currency",
            "exchange_rate",
            "previous_exchange_rate",
            "rate_change",
            "rate_change_percent",
        }

        if not required_change_columns.issubset(set(change_rates.columns)):
            st.warning(
                "The change table exists, but it does not contain all expected "
                "change-analysis columns. Showing the table as-is."
            )
            st.write("Columns found:")
            st.code(", ".join(change_columns))
            st.dataframe(change_rates, use_container_width=True)
        else:
            filtered_changes = change_rates[
                (change_rates["base_currency"] == selected_base)
                & (change_rates["target_currency"].isin(selected_currencies))
            ].copy()

            valid_changes = filtered_changes[
                filtered_changes["previous_exchange_rate"].notna()
            ].copy()

            if valid_changes.empty:
                st.info(
                    "No valid daily changes yet. This usually means the database "
                    "only has one exchange-rate date. Run the ETL on another date, "
                    "then run dbt again."
                )
                st.dataframe(filtered_changes, use_container_width=True)
            else:
                latest_change_date = valid_changes["rate_date"].max()

                latest_day_changes = valid_changes[
                    valid_changes["rate_date"] == latest_change_date
                ].copy()

                avg_change = latest_day_changes["rate_change"].mean()
                avg_change_percent = latest_day_changes["rate_change_percent"].mean()
                biggest_increase = latest_day_changes["rate_change_percent"].max()
                biggest_decrease = latest_day_changes["rate_change_percent"].min()

                c1, c2, c3, c4 = st.columns(4)

                c1.metric("Change date", str(latest_change_date))
                c2.metric("Avg change", round(avg_change, 6))
                c3.metric("Avg change %", round(avg_change_percent, 4))
                c4.metric(
                    "Range %",
                    f"{round(biggest_decrease, 4)} to {round(biggest_increase, 4)}",
                )

                st.dataframe(latest_day_changes, use_container_width=True)

                st.subheader("Daily Change % Chart")

                change_chart = latest_day_changes.set_index("currency_pair")[
                    "rate_change_percent"
                ]

                st.bar_chart(change_chart)

                left, right = st.columns(2)

                with left:
                    st.write("Top 10 biggest increases")
                    top_increases = latest_day_changes.sort_values(
                        "rate_change_percent",
                        ascending=False,
                    ).head(10)
                    st.dataframe(top_increases, use_container_width=True)

                with right:
                    st.write("Top 10 biggest decreases")
                    top_decreases = latest_day_changes.sort_values(
                        "rate_change_percent",
                        ascending=True,
                    ).head(10)
                    st.dataframe(top_decreases, use_container_width=True)

    st.divider()

    with st.expander("View staging model: stg_exchange_rates"):
        st.write(
            "This dbt view standardizes the raw table by renaming date to "
            "rate_date, converting currency codes to uppercase, casting rate "
            "to numeric, and filtering null rates."
        )
        st.dataframe(staging_rates, use_container_width=True)

    with st.expander("View latest mart: mart_latest_exchange_rates"):
        st.write(
            "This dbt table keeps the latest available exchange rate for each "
            "base and target currency pair."
        )
        st.dataframe(latest_rates, use_container_width=True)

except Exception as error:
    st.error("Could not load data from PostgreSQL.")
    st.write(
        "Check that Docker, PostgreSQL, Python ETL, dbt run, and dbt test "
        "have all completed successfully."
    )
    st.exception(error)