from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime,
    UniqueConstraint
)
from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from sqlalchemy.sql import func

from database import Base


class MarketData(Base):
    __tablename__ = "market_data"

    __table_args__ = (
        UniqueConstraint(
            "market",
            "instrument",
            "observation_date",
            name="uq_market_instrument_date"
        ),
    )
    id = Column(Integer, primary_key=True, index=True)

    market = Column(String(20), nullable=False, index=True)
    instrument = Column(String(30), nullable=False, index=True)

    observation_date = Column(Date, nullable=False, index=True)

    open_price = Column(Float, nullable=True)
    high_price = Column(Float, nullable=True)
    low_price = Column(Float, nullable=True)
    close_price = Column(Float, nullable=False)

    volume = Column(Float, nullable=True)

    data_source = Column(String(100), nullable=False)
    data_type = Column(String(20), nullable=False)
    # Examples: HISTORICAL, DEMO

    currency = Column(String(10), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
