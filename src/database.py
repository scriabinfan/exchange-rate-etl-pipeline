# src/database.py

import psycopg2

from src.config import AppConfig


class PostgresConnection:
    """Creates PostgreSQL connections using the application configuration."""

    def __init__(self, config: AppConfig):
        """Initialize the connection object with database configuration."""
        self.config = config

    def connect(self):
        """Open and return a new PostgreSQL database connection."""
        return psycopg2.connect(
            host=self.config.postgres_host,
            port=self.config.postgres_port,
            dbname=self.config.postgres_db,
            user=self.config.postgres_user,
            password=self.config.postgres_password,
        )