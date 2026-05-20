# tests/unit/test_pipeline.py

import pandas as pd

from src.pipeline import ETLPipeline


class FakeExtractor:
    """Fake extractor used to test the pipeline without calling the real API."""

    def extract(self):
        """Return a small sample API-like response."""
        return {
            "amount": 1.0,
            "base": "EUR",
            "date": "2026-05-19",
            "rates": {
                "USD": 1.08,
            },
        }


class FakeTransformer:
    """Fake transformer used to control the output passed through the pipeline."""

    def transform(self, raw_data):
        """Convert the sample raw data into a one-row DataFrame."""
        return pd.DataFrame(
            [
                {
                    "date": raw_data["date"],
                    "base_currency": raw_data["base"],
                    "target_currency": "USD",
                    "rate": raw_data["rates"]["USD"],
                }
            ]
        )


class FakeLoader:
    """Fake loader used to verify that transformed data reaches the loading step."""

    def __init__(self):
        """Store loaded data in memory for the test."""
        self.loaded_data = None

    def load(self, data):
        """Capture the data that would normally be loaded into PostgreSQL."""
        self.loaded_data = data


def test_pipeline_runs_full_etl_process():
    """Test that the pipeline runs extract, transform, and load in sequence."""
    extractor = FakeExtractor()
    transformer = FakeTransformer()
    loader = FakeLoader()

    pipeline = ETLPipeline(
        extractor=extractor,
        transformer=transformer,
        loader=loader,
    )

    result = pipeline.run()

    assert len(result) == 1
    assert loader.loaded_data is not None
    assert result.loc[0, "target_currency"] == "USD"