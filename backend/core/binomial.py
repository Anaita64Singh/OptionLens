
import math


def _calculate_american_prices_raw(
    S,
    K,
    T,
    r,
    sigma,
    q=0.0,
    steps=200
):
    """
    Internal CRR binomial calculation.
    Returns full-precision prices for numerical calculations.
    """

    if S <= 0 or K <= 0:
        raise ValueError(
            "Stock price and strike price must be positive."
        )

    if T <= 0:
        raise ValueError(
            "Time to expiry must be positive."
        )

    if sigma <= 0:
        raise ValueError(
            "Volatility must be positive."
        )

    if steps < 1:
        raise ValueError(
            "Steps must be at least 1."
        )

    dt = T / steps

    up = math.exp(sigma * math.sqrt(dt))
    down = 1 / up

    growth = math.exp((r - q) * dt)

    probability_up = (
        growth - down
    ) / (up - down)

    probability_down = 1 - probability_up

    if not 0 <= probability_up <= 1:
        raise ValueError(
            "Invalid risk-neutral probability. "
            "Increase the number of steps or review inputs."
        )

    discount = math.exp(-r * dt)

    stock_prices = [
        S * (up ** j) * (down ** (steps - j))
        for j in range(steps + 1)
    ]

    call_values = [
        max(price - K, 0)
        for price in stock_prices
    ]

    put_values = [
        max(K - price, 0)
        for price in stock_prices
    ]

    for i in range(steps - 1, -1, -1):

        for j in range(i + 1):

            stock_price = (
                S * (up ** j) * (down ** (i - j))
            )

            call_continuation = discount * (
                probability_up * call_values[j + 1]
                + probability_down * call_values[j]
            )

            put_continuation = discount * (
                probability_up * put_values[j + 1]
                + probability_down * put_values[j]
            )

            call_exercise = max(stock_price - K, 0)
            put_exercise = max(K - stock_price, 0)

            call_values[j] = max(
                call_exercise,
                call_continuation
            )

            put_values[j] = max(
                put_exercise,
                put_continuation
            )

    return {
        "call_price": call_values[0],
        "put_price": put_values[0]
    }


def calculate_american_option_price(
    S,
    K,
    T,
    r,
    sigma,
    q=0.0,
    steps=200
):
    """
    Public American option pricing function.
    Returns prices rounded to four decimal places.
    """

    result = _calculate_american_prices_raw(
        S=S,
        K=K,
        T=T,
        r=r,
        sigma=sigma,
        q=q,
        steps=steps
    )

    return {
        "call_price": round(result["call_price"], 4),
        "put_price": round(result["put_price"], 4),
        "steps": steps,
        "model": "CRR Binomial Tree"
    }
