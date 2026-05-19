# src/transformer.py
import pandas as pd

class ExchangeRateTransformer:
    def transform(self, raw_data: dict) -> pd.DataFrame:
        base_currency = raw_data["base"]
        date = raw_data["date"]
        rates = raw_data["rates"]

        rows = []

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