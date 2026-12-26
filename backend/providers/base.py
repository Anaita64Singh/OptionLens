
from abc import ABC, abstractmethod
from datetime import date
from typing import Dict, List, Any


class MarketDataProvider(ABC):
    """
    Common interface for all OptionLens market-data providers.

    Every provider must implement the fetch_historical_data method
    and return observations in the standardized OptionLens format.
    """

    @abstractmethod
    def fetch_historical_data(
        self,
        market: str,
        instrument: str,
        start_date: date,
        end_date: date
    ) -> List[Dict[str, Any]]:
        """
        Fetch historical market observations.

        Every returned observation must contain:

        observation_date
        open_price
        high_price
        low_price
        close_price
        volume
        data_source
        data_type
        currency
        """
        pass
