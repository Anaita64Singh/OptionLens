
from datetime import date
from pathlib import Path

import pytest

from providers.csv_provider import CSVMarketDataProvider


TEST_DATASET = Path(__file__).resolve().parents[1] / "datasets" / "test_nifty.csv"


def create_provider(
    currency="INR",
    data_type="DEMO"
):
    return CSVMarketDataProvider(
        file_path=str(TEST_DATASET),
        data_source="OptionLens Fabricated CSV Test Dataset",
        currency=currency,
        data_type=data_type
    )


def test_valid_nifty_dataset():
    provider = create_provider()

    observations = provider.fetch_historical_data(
        market="INDIA",
        instrument="NIFTY",
        start_date=date(2026, 12, 21),
        end_date=date(2026, 12, 24)
    )

    assert len(observations) == 4
    assert observations[0]["data_type"] == "DEMO"
    assert observations[0]["currency"] == "INR"
    assert observations[0]["data_source"] == (
        "OptionLens Fabricated CSV Test Dataset"
    )


def test_rejects_wrong_market():
    provider = create_provider(currency="USD")

    with pytest.raises(ValueError, match="CSV market mismatch"):
        provider.fetch_historical_data(
            market="US",
            instrument="SPX",
            start_date=date(2026, 12, 21),
            end_date=date(2026, 12, 24)
        )


def test_rejects_wrong_currency():
    provider = create_provider(currency="USD")

    with pytest.raises(ValueError, match="Currency mismatch"):
        provider.fetch_historical_data(
            market="INDIA",
            instrument="NIFTY",
            start_date=date(2026, 12, 21),
            end_date=date(2026, 12, 24)
        )


def test_rejects_invalid_data_type():
    with pytest.raises(ValueError, match="data_type"):
        CSVMarketDataProvider(
            file_path=str(TEST_DATASET),
            data_source="Test",
            currency="INR",
            data_type="LIVE"
        )


def test_rejects_wrong_instrument():
    provider = create_provider()

    with pytest.raises(ValueError, match="CSV instrument mismatch"):
        provider.fetch_historical_data(
            market="INDIA",
            instrument="BANKNIFTY",
            start_date=date(2026, 12, 21),
            end_date=date(2026, 12, 24)
        )
