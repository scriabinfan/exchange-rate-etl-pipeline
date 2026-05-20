# src/config.py

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


# Load environment variables from the local .env file.
load_dotenv()


def get_required_env(variable_name: str) -> str:
    """Return a required environment variable or raise an error if it is missing."""
    value = os.getenv(variable_name)

    if value is None or value.strip() == "":
        raise ValueError(f"Missing required environment variable: {variable_name}")

    return value


@dataclass(frozen=True)
class AppConfig:
    """Stores application and database configuration loaded from environment variables."""

    base_currency: str = field(
        default_factory=lambda: get_required_env("BASE_CURRENCY")
    )

    api_url: str = field(
        default_factory=lambda: get_required_env("EXCHANGE_RATE_API_URL")
    )

    postgres_host: str = field(
        default_factory=lambda: get_required_env("POSTGRES_HOST")
    )

    postgres_port: int = field(
        default_factory=lambda: int(get_required_env("POSTGRES_PORT"))
    )

    postgres_db: str = field(
        default_factory=lambda: get_required_env("POSTGRES_DB")
    )

    postgres_user: str = field(
        default_factory=lambda: get_required_env("POSTGRES_USER")
    )

    postgres_password: str = field(
        default_factory=lambda: get_required_env("POSTGRES_PASSWORD")
    )