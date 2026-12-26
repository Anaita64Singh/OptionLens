
from datetime import date

from database import SessionLocal
from market.config import get_market, get_instrument
from providers.csv_provider import CSVMarketDataProvider
from services.market_data_service import fetch_and_store_market_data


def import_csv_dataset(
    file_path: str,
    market: str,
    instrument: str,
    currency: str,
    start_date: date,
    end_date: date
):
    market = market.upper()
    instrument = instrument.upper()
    currency = currency.upper()

    # Validate market.
    market_config = get_market(market)

    if market_config is None:
        raise ValueError(f"Unsupported market: {market}")

    # Validate instrument.
    instrument_config = get_instrument(market, instrument)

    if instrument_config is None:
        raise ValueError(
            f"{instrument} is not supported in {market}."
        )

    # Validate currency against market configuration.
    expected_currency = market_config["currency"]

    if currency != expected_currency:
        raise ValueError(
            f"Currency mismatch. {market} requires "
            f"{expected_currency}, not {currency}."
        )

    if start_date > end_date:
        raise ValueError(
            "Start date cannot be after end date."
        )

    provider = CSVMarketDataProvider(
        file_path=file_path,
        data_source="OptionLens Fabricated CSV Test Dataset",
        currency=currency,
        data_type="DEMO"
    )
    db = SessionLocal()

    try:
        result = fetch_and_store_market_data(
            db=db,
            provider=provider,
            market=market,
            instrument=instrument,
            start_date=start_date,
            end_date=end_date
        )

        print("\nCSV IMPORT COMPLETED")
        print("--------------------")

        for key, value in result.items():
            print(f"{key}: {value}")

    finally:
        db.close()


if __name__ == "__main__":

    import_csv_dataset(
        file_path="datasets/test_nifty.csv",
        market="INDIA",
        instrument="NIFty",
        currency="INR",
        start_date=date(2026, 12, 21),
        end_date=date(2026, 12, 24)
    )
