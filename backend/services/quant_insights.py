
import math


def _get_number(data, *keys):
    """Return the first available finite numeric value."""
    for key in keys:
        value = data.get(key)

        if isinstance(value, (int, float)) and math.isfinite(value):
            return float(value)

    return None


def _format(value, decimals=4):
    """Format a numeric value safely."""
    if value is None:
        return "Not available"

    return f"{value:.{decimals}f}"


def _add_cross_greek_diagnostic(
    insights,
    title,
    first_name,
    first_value,
    second_name,
    second_value,
    theoretical_difference=None,
    tolerance=0.00001,
):
    """Compare two Greeks and report their numerical relationship."""

    if first_value is None or second_value is None:
        return

    observed_difference = first_value - second_value

    if theoretical_difference is not None:
        residual = observed_difference - theoretical_difference

        status = (
            "within tolerance"
            if abs(residual) <= tolerance
            else "outside tolerance"
        )

        observation = (
            f"{first_name} is {_format(first_value, 6)} and "
            f"{second_name} is {_format(second_value, 6)}. "
            f"The observed difference is "
            f"{_format(observed_difference, 6)}, compared with "
            f"the theoretical difference of "
            f"{_format(theoretical_difference, 6)}. "
            f"The residual is {_format(residual, 6)}, "
            f"which is {status} of {tolerance}."
        )
    else:
        observation = (
            f"{first_name} is {_format(first_value, 6)} and "
            f"{second_name} is {_format(second_value, 6)}. "
            f"The observed difference is "
            f"{_format(observed_difference, 6)}. "
            "This is a numerical comparison of the two "
            "option sensitivities, not an assumed equality."
        )

    insights.append({
        "category": "Cross-Greek Diagnostics",
        "title": title,
        "observation": observation
    })


def generate_quant_insights(
    inputs: dict,
    pricing: dict,
    greeks: dict,
    exercise_style: str,
):
    """
    Generate deterministic observations from verified
    OptionLens pricing and Greeks calculations.

    Normalised units:
    - Theta: price change per calendar day
    - Vega: price change per 1 percentage-point
      change in annual volatility
    """

    insights = []

    stock_price = inputs["stock_price"]
    strike_price = inputs["strike_price"]
    time_to_expiry = inputs["time_to_expiry"]
    volatility = inputs["volatility"]

    is_american = exercise_style.upper() == "AMERICAN"

    # 1. Extract Delta
    call_delta = _get_number(greeks, "call_delta")
    put_delta = _get_number(greeks, "put_delta")

    # 2. Extract Gamma
    call_gamma = _get_number(greeks, "call_gamma", "gamma")
    put_gamma = _get_number(greeks, "put_gamma", "gamma")

    # 3. Extract Vega
    raw_call_vega = _get_number(greeks, "call_vega", "vega")
    raw_put_vega = _get_number(greeks, "put_vega", "vega")

    if is_american:
        call_vega = raw_call_vega
        put_vega = raw_put_vega
    else:
        call_vega = (
            raw_call_vega / 100
            if raw_call_vega is not None else None
        )
        put_vega = (
            raw_put_vega / 100
            if raw_put_vega is not None else None
        )

    # 4. Extract Theta
    call_theta = _get_number(greeks, "call_theta")
    put_theta = _get_number(greeks, "put_theta")

    if not is_american:
        call_theta = (
            call_theta / 365
            if call_theta is not None else None
        )
        put_theta = (
            put_theta / 365
            if put_theta is not None else None
        )

    # 5. Moneyness analysis
    if stock_price > strike_price:
        call_moneyness = "in-the-money"
        put_moneyness = "out-of-the-money"
        price_position = "above"
    elif stock_price < strike_price:
        call_moneyness = "out-of-the-money"
        put_moneyness = "in-the-money"
        price_position = "below"
    else:
        call_moneyness = "at-the-money"
        put_moneyness = "at-the-money"
        price_position = "equal to"

    insights.append({
        "category": "Moneyness",
        "title": "Underlying price and strike relationship",
        "observation": (
            f"The underlying price ({stock_price}) is "
            f"{price_position} the strike price ({strike_price}). "
            f"The call is {call_moneyness}, while the put is "
            f"{put_moneyness}."
        )
    })

    # 6. Moneyness distance
    moneyness_distance = (
        (stock_price - strike_price) / strike_price
    ) * 100

    distance_direction = (
        "above"
        if moneyness_distance > 0
        else "below"
        if moneyness_distance < 0
        else "equal to"
    )

    insights.append({
        "category": "Moneyness",
        "title": "Percentage distance from strike",
        "observation": (
            f"The underlying price is "
            f"{abs(moneyness_distance):.2f}% "
            f"{distance_direction} the strike price. "
            "This quantifies the current moneyness position."
        )
    })

    # 7. Time to expiry and expiry classification
    days_to_expiry = time_to_expiry * 365

    if days_to_expiry <= 30:
        expiry_category = "Short-dated"
    elif days_to_expiry <= 180:
        expiry_category = "Medium-dated"
    else:
        expiry_category = "Longer-dated"

    insights.append({
        "category": "Time Sensitivity",
        "title": "Expiry horizon classification",
        "observation": (
            f"The option has approximately "
            f"{days_to_expiry:.1f} calendar days remaining. "
            f"It is classified as {expiry_category.lower()} "
            "under the engine's expiry classification thresholds."
        )
    })

    # 8. European put-call parity diagnostic
    if not is_american:
        risk_free_rate = inputs["risk_free_rate"]
        dividend_yield = inputs.get("dividend_yield", 0.0)

        expected_difference = (
            stock_price * math.exp(
                -dividend_yield * time_to_expiry
            )
            - strike_price * math.exp(
                -risk_free_rate * time_to_expiry
            )
        )

        actual_difference = (
            pricing["call_price"] - pricing["put_price"]
        )

        parity_residual = (
            actual_difference - expected_difference
        )

        tolerance = 0.01

        parity_status = (
            "within the diagnostic tolerance"
            if abs(parity_residual) <= tolerance
            else "outside the diagnostic tolerance"
        )

        insights.append({
            "category": "Model Diagnostics",
            "title": "European put-call parity",
            "observation": (
                f"The calculated call-put price difference is "
                f"{actual_difference:.6f}, while the theoretical "
                f"put-call parity difference is "
                f"{expected_difference:.6f}. The residual is "
                f"{parity_residual:.6f}, which is "
                f"{parity_status} of {tolerance:.2f}. "
                "This is a numerical consistency check, not "
                "a guarantee of market pricing accuracy."
            )
        })

    # 9. Cross-Greek diagnostics
    if is_american:
        # American Greeks are independently calculated numerically.
        _add_cross_greek_diagnostic(
            insights,
            "Call-put Delta comparison",
            "Call Delta",
            call_delta,
            "Put Delta",
            put_delta
        )

        _add_cross_greek_diagnostic(
            insights,
            "Call-put Gamma comparison",
            "Call Gamma",
            call_gamma,
            "Put Gamma",
            put_gamma
        )

        _add_cross_greek_diagnostic(
            insights,
            "Call-put Vega comparison",
            "Call Vega",
            call_vega,
            "Put Vega",
            put_vega
        )

    else:
        # European BSM mathematical relationships.
        dividend_yield = inputs.get("dividend_yield", 0.0)

        theoretical_delta_difference = math.exp(
            -dividend_yield * time_to_expiry
        )

        _add_cross_greek_diagnostic(
            insights,
            "European Delta relationship",
            "Call Delta",
            call_delta,
            "Put Delta",
            put_delta,
            theoretical_difference=theoretical_delta_difference
        )

        _add_cross_greek_diagnostic(
            insights,
            "European Gamma consistency",
            "Call Gamma",
            call_gamma,
            "Put Gamma",
            put_gamma,
            theoretical_difference=0.0
        )

        _add_cross_greek_diagnostic(
            insights,
            "European Vega consistency",
            "Call Vega",
            call_vega,
            "Put Vega",
            put_vega,
            theoretical_difference=0.0
        )

    # 10. Volatility analysis
    insights.append({
        "category": "Volatility",
        "title": "Volatility assumption",
        "observation": (
            f"The assumed annual volatility is "
            f"{volatility * 100:.2f}%. This is a model input, "
            "not necessarily an observed or implied market "
            "volatility. Its effect can be examined through "
            "the Volatility Playground."
        )
    })

    # 11. Delta interpretation
    if call_delta is not None:
        insights.append({
            "category": "Directional Sensitivity",
            "title": "Call Delta",
            "observation": (
                f"Call Delta is {_format(call_delta)}. "
                "It estimates the change in theoretical call "
                "value for a one-unit change in the underlying "
                "price, with other inputs held constant."
            )
        })

    if put_delta is not None:
        insights.append({
            "category": "Directional Sensitivity",
            "title": "Put Delta",
            "observation": (
                f"Put Delta is {_format(put_delta)}. "
                "It estimates the change in theoretical put "
                "value for a one-unit change in the underlying "
                "price, with other inputs held constant."
            )
        })

    # 12. Gamma interpretation
    if call_gamma is not None:
        insights.append({
            "category": "Convexity",
            "title": "Call Gamma",
            "observation": (
                f"Call Gamma is {_format(call_gamma, 6)}. "
                "It measures the rate at which call Delta "
                "changes as the underlying price moves."
            )
        })

    if put_gamma is not None:
        insights.append({
            "category": "Convexity",
            "title": "Put Gamma",
            "observation": (
                f"Put Gamma is {_format(put_gamma, 6)}. "
                "It measures the rate at which put Delta "
                "changes as the underlying price moves."
            )
        })

    # 13. Vega interpretation
    if call_vega is not None:
        insights.append({
            "category": "Volatility Sensitivity",
            "title": "Call Vega",
            "observation": (
                f"Call Vega is {_format(call_vega, 6)} per "
                "1 percentage-point change in volatility. "
                "It estimates the corresponding change in "
                "theoretical call value."
            )
        })

    if put_vega is not None:
        insights.append({
            "category": "Volatility Sensitivity",
            "title": "Put Vega",
            "observation": (
                f"Put Vega is {_format(put_vega, 6)} per "
                "1 percentage-point change in volatility. "
                "It estimates the corresponding change in "
                "theoretical put value."
            )
        })

    # 14. Theta interpretation
    if call_theta is not None:
        insights.append({
            "category": "Time Decay",
            "title": "Call Theta",
            "observation": (
                f"Call Theta is {_format(call_theta, 6)} "
                "per calendar day. It estimates the change "
                "in theoretical call value as time passes, "
                "with other inputs held constant."
            )
        })

    if put_theta is not None:
        insights.append({
            "category": "Time Decay",
            "title": "Put Theta",
            "observation": (
                f"Put Theta is {_format(put_theta, 6)} "
                "per calendar day. It estimates the change "
                "in theoretical put value as time passes, "
                "with other inputs held constant."
            )
        })

    return {
        "exercise_style": exercise_style.upper(),
        "model_observation": (
            "CRR Binomial Tree"
            if is_american
            else "Black-Scholes-Merton"
        ),
        "call_price": pricing["call_price"],
        "put_price": pricing["put_price"],
        "insights": insights,
        "disclaimer": (
            "Educational quantitative analysis only. "
            "Not a trading signal or investment recommendation. "
            "Results depend on the model and supplied assumptions."
        )
    }
