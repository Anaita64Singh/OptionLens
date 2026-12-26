
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from market.config import get_instrument
from providers.demo_provider import DemoMarketDataProvider
from services.market_data_service import fetch_and_store_market_data


router = APIRouter(
    prefix="/market-data",
    tags=["Market Data Import"]
)


@router.post("/import")
def import_market_data(
    market: str = Query(...),
    instrument: str = Query(...),
    start_date: date = Query(...),
    end_date: date = Query(...),
    db: Session = Depends(get_db)
):

    market = market.upper()
    instrument = instrument.upper()

    # Validate the requested market and instrument.
    instrument_config = get_instrument(market, instrument)

    if instrument_config is None:
        raise HTTPException(
            status_code=404,
            detail="Unsupported market or instrument."
        )

    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date."
        )

    # Initialize the demonstration provider.
    provider = DemoMarketDataProvider()

    try:
        result = fetch_and_store_market_data(
            db=db,
            provider=provider,
            market=market,
            instrument=instrument,
            start_date=start_date,
            end_date=end_date
        )

        return {
            "message": "Market data import completed successfully.",
            "provider": "OptionLens Demo Provider",
            "data_type": "DEMO",
            "result": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Market data import failed: {str(error)}"
        )
