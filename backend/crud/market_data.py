
from sqlalchemy.orm import Session

from models.market_data import MarketData
from schemas.market_data import MarketDataCreate


# Save a new market observation
def create_market_data(
    db: Session,
    data: MarketDataCreate
):
    market_observation = MarketData(
        market=data.market.upper(),
        instrument=data.instrument.upper(),
        observation_date=data.observation_date,
        open_price=data.open_price,
        high_price=data.high_price,
        low_price=data.low_price,
        close_price=data.close_price,
        volume=data.volume,
        data_source=data.data_source,
        data_type=data.data_type,
        currency=data.currency.upper()
    )

    db.add(market_observation)
    db.commit()
    db.refresh(market_observation)

    return market_observation


# Retrieve observations for a particular instrument
def get_market_data(
    db: Session,
    market: str,
    instrument: str,
    limit: int = 100
):
    return (
        db.query(MarketData)
        .filter(
            MarketData.market == market.upper(),
            MarketData.instrument == instrument.upper()
        )
        .order_by(MarketData.observation_date.desc())
        .limit(limit)
        .all()
    )


# Retrieve one specific observation by ID
def get_market_data_by_id(
    db: Session,
    record_id: int
):
    return (
        db.query(MarketData)
        .filter(MarketData.id == record_id)
        .first()
    )
