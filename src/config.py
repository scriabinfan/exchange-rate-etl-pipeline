# src/config.py
import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

def get_required_env(variable_name: str) -> str:
    value = os.getenv(variable_name)

    if value is None or value.strip() == "":
        raise ValueError(f"Missing required environment variable: {variable_name}")

    return value

@dataclass
class AppConfig:
    base_currency: str = os.getenv("BASE_CURRENCY", "EUR")
    api_url: str = os.getenv(
        "EXCHANGE_RATE_API_URL",
        "https://api.frankfurter.app/latest",
    )

    postgres_host: str = get_required_env("POSTGRES_HOST")
    postgres_port: int = int(get_required_env("POSTGRES_PORT"))
    postgres_db: str = get_required_env("POSTGRES_DB")
    postgres_user: str = get_required_env("POSTGRES_USER")
    postgres_password: str = get_required_env("POSTGRES_PASSWORD")