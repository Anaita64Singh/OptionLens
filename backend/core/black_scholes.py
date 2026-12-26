
import math
from scipy.stats import norm


def calculate_option_price(S, K, T, r, sigma, q=0.0):
    """
    Calculate European call and put prices using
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
        (r - q + (sigma ** 2) / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    call_price = (
        S * math.exp(-q * T) * norm.cdf(d1)
        - K * math.exp(-r * T) * norm.cdf(d2)
    )

    put_price = (
        K * math.exp(-r * T) * norm.cdf(-d2)
        - S * math.exp(-q * T) * norm.cdf(-d1)
    )

    return {
        "d1": round(d1, 6),
        "d2": round(d2, 6),
        "call_price": round(call_price, 4),
        "put_price": round(put_price, 4)
    }
