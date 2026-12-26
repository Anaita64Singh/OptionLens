import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
from services.quant_insights import generate_quant_insights

from core.black_scholes import calculate_option_price
from core.greeks import calculate_greeks
from core.binomial import calculate_american_option_price
from core.american_greeks import calculate_american_greeks

from market.config import MARKETS, get_market

from routers.market_data import router as market_data_router
from routers.market_data_import import router as market_data_import_router


app = FastAPI(
    title="OptionLens API",
    description="Multi-Market Options Analytics Platform",
    version="1.4.0"
)


# Register routers
app.include_router(market_data_router)
app.include_router(market_data_import_router)


# CORS configuration
origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173"
)

allowed_origins = [
    origin.strip()
    for origin in origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# European option calculation input model
class OptionInput(BaseModel):
    stock_price: float = Field(gt=0)
    strike_price: float = Field(gt=0)
    time_to_expiry: float = Field(gt=0)
    risk_free_rate: float
    volatility: float = Field(gt=0)
    dividend_yield: float = Field(default=0.0)


# American option calculation input model
class AmericanOptionInput(OptionInput):
    steps: int = Field(default=500, ge=2, le=2000)

class QuantInsightInput(AmericanOptionInput):
    exercise_style: Literal["EUROPEAN", "AMERICAN"] = "EUROPEAN"
    steps: int = Field(default=500, ge=2, le=1000)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to OptionLens API!",
        "status": "running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Get all supported markets
@app.get("/markets")
def get_markets():
    return MARKETS


# Get instruments for a specific market
@app.get("/markets/{market_code}/instruments")
def get_market_instruments(market_code: str):
    market = get_market(market_code)

    if market is None:
        raise HTTPException(
            status_code=404,
            detail="Market not found"
        )

    return {
        "market": market["name"],
        "currency": market["currency"],
        "currency_symbol": market["currency_symbol"],
        "instruments": market["instruments"]
    }


# Calculate European option prices using Black-Scholes-Merton
@app.post("/calculate")
def calculate_option(data: OptionInput):
    try:
        result = calculate_option_price(
            S=data.stock_price,
            K=data.strike_price,
            T=data.time_to_expiry,
            r=data.risk_free_rate,
            sigma=data.volatility,
            q=data.dividend_yield
        )

        return {
            "model": "Black-Scholes-Merton",
            "exercise_style": "EUROPEAN",
            "inputs": data.model_dump(),
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Calculate European option Greeks
@app.post("/greeks")
def get_greeks(data: OptionInput):
    try:
        result = calculate_greeks(
            S=data.stock_price,
            K=data.strike_price,
            T=data.time_to_expiry,
            r=data.risk_free_rate,
            sigma=data.volatility,
            q=data.dividend_yield
        )

        return {
            "exercise_style": "EUROPEAN",
            "greeks": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Calculate American option prices using CRR Binomial Tree
@app.post("/calculate-american")
def calculate_american_option(data: AmericanOptionInput):
    try:
        result = calculate_american_option_price(
            S=data.stock_price,
            K=data.strike_price,
            T=data.time_to_expiry,
            r=data.risk_free_rate,
            sigma=data.volatility,
            q=data.dividend_yield,
            steps=data.steps
        )

        return {
            "model": "CRR Binomial Tree",
            "exercise_style": "AMERICAN",
            "inputs": data.model_dump(),
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Calculate American option Greeks using CRR Binomial Tree
@app.post("/greeks-american")
def get_american_greeks(data: AmericanOptionInput):
    try:
        result = calculate_american_greeks(
            S=data.stock_price,
            K=data.strike_price,
            T=data.time_to_expiry,
            r=data.risk_free_rate,
            sigma=data.volatility,
            q=data.dividend_yield,
            steps=data.steps
        )

        return {
            "model": result["model"],
            "exercise_style": "AMERICAN",
            "inputs": data.model_dump(),
            "steps": result["steps"],
            "greeks": result["greeks"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

# Generate deterministic Quant Intelligence insights
@app.post("/quant-insights")
def get_quant_insights(data: QuantInsightInput):
    try:
        inputs = data.model_dump(exclude={"exercise_style", "steps"})

        if data.exercise_style == "EUROPEAN":
            pricing = calculate_option_price(
                S=data.stock_price,
                K=data.strike_price,
                T=data.time_to_expiry,
                r=data.risk_free_rate,
                sigma=data.volatility,
                q=data.dividend_yield
            )

            greeks = calculate_greeks(
                S=data.stock_price,
                K=data.strike_price,
                T=data.time_to_expiry,
                r=data.risk_free_rate,
                sigma=data.volatility,
                q=data.dividend_yield
            )

        else:
            pricing = calculate_american_option_price(
                S=data.stock_price,
                K=data.strike_price,
                T=data.time_to_expiry,
                r=data.risk_free_rate,
                sigma=data.volatility,
                q=data.dividend_yield,
                steps=data.steps
            )

            american_greeks_result = calculate_american_greeks(
                S=data.stock_price,
                K=data.strike_price,
                T=data.time_to_expiry,
                r=data.risk_free_rate,
                sigma=data.volatility,
                q=data.dividend_yield,
                steps=data.steps
            )

            greeks = american_greeks_result["greeks"]

        result = generate_quant_insights(
            inputs=inputs,
            pricing=pricing,
            greeks=greeks,
            exercise_style=data.exercise_style
        )

        return {
            "status": "success",
            "model": result["model_observation"],
            "exercise_style": result["exercise_style"],
            "inputs": inputs,
            "pricing": {
                "call_price": result["call_price"],
                "put_price": result["put_price"]
            },
            "insights": result["insights"],
            "disclaimer": result["disclaimer"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
