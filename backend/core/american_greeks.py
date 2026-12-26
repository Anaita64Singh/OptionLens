
import math

from core.binomial import _calculate_american_prices_raw


def _calculate_tree_with_first_layers(S, K, T, r, sigma, q, steps):
    """
    Calculate American option prices and retain the first
    two tree layers for Delta and Gamma calculations.
    """

    if S <= 0 or K <= 0:
        raise ValueError("Stock price and strike price must be positive.")

    if T <= 0:
        raise ValueError("Time to expiry must be positive.")

    if sigma <= 0:
        raise ValueError("Volatility must be positive.")

    if steps < 2:
        raise ValueError("At least 2 steps are required for American Greeks.")

    dt = T / steps

    up = math.exp(sigma * math.sqrt(dt))
    down = 1 / up

    growth = math.exp((r - q) * dt)

    probability_up = (growth - down) / (up - down)
    probability_down = 1 - probability_up

    if not 0 <= probability_up <= 1:
        raise ValueError(
            "Invalid risk-neutral probability. "
            "Review the inputs or increase the number of steps."
        )

    discount = math.exp(-r * dt)

    stock_prices = [
        S * (up ** j) * (down ** (steps - j))
        for j in range(steps + 1)
    ]

    call_values = [max(price - K, 0) for price in stock_prices]
    put_values = [max(K - price, 0) for price in stock_prices]

    layer_one = None
    layer_two = None

    for i in range(steps - 1, -1, -1):

        for j in range(i + 1):

            stock_price = S * (up ** j) * (down ** (i - j))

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

            call_values[j] = max(call_exercise, call_continuation)
            put_values[j] = max(put_exercise, put_continuation)

        if i == 2:
            layer_two = (
                call_values[:3].copy(),
                put_values[:3].copy()
            )

        if i == 1:
            layer_one = (
                call_values[:2].copy(),
                put_values[:2].copy()
            )

    if layer_one is None or layer_two is None:
        raise ValueError("Unable to calculate the required tree layers.")

    return {
        "call_price": call_values[0],
        "put_price": put_values[0],
        "layer_one": layer_one,
        "layer_two": layer_two,
        "up": up,
        "down": down
    }


def calculate_american_greeks(
    S,
    K,
    T,
    r,
    sigma,
    q=0.0,
    steps=500
):
    """
    Calculate American option Greeks using the CRR binomial model.

    Delta and Gamma:
        Calculated from the first two binomial tree layers.

    Vega:
        Numerical sensitivity per 1 percentage-point change.

    Theta:
        Numerical sensitivity per calendar day.

    Rho:
        Numerical sensitivity per 1 percentage-point change.
    """

    base = _calculate_tree_with_first_layers(
        S, K, T, r, sigma, q, steps
    )

    h_sigma = min(0.001, sigma / 2)
    h_r = 0.0001
    h_t = min(1 / 365, T / 2)

    # Volatility sensitivity
    vol_up = _calculate_american_prices_raw(
        S, K, T, r, sigma + h_sigma, q, steps
    )

    vol_down = _calculate_american_prices_raw(
        S, K, T, r, sigma - h_sigma, q, steps
    )

    # Interest rate sensitivity
    rate_up = _calculate_american_prices_raw(
        S, K, T, r + h_r, sigma, q, steps
    )

    rate_down = _calculate_american_prices_raw(
        S, K, T, r - h_r, sigma, q, steps
    )

    # Time sensitivity
    time_less = _calculate_american_prices_raw(
        S, K, T - h_t, r, sigma, q, steps
    )

    up = base["up"]
    down = base["down"]

    stock_up = S * up
    stock_down = S * down

    stock_up_up = S * up * up
    stock_up_down = S * up * down
    stock_down_down = S * down * down

    greeks = {}

    for option_type in ("call", "put"):

        key = f"{option_type}_price"

        layer_one = base["layer_one"]
        layer_two = base["layer_two"]

        values_one = (
            layer_one[0] if option_type == "call" else layer_one[1]
        )

        values_two = (
            layer_two[0] if option_type == "call" else layer_two[1]
        )

        # Delta from the first tree layer.
        # Index 0 represents the down node.
        # Index 1 represents the up node.
        delta = (
            values_one[1] - values_one[0]
        ) / (stock_up - stock_down)

        # Delta at the upper node.
        delta_up = (
            values_two[2] - values_two[1]
        ) / (stock_up_up - stock_up_down)

        # Delta at the lower node.
        delta_down = (
            values_two[1] - values_two[0]
        ) / (stock_up_down - stock_down_down)

        # Gamma from the difference between upper and lower Deltas.
        gamma = (
            delta_up - delta_down
        ) / ((stock_up_up - stock_down_down) / 2)

        # Vega per 1 percentage-point volatility change.
        vega = (
            vol_up[key] - vol_down[key]
        ) / (2 * h_sigma) / 100

        # Theta per calendar day.
        theta = (
            time_less[key] - base[key]
        ) / h_t / 365

        # Rho per 1 percentage-point interest rate change.
        rho = (
            rate_up[key] - rate_down[key]
        ) / (2 * h_r) / 100

        greeks[f"{option_type}_delta"] = round(delta, 6)
        greeks[f"{option_type}_gamma"] = round(gamma, 6)
        greeks[f"{option_type}_theta"] = round(theta, 6)
        greeks[f"{option_type}_vega"] = round(vega, 6)
        greeks[f"{option_type}_rho"] = round(rho, 6)

    return {
        "model": "CRR Binomial Tree - Numerical Greeks",
        "steps": steps,
        "greeks": greeks
    }
