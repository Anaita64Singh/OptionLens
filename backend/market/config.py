
MARKETS = {
    "INDIA": {
        "name": "India",
        "currency": "INR",
        "currency_symbol": "₹",
        "exchange": "NSE",
        "instruments": {
            "NIFTY": {
                "name": "NIFTY 50",
                "type": "INDEX",
                "exercise_style": "EUROPEAN",
                "default_dividend_yield": 0.015
            },
            "BANKNIFTY": {
                "name": "NIFTY Bank",
                "type": "INDEX",
                "exercise_style": "EUROPEAN",
                "default_dividend_yield": 0.01
            }
        }
    },

    "US": {
        "name": "United States",
        "currency": "USD",
        "currency_symbol": "$",
        "exchange": "US OPTIONS MARKETS",
        "instruments": {
            "SPX": {
                "name": "S&P 500 Index",
                "type": "INDEX",
                "exercise_style": "EUROPEAN",
                "default_dividend_yield": 0.015
            },
            "SPY": {
                "name": "SPDR S&P 500 ETF",
                "type": "ETF",
                "exercise_style": "AMERICAN",
                "default_dividend_yield": 0.012
            },
            "QQQ": {
                "name": "Invesco QQQ ETF",
                "type": "ETF",
                "exercise_style": "AMERICAN",
                "default_dividend_yield": 0.006
            }
        }
    }
}


def get_market(market_code):
    return MARKETS.get(market_code.upper())


def get_instrument(market_code, instrument_code):
    market = get_market(market_code)

    if market is None:
        return None

    return market["instruments"].get(instrument_code.upper())
