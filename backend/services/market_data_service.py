
from datetime import date
from sqlalchemy.orm import Session

from models.market_data import MarketData
from providers.base import MarketDataProvider


def fetch_and_store_market_data(
    db: Session,
    provider: MarketDataProvider,
    market: str,
    instrument: str,
    start_date: date,
    end_date: date
):
    market = market.upper()
    instrument = instrument.upper()

    observations = provider.fetch_historical_data(
        market=market,
        instrument=instrument,
        start_date=start_date,
        end_date=end_date
    )

    inserted_count = 0
    updated_count = 0
    skipped_count = 0

    try:
        for observation in observations:

            existing_record = (
                db.query(MarketData)
                .filter(
                    MarketData.market == market,
                    MarketData.instrument == instrument,
                    MarketData.observation_date
                    == observation["observation_date"]
                )
                .first()
            )

            if existing_record:

                # Never replace historical data with demo data.
                if (
                    existing_record.data_type == "HISTORICAL"
                    and observation["data_type"] == "DEMO"
                ):
                    skipped_count += 1
                    continue

                # Upgrade existing demo data to historical data.
                if (
                    existing_record.data_type == "DEMO"
                    and observation["data_type"] == "HISTORICAL"
                ):
                    for key, value in observation.items():
                        setattr(existing_record, key, value)

                    updated_count += 1
                    continue

                skipped_count += 1
                continue

            record = MarketData(
                market=market,
                instrument=instrument,
                observation_date=observation["observation_date"],
                open_price=observation["open_price"],
                high_price=observation["high_price"],
                low_price=observation["low_price"],
                close_price=observation["close_price"],
                volume=observation["volume"],
                data_source=observation["data_source"],
                data_type=observation["data_type"],
                currency=observation["currency"]
            )

            db.add(record)
            inserted_count += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "market": market,
        "instrument": instrument,
        "fetched": len(observations),
        "inserted": inserted_count,
        "updated": updated_count,
        "skipped": skipped_count
    }
