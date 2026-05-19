# test/unit/test_transformer.py
from src.transformer import ExchangeRateTransformer


def test_transform_exchange_rates_returns_expected_rows():
    raw_data = {
        "amount": 1.0,
        "base": "EUR",
        "date": "2026-05-19",
        "rates": {
            "USD": 1.08,
            "CZK": 24.70,
        },
    }

    transformer = ExchangeRateTransformer()
    df = transformer.transform(raw_data)

    assert len(df) == 2


def test_transform_exchange_rates_returns_expected_columns():
    raw_data = {
        "amount": 1.0,
        "base": "EUR",
        "date": "2026-05-19",
        "rates": {
            "USD": 1.08,
            "CZK": 24.70,
        },
    }

    transformer = ExchangeRateTransformer()
    df = transformer.transform(raw_data)

    expected_columns = [
        "date",
        "base_currency",
        "target_currency",
        "rate",
    ]

    assert list(df.columns) == expected_columns