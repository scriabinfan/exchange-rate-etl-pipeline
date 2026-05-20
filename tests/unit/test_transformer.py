# tests/unit/test_transformer.py

from src.transformer import ExchangeRateTransformer


def test_transform_exchange_rates_returns_expected_rows():
    """Test that each target currency becomes one row in the output DataFrame."""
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
    """Test that the transformed DataFrame has the expected column structure."""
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

def test_transform_exchange_rates_maps_values_correctly():
    """Test that currency values are mapped correctly from the raw API response."""
    raw_data = {
        "amount": 1.0,
        "base": "EUR",
        "date": "2026-05-19",
        "rates": {
            "USD": 1.08,
        },
    }

    transformer = ExchangeRateTransformer()
    df = transformer.transform(raw_data)

    assert df.loc[0, "date"] == "2026-05-19"
    assert df.loc[0, "base_currency"] == "EUR"
    assert df.loc[0, "target_currency"] == "USD"
    assert df.loc[0, "rate"] == 1.08