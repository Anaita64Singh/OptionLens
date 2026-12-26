
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from schemas.market_data import (
    MarketDataCreate,
    MarketDataResponse
)
from crud.market_data import (
    create_market_data,
    get_market_data,
    get_market_data_by_id
)


router = APIRouter(
    prefix="/market-data",
    tags=["Market Data"]
)


# Save a market observation
@router.post(
    "/",
    response_model=MarketDataResponse,
    status_code=201
)
def add_market_data(
    data: MarketDataCreate,
    db: Session = Depends(get_db)
):
    try:
        return create_market_data(db, data)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An observation for this market, instrument and date already exists."
        )


# Retrieve one observation by ID
@router.get(
    "/record/{record_id}",
    response_model=MarketDataResponse
)
def read_market_data_by_id(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_market_data_by_id(db, record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Market data record not found."
        )

    return record


# Retrieve observations for an instrument
@router.get(
    "/{market}/{instrument}",
    response_model=list[MarketDataResponse]
)
def read_market_data(
    market: str,
    instrument: str,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    return get_market_data(
        db,
        market,
        instrument,
        limit
    )
