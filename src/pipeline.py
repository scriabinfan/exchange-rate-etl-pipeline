# src/pipeline.py
from src.extractor import ExchangeRateExtractor
from src.transformer import ExchangeRateTransformer
from src.loader import PostgresLoader

class ETLPipeline:
    def __init__(
        self,
        extractor: ExchangeRateExtractor,
        transformer: ExchangeRateTransformer,
        loader: PostgresLoader,
    ):
        self.extractor = extractor
        self.transformer = transformer
        self.loader = loader

    def run(self):
        raw_data = self.extractor.extract()
        transformed_data = self.transformer.transform(raw_data)
        self.loader.load(transformed_data)

        return transformed_data