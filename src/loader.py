# src/loader.py
import pandas as pd
from src.config import AppConfig
from src.database import PostgresConnection

class PostgresLoader:
    """Loads transformed exchange-rate data into PostgreSQL."""

    def __init__(self, config: AppConfig):
        """Initialize the loader with application configuration."""
        self.config = config
        self.database = PostgresConnection(config)

    def _connect(self):
        """Create a PostgreSQL connection using the shared database object."""
        return self.database.connect()

    def create_table_if_not_exists(self) -> None:
        """Create the raw exchange-rate table if it does not already exist."""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS raw_exchange_rates (
            id SERIAL PRIMARY KEY,
            date DATE NOT NULL,
            base_currency VARCHAR(3) NOT NULL,
            target_currency VARCHAR(3) NOT NULL,
            rate NUMERIC NOT NULL,
            loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT unique_exchange_rate_per_date_pair
                UNIQUE (date, base_currency, target_currency)
        );
        """

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(create_table_query)

    def load(self, data: pd.DataFrame) -> None:
        """Load exchange-rate records into PostgreSQL using an upsert strategy."""
        self.create_table_if_not_exists()

        insert_query = """
        INSERT INTO raw_exchange_rates (
            date,
            base_currency,
            target_currency,
            rate
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (date, base_currency, target_currency)
        DO UPDATE SET
            rate = EXCLUDED.rate,
            loaded_at = CURRENT_TIMESTAMP;
        """

        # Convert DataFrame rows into tuples expected by psycopg2.
        rows = [
            (
                row["date"],
                row["base_currency"],
                row["target_currency"],
                row["rate"],
            )
            for _, row in data.iterrows()
        ]

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.executemany(insert_query, rows)

        print(f"Upserted {len(rows)} rows into PostgreSQL.")