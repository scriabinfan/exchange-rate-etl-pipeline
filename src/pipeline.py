# src/pipeline.py

from src.extractor import ExchangeRateExtractor
from src.loader import PostgresLoader
from src.transformer import ExchangeRateTransformer


class ETLPipeline:
    """Coordinates the extract, transform, and load steps of the pipeline."""

    def __init__(
        self,
        extractor: ExchangeRateExtractor,
        transformer: ExchangeRateTransformer,
        loader: PostgresLoader,
    ):
        """Initialize the pipeline with extractor, transformer, and loader objects."""
        self.extractor = extractor
        self.transformer = transformer
        self.loader = loader

    def run(self):
        """Run the full ETL process and return the transformed data."""
        raw_data = self.extractor.extract()
        transformed_data = self.transformer.transform(raw_data)
        self.loader.load(transformed_data)

        return transformed_data