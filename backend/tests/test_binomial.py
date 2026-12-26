
import pytest

from core.binomial import calculate_american_option_price


def test_american_option_prices_are_positive():
    result = calculate_american_option_price(
        S=100, K=100, T=1,
        r=0.05, sigma=0.20, q=0.02,
        steps=200
    )

    assert result["call_price"] > 0
    assert result["put_price"] > 0


def test_american_put_is_at_least_intrinsic_value():
    result = calculate_american_option_price(
        S=100, K=110, T=1,
        r=0.05, sigma=0.20, q=0.02,
        steps=200
    )

    assert result["put_price"] >= 10


def test_american_call_without_dividends():
    result = calculate_american_option_price(
        S=100, K=100, T=1,
        r=0.05, sigma=0.20, q=0,
        steps=500
    )

    # With no dividends, early exercise of an ordinary
    # American call should not add value.
    assert result["call_price"] == pytest.approx(
        10.4506, abs=0.03
    )


def test_invalid_steps_are_rejected():
    with pytest.raises(ValueError, match="Steps"):
        calculate_american_option_price(
            S=100, K=100, T=1,
            r=0.05, sigma=0.20,
            steps=0
        )


def test_invalid_volatility_is_rejected():
    with pytest.raises(ValueError, match="Volatility"):
        calculate_american_option_price(
            S=100, K=100, T=1,
            r=0.05, sigma=0,
            steps=200
        )
