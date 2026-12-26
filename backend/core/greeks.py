
import math
from scipy.stats import norm


def calculate_greeks(S, K, T, r, sigma, q=0.0):
    """
    Calculate European option Greeks using
    the Black-Scholes-Merton model.

    S     = Current underlying asset price
    K     = Strike price
    T     = Time to expiry in years
    r     = Continuously compounded risk-free rate
    sigma = Annual volatility
    q     = Continuous dividend yield
    """

    if S <= 0 or K <= 0:
        raise ValueError("Stock price and strike price must be positive.")

    if T <= 0:
        raise ValueError("Time to expiry must be positive.")

    if sigma <= 0:
        raise ValueError("Volatility must be positive.")

    d1 = (
        math.log(S / K) +
        (r - q + sigma ** 2 / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    dividend_discount = math.exp(-q * T)
    risk_discount = math.exp(-r * T)

    call_delta = dividend_discount * norm.cdf(d1)
    put_delta = dividend_discount * (norm.cdf(d1) - 1)

    gamma = (
        dividend_discount * norm.pdf(d1)
        / (S * sigma * math.sqrt(T))
    )

    common_term = (
        -S * dividend_discount * norm.pdf(d1) * sigma
        / (2 * math.sqrt(T))
    )

    call_theta = (
        common_term
        - r * K * risk_discount * norm.cdf(d2)
        + q * S * dividend_discount * norm.cdf(d1)
    )

    put_theta = (
        common_term
        + r * K * risk_discount * norm.cdf(-d2)
        - q * S * dividend_discount * norm.cdf(-d1)
    )

    vega = (
        S * dividend_discount * norm.pdf(d1)
        * math.sqrt(T)
    )

    call_rho = K * T * risk_discount * norm.cdf(d2)
    put_rho = -K * T * risk_discount * norm.cdf(-d2)

    return {
        "call_delta": round(call_delta, 6),
        "put_delta": round(put_delta, 6),
        "gamma": round(gamma, 6),
        "call_theta": round(call_theta, 6),
        "put_theta": round(put_theta, 6),
        "vega": round(vega, 6),
        "call_rho": round(call_rho, 6),
        "put_rho": round(put_rho, 6)
    }
