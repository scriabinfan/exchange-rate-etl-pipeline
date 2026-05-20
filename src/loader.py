# src/loader.py
import pandas as pd
import psycopg2
from src.config import AppConfig
from src.database import PostgresConnection

class PostgresLoader:
    def __init__(self, config: AppConfig):
        self.config = config
        self.database = PostgresConnection(config)

    def _connect(self):
        return self.database.connect()

    def create_table_if_not_exists(self) -> None:
        create_table_query = """
        CREATE TABLE IF NOT EXISTS raw_exchange_rates (
            id SERIAL PRIMARY KEY,
            date DATE NOT NULL,
            base_currency VARCHAR(3) NOT NULL,
            target_currency VARCHAR(3) NOT NULL,
            rate NUMERIC NOT NULL,
            loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(create_table_query)

    def load(self, data: pd.DataFrame) -> None:
        self.create_table_if_not_exists()

        insert_query = """
        INSERT INTO raw_exchange_rates (
            date,
            base_currency,
            target_currency,
            rate
        )
        VALUES (%s, %s, %s, %s);
        """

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

        print(f"Loaded {len(rows)} rows into PostgreSQL.")