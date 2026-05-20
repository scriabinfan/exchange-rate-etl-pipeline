# src/transformer.py

import pandas as pd


class ExchangeRateTransformer:
    """Transforms raw exchange-rate API responses into tabular data."""

    def transform(self, raw_data: dict) -> pd.DataFrame:
        """Convert the raw API response into a structured pandas DataFrame."""
        base_currency = raw_data["base"]
        date = raw_data["date"]
        rates = raw_data["rates"]

        rows = []

        # Create one row for each target currency returned by the API.
        for target_currency, rate in rates.items():
            rows.append(
                {
                    "date": date,
                    "base_currency": base_currency,
                    "target_currency": target_currency,
                    "rate": rate,
                }
            )

        return pd.DataFrame(rows)