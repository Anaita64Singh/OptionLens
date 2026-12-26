
from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


# Data received when saving a market observation
class MarketDataCreate(BaseModel):

    market: str = Field(min_length=1, max_length=20)
    instrument: str = Field(min_length=1, max_length=30)

    observation_date: date

    open_price: Optional[float] = Field(default=None, gt=0)
    high_price: Optional[float] = Field(default=None, gt=0)
    low_price: Optional[float] = Field(default=None, gt=0)

    close_price: float = Field(gt=0)

    volume: Optional[float] = Field(default=None, ge=0)

    data_source: str = Field(min_length=1, max_length=100)

    data_type: Literal["HISTORICAL", "DEMO"]

    currency: str = Field(min_length=1, max_length=10)


# Data returned by the API
class MarketDataResponse(BaseModel):

    id: int

    market: str
    instrument: str

    observation_date: date

    open_price: Optional[float]
    high_price: Optional[float]
    low_price: Optional[float]

    close_price: float
    volume: Optional[float]

    data_source: str
    data_type: str
    currency: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
