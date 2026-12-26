
import csv
from datetime import date
from pathlib import Path

from providers.base import MarketDataProvider
from market.config import get_market, get_instrument


class CSVMarketDataProvider(MarketDataProvider):

    def __init__(
        self,
        file_path: str,
        data_source: str,
        currency: str,
        data_type: str = "DEMO"
    ):
        self.file_path = Path(file_path)
        self.data_source = data_source
        self.currency = currency.upper()

        data_type = data_type.upper()

        if data_type not in ("DEMO", "HISTORICAL"):
            raise ValueError(
                "data_type must be DEMO or HISTORICAL."
            )

        self.data_type = data_type

    def fetch_historical_data(
        self,
        market,
        instrument,
        start_date,
        end_date
    ):
        market = market.upper()
        instrument = instrument.upper()

        market_config = get_market(market)

        if market_config is None:
            raise ValueError(f"Unsupported market: {market}")

        if get_instrument(market, instrument) is None:
            raise ValueError(
                f"{instrument} is not supported in {market}."
            )

        expected_currency = market_config["currency"]

        if self.currency != expected_currency:
            raise ValueError(
                f"Currency mismatch. {market} requires "
                f"{expected_currency}, not {self.currency}."
            )

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"CSV file not found: {self.file_path}"
            )

        if start_date > end_date:
            raise ValueError(
                "Start date cannot be after end date."
            )

        observations = []

        required_columns = {
            "market",
            "instrument",
            "currency",
            "observation_date",
            "open",
            "high",
            "low",
            "close",
            "volume"
        }

        with self.file_path.open(
            mode="r",
            newline="",
            encoding="utf-8-sig"
        ) as csv_file:

            reader = csv.DictReader(csv_file)

            if not reader.fieldnames:
                raise ValueError("CSV file is empty.")

            missing_columns = (
                required_columns - set(reader.fieldnames)
            )

            if missing_columns:
                raise ValueError(
                    f"Missing CSV columns: {sorted(missing_columns)}"
                )

            for row in reader:

                row_market = row["market"].strip().upper()
                row_instrument = row["instrument"].strip().upper()
                row_currency = row["currency"].strip().upper()

                if row_market != market:
                    raise ValueError(
                        f"CSV market mismatch: expected {market}, "
                        f"found {row_market}."
                    )

                if row_instrument != instrument:
                    raise ValueError(
                        f"CSV instrument mismatch: expected {instrument}, "
                        f"found {row_instrument}."
                    )

                if row_currency != expected_currency:
                    raise ValueError(
                        f"CSV currency mismatch: expected "
                        f"{expected_currency}, found {row_currency}."
                    )

                observation_date = date.fromisoformat(
                    row["observation_date"].strip()
                )

                if not start_date <= observation_date <= end_date:
                    continue

                open_price = float(row["open"])
                high_price = float(row["high"])
                low_price = float(row["low"])
                close_price = float(row["close"])
                volume = float(row["volume"])

                prices = [
                    open_price,
                    high_price,
                    low_price,
                    close_price
                ]

                if any(price <= 0 for price in prices):
                    raise ValueError("Prices must be positive.")

                if high_price < max(prices):
                    raise ValueError(
                        "High price is inconsistent with OHLC values."
                    )

                if low_price > min(prices):
                    raise ValueError(
                        "Low price is inconsistent with OHLC values."
                    )

                if volume < 0:
                    raise ValueError("Volume cannot be negative.")

                observations.append({
                    "observation_date": observation_date,
                    "open_price": open_price,
                    "high_price": high_price,
                    "low_price": low_price,
                    "close_price": close_price,
                    "volume": volume,
                    "data_source": self.data_source,
                    "data_type": self.data_type,
                    "currency": self.currency
                })

        observations.sort(
            key=lambda item: item["observation_date"]
        )

        return observations
