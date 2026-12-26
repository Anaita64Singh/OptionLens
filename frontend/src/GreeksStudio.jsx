
import { useState, useEffect } from 'react';
import {
  calculateGreeks,
  calculateAmericanGreeks,
  getMarketInstruments,
} from './api';

import {
  Activity,
  TrendingUp,
  Clock,
  Gauge,
  Percent,
  RefreshCw,
} from 'lucide-react';

function GreeksStudio({ marketCode, instrumentCode }) {
  const [inputs, setInputs] = useState({
    stock_price: 100,
    strike_price: 100,
    time_to_expiry: 1,
    risk_free_rate: 5,
    volatility: 20,
  });

  const [instrument, setInstrument] = useState(null);
  const [marketDetails, setMarketDetails] = useState(null);
  const [loadingConfig, setLoadingConfig] = useState(false);

  const [greeks, setGreeks] = useState(null);
  const [modelName, setModelName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Load selected market and instrument configuration.
  useEffect(() => {
    const fetchConfiguration = async () => {
      if (!marketCode || !instrumentCode) return;

      setLoadingConfig(true);
      setError('');
      setGreeks(null);
      setModelName('');
      setInstrument(null);
      setMarketDetails(null);

      try {
        const data = await getMarketInstruments(marketCode);
        const selected = data.instruments[instrumentCode];

        if (!selected) {
          throw new Error('Selected instrument was not found.');
        }

        setMarketDetails({
          name: data.market,
          currency: data.currency,
          currencySymbol: data.currency_symbol,
        });

        setInstrument(selected);
      } catch (err) {
        setInstrument(null);
        setMarketDetails(null);

        setError(
          err.response?.data?.detail ||
          err.message ||
          'Unable to load instrument configuration.'
        );
      } finally {
        setLoadingConfig(false);
      }
    };

    fetchConfiguration();
  }, [marketCode, instrumentCode]);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setInputs((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleCalculate = async (event) => {
    event.preventDefault();

    if (!instrument || !marketDetails) {
      setError('Instrument configuration is not available.');
      return;
    }

    setLoading(true);
    setError('');
    setGreeks(null);

    try {
      const payload = {
        stock_price: Number(inputs.stock_price),
        strike_price: Number(inputs.strike_price),
        time_to_expiry: Number(inputs.time_to_expiry),
        risk_free_rate: Number(inputs.risk_free_rate) / 100,
        volatility: Number(inputs.volatility) / 100,
        dividend_yield: instrument.default_dividend_yield,
      };

      let data;

      if (instrument.exercise_style === 'AMERICAN') {
        data = await calculateAmericanGreeks({
          ...payload,
          steps: 500,
        });
      } else {
        data = await calculateGreeks(payload);
      }

      setGreeks(data.greeks);
      setModelName(data.model || (
        instrument.exercise_style === 'AMERICAN'
          ? 'CRR Binomial Tree - Numerical Greeks'
          : 'Black-Scholes-Merton'
      ));
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to calculate Greeks. Check your backend connection.'
      );
    } finally {
      setLoading(false);
    }
  };

  const currencySymbol = marketDetails?.currencySymbol || '';
  const isAmerican = instrument?.exercise_style === 'AMERICAN';

  // Normalise values for display.
  // European API: annual Theta, raw-unit Vega and Rho.
  // American API: daily Theta, percentage-point Vega and Rho.
  const greekCards = greeks
    ? [
        {
          name: 'Delta',
          symbol: 'Δ',
          icon: TrendingUp,
          description: 'Sensitivity to underlying price movement.',
          call: greeks.call_delta,
          put: greeks.put_delta,
          unit: 'Per 1 currency-unit move',
          color: 'violet',
        },
        {
          name: 'Gamma',
          symbol: 'Γ',
          icon: Activity,
          description: 'Rate of change of Delta.',
          call: isAmerican ? greeks.call_gamma : greeks.gamma,
          put: isAmerican ? greeks.put_gamma : greeks.gamma,
          unit: 'Per currency-unit²',
          color: 'mint',
        },
        {
          name: 'Theta',
          symbol: 'Θ',
          icon: Clock,
          description: 'Sensitivity to the passage of time.',
          call: isAmerican
            ? greeks.call_theta
            : greeks.call_theta / 365,
          put: isAmerican
            ? greeks.put_theta
            : greeks.put_theta / 365,
          unit: 'Per calendar day',
          color: 'orange',
        },
        {
          name: 'Vega',
          symbol: 'ν',
          icon: Gauge,
          description: 'Sensitivity to implied volatility.',
          call: isAmerican
            ? greeks.call_vega
            : greeks.vega / 100,
          put: isAmerican
            ? greeks.put_vega
            : greeks.vega / 100,
          unit: 'Per 1 percentage-point volatility change',
          color: 'violet',
        },
        {
          name: 'Rho',
          symbol: 'ρ',
          icon: Percent,
          description: 'Sensitivity to interest-rate changes.',
          call: isAmerican
            ? greeks.call_rho
            : greeks.call_rho / 100,
          put: isAmerican
            ? greeks.put_rho
            : greeks.put_rho / 100,
          unit: 'Per 1 percentage-point rate change',
          color: 'mint',
        },
      ]
    : [];

  return (
    <section className="greeks-page">

      {/* PAGE HEADING */}
      <div className="pricing-heading">
        <div className="eyebrow">OPTIONS SENSITIVITY ANALYSIS</div>
        <h1>Greeks Studio</h1>
        <p>
          Understand how different market variables influence option prices.
          Explore the five key risk sensitivities.
        </p>
      </div>

      {/* SELECTED INSTRUMENT */}
      <div className="selected-instrument">
        <div>
          <span className="instrument-label">SELECTED MARKET</span>
          <h3>{marketDetails?.name || marketCode}</h3>
        </div>

        <div>
          <span className="instrument-label">INSTRUMENT</span>
          <h3>{instrumentCode || 'Loading...'}</h3>
        </div>

        <div>
          <span className="instrument-label">CURRENCY</span>
          <h3>
            {marketDetails
              ? `${marketDetails.currencySymbol} ${marketDetails.currency}`
              : 'Loading...'}
          </h3>
        </div>

        <div>
          <span className="instrument-label">EXERCISE STYLE</span>
          <h3>{instrument?.exercise_style || 'Loading...'}</h3>
        </div>
      </div>

      {instrument && (
        <p className="dividend-notice">
          Dividend yield assumption:{' '}
          {(instrument.default_dividend_yield * 100).toFixed(2)}%.
          This is an illustrative configuration value, not a verified live
          market yield.
        </p>
      )}

      {/* INPUT PANEL */}
      <div className="greeks-input-panel">

        {loadingConfig ? (
          <p>Loading instrument configuration...</p>
        ) : !instrument ? (
          <p>Select a valid instrument to continue.</p>
        ) : (
          <>
            <div className="greeks-panel-heading">
              <div>
                <h2>Model Parameters</h2>
                <p>
                  Adjust the inputs to calculate option sensitivities.
                </p>
                <p className="model-indicator">
                  Pricing model: {isAmerican
                    ? 'CRR Binomial Tree'
                    : 'Black-Scholes-Merton'}
                </p>
              </div>
            </div>

            <form onSubmit={handleCalculate} className="greeks-form">

              <label>
                Underlying Price ({currencySymbol})
                <input
                  type="number"
                  name="stock_price"
                  min="0.01"
                  step="any"
                  value={inputs.stock_price}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Strike Price ({currencySymbol})
                <input
                  type="number"
                  name="strike_price"
                  min="0.01"
                  step="any"
                  value={inputs.strike_price}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Time to Expiry (Years)
                <input
                  type="number"
                  name="time_to_expiry"
                  min="0.001"
                  step="any"
                  value={inputs.time_to_expiry}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Risk-Free Rate (%)
                <input
                  type="number"
                  name="risk_free_rate"
                  step="any"
                  value={inputs.risk_free_rate}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Volatility (%)
                <input
                  type="number"
                  name="volatility"
                  min="0.01"
                  step="any"
                  value={inputs.volatility}
                  onChange={handleChange}
                  required
                />
              </label>

              <button type="submit" disabled={loading || !instrument}>
                {loading ? 'Calculating...' : 'Calculate Greeks'}
              </button>

            </form>
          </>
        )}

        {error && <p className="greeks-error">{error}</p>}

      </div>

      {/* RESULTS */}
      {greeks && (
        <div className="greeks-results">

          <div className="section-heading">
            <div>
              <h2>Risk Sensitivity Breakdown</h2>
              <p>Calculated using the {modelName} model.</p>
            </div>
          </div>

          <div className="greeks-grid">

            {greekCards.map((greek) => {
              const Icon = greek.icon;

              return (
                <div className="greek-card" key={greek.name}>

                  <div className="greek-card-top">
                    <div className={`tool-icon ${greek.color}`}>
                      <Icon size={19} />
                    </div>

                    <span className="greek-symbol">
                      {greek.symbol}
                    </span>
                  </div>

                  <h3>{greek.name}</h3>

                  <p className="greek-description">
                    {greek.description}
                  </p>

                  <div className="greek-values">

                    <div>
                      <span>CALL</span>
                      <strong>{greek.call.toFixed(6)}</strong>
                    </div>

                    <div>
                      <span>PUT</span>
                      <strong>{greek.put.toFixed(6)}</strong>
                    </div>

                  </div>

                  <div className="greek-unit">
                    {greek.unit}
                  </div>

                </div>
              );
            })}

          </div>

          <div className="greeks-note">
            <RefreshCw size={17} />
            <p>
              Greeks are calculated using the selected instrument's configured
              dividend-yield assumption. Theta is displayed per calendar day;
              Vega and Rho are displayed per one percentage-point change.
            </p>
          </div>

        </div>
      )}

    </section>
  );
}

export default GreeksStudio;
