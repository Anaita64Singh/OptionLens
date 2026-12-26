
import pytest

from core.american_greeks import calculate_american_greeks


@pytest.fixture
def american_greeks():
    return calculate_american_greeks(
        S=100,
        K=100,
        T=1,
        r=0.05,
        sigma=0.20,
        q=0.02,
        steps=500
    )["greeks"]


def test_call_and_put_delta_signs(american_greeks):
    assert 0 < american_greeks["call_delta"] < 1
    assert -1 < american_greeks["put_delta"] < 0


def test_gamma_is_positive(american_greeks):
    assert american_greeks["call_gamma"] > 0
    assert american_greeks["put_gamma"] > 0


def test_vega_is_positive(american_greeks):
    assert american_greeks["call_vega"] > 0
    assert american_greeks["put_vega"] > 0


def test_rho_signs(american_greeks):
    assert american_greeks["call_rho"] > 0
    assert american_greeks["put_rho"] < 0


def test_invalid_steps():
    with pytest.raises(ValueError):
        calculate_american_greeks(
            S=100,
            K=100,
            T=1,
            r=0.05,
            sigma=0.20,
            q=0.02,
            steps=1
        )


def test_invalid_stock_price():
    with pytest.raises(ValueError):
        calculate_american_greeks(
            S=-100,
            K=100,
            T=1,
            r=0.05,
            sigma=0.20,
            q=0.02,
            steps=500
        )
