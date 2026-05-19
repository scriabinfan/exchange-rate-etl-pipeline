# test/unit/test_transformer.py
import pandas as pd
from src.pipeline import ETLPipeline

class FakeExtractor:
    def extract(self):
        return {
            "amount": 1.0,
            "base": "EUR",
            "date": "2026-05-19",
            "rates": {
                "USD": 1.08,
            },
        }


class FakeTransformer:
    def transform(self, raw_data):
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
    def __init__(self):
        self.loaded_data = None

    def load(self, data):
        self.loaded_data = data

def test_pipeline_runs_full_etl_process():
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