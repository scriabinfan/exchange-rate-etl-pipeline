# src/extractor.py
import requests
from src.config import AppConfig

class ExchangeRateExtractor:
    def __init__(self, config: AppConfig):
        self.config = config

    def extract(self) -> dict:
        params = {"from": self.config.base_currency}

        response = requests.get(
            self.config.api_url,
            params=params,
            timeout=10
        )

        response.raise_for_status()
        return response.json()