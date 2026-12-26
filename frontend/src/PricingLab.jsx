
import { useState } from 'react';

import {
  calculateOption,
  calculateAmericanOption,
} from './api';

function PricingLab({
  marketCode,
  instrumentCode,
  exerciseStyle = 'EUROPEAN',
  dividendYield = 0,
}) {
  const isAmerican = exerciseStyle === 'AMERICAN';

  const [inputs, setInputs] = useState({
    stock_price: 100,
    strike_price: 100,
    time_to_expiry: 1,
    risk_free_rate: 5,
    volatility: 20,
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (event) => {
    const { name, value } = event.target;

    setInputs((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleCalculate = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const payload = {
        stock_price: Number(inputs.stock_price),
        strike_price: Number(inputs.strike_price),
        time_to_expiry: Number(inputs.time_to_expiry),
        risk_free_rate: Number(inputs.risk_free_rate) / 100,
        volatility: Number(inputs.volatility) / 100,
        dividend_yield: Number(dividendYield),
      };

      let data;

      if (isAmerican) {
        data = await calculateAmericanOption({
          ...payload,
          steps: 1000,
        });
      } else {
        data = await calculateOption(payload);
      }

      setResult(data.result);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to calculate option prices. Check your backend connection.'
      );
    } finally {
      setLoading(false);
    }
  };

  const modelName = isAmerican
    ? 'CRR BINOMIAL TREE'
    : 'BLACK–SCHOLES–MERTON';

  return (
    <section className="pricing-lab">
      <div>
        <div className="eyebrow">{modelName}</div>

        <h2>Pricing Lab</h2>

        <p>
          Calculate theoretical {isAmerican ? 'American' : 'European'}
          {' '}option prices.
        </p>

        <p>
          Market: {marketCode} · Instrument: {instrumentCode}
        </p>

        <p>
          Exercise style: {exerciseStyle}
        </p>
      </div>

      <form onSubmit={handleCalculate}>
        <label>
          Stock Price (S)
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
          Strike Price (K)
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

        <button type="submit" disabled={loading}>
          {loading ? 'Calculating...' : 'Calculate option prices'}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}

      {result && (
        <div className="pricing-results">
          <h3>Theoretical Option Prices</h3>

          <div>
            <span>{isAmerican ? 'American Call' : 'European Call'}</span>
            <strong>{Number(result.call_price).toFixed(4)}</strong>
          </div>

          <div>
            <span>{isAmerican ? 'American Put' : 'European Put'}</span>
            <strong>{Number(result.put_price).toFixed(4)}</strong>
          </div>

          <h3>Model Information</h3>

          <p>Pricing model: {modelName}</p>
          <p>Exercise style: {exerciseStyle}</p>

          {isAmerican && (
            <p>Binomial tree steps: {result.steps}</p>
          )}

          {!isAmerican && (
            <>
              <p>d₁: {result.d1}</p>
              <p>d₂: {result.d2}</p>
            </>
          )}
        </div>
      )}
    </section>
  );
}

export default PricingLab;
