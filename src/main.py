# src/main.py
from src.config import AppConfig
from src.extractor import ExchangeRateExtractor
from src.transformer import ExchangeRateTransformer
from src.loader import PostgresLoader
from src.pipeline import ETLPipeline

def main():
    config = AppConfig() # if wanna change base_currency, defaults to config settings in .env.example file

    extractor = ExchangeRateExtractor(config)
    transformer = ExchangeRateTransformer()
    loader = PostgresLoader(config)

    pipeline = ETLPipeline(
        extractor=extractor,
        transformer=transformer,
        loader=loader,
    )

    pipeline.run()


if __name__ == "__main__":
    main()