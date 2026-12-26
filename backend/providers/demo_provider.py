
from datetime import date, timedelta
from typing import Dict, List, Any

from providers.base import MarketDataProvider


class DemoMarketDataProvider(MarketDataProvider):
    """
    Generates illustrative market observations for development.

    IMPORTANT:
    These values are fabricated and are not real market prices.
    """

    INSTRUMENT_CONFIG = {
        "INDIA": {
            "NIFTY": {"base_price": 26000, "currency": "INR"},
            "BANKNIFTY": {"base_price": 59000, "currency": "INR"}
        },
        "US": {
            "SPX": {"base_price": 6900, "currency": "USD"},
            "SPY": {"base_price": 690, "currency": "USD"},
            "QQQ": {"base_price": 620, "currency": "USD"}
        }
    }

    def fetch_historical_data(
        self,
        market: str,
        instrument: str,
        start_date: date,
        end_date: date
    ) -> List[Dict[str, Any]]:

        market = market.upper()
        instrument = instrument.upper()

        if market not in self.INSTRUMENT_CONFIG:
            raise ValueError("Unsupported market.")

        if instrument not in self.INSTRUMENT_CONFIG[market]:
            raise ValueError("Unsupported instrument.")

        if start_date > end_date:
            raise ValueError("Start date cannot be after end date.")

        config = self.INSTRUMENT_CONFIG[market][instrument]

        base_price = config["base_price"]
        currency = config["currency"]

        observations = []
        current_date = start_date
        day_number = 0

        while current_date <= end_date:

            # Skip weekends.
            if current_date.weekday() < 5:

                # Deterministic illustrative price movement.
                movement = (
                    ((day_number % 7) - 3) * 0.002
                )

                close_price = round(
                    base_price * (1 + movement), 2
                )

                open_price = round(
                    close_price * 0.998, 2
                )

                high_price = round(
                    close_price * 1.005, 2
                )

                low_price = round(
                    close_price * 0.995, 2
                )

                observations.append({
                    "observation_date": current_date,
                    "open_price": open_price,
                    "high_price": high_price,
                    "low_price": low_price,
                    "close_price": close_price,
                    "volume": 1000000,
                    "data_source": "OptionLens Demo Provider",
                    "data_type": "DEMO",
                    "currency": currency
                })

            current_date += timedelta(days=1)
            day_number += 1

        return observations
