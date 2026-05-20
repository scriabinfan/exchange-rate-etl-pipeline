# src/extractor.py

import requests

from src.config import AppConfig


class ExchangeRateExtractor:
    """Extracts exchange-rate data from the configured API."""

    def __init__(self, config: AppConfig):
        """Initialize the extractor with application configuration."""
        self.config = config

    def extract(self) -> dict:
        """Fetch the latest exchange rates for the configured base currency."""
        params = {"from": self.config.base_currency}

        response = requests.get(
            self.config.api_url,
            params=params,
            timeout=10,
        )

        # Raise an error if the API request was not successful.
        response.raise_for_status()

        return response.json()