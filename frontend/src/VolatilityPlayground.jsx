
import { useEffect, useState } from 'react';

import {
  calculateOption,
  calculateAmericanOption,
} from './api';

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  ReferenceLine,
} from 'recharts';

import { TrendingUp, Activity } from 'lucide-react';

function VolatilityPlayground({
  marketCode = 'INDIA',
  instrumentCode = 'NIFTY',
  exerciseStyle = 'EUROPEAN',
  dividendYield = 0,
  currencySymbol = '₹',
}) {
  const [volatility, setVolatility] = useState(20);
  const [prices, setPrices] = useState(null);
  const [chartData, setChartData] = useState([]);

  const [loading, setLoading] = useState(false);
  const [chartLoading, setChartLoading] = useState(false);
  const [error, setError] = useState('');

  // Illustrative model inputs, not live market quotes.
  const stockPrice = 100;
  const strikePrice = 100;
  const timeToExpiry = 1;
  const riskFreeRate = 5;

  const isAmerican = exerciseStyle === 'AMERICAN';

  const modelName = isAmerican
    ? 'CRR Binomial Tree'
    : 'Black–Scholes–Merton';

  const optionStyle = isAmerican ? 'AMERICAN' : 'EUROPEAN';

  const formatPrice = (value) =>
    `${currencySymbol}${Number(value).toFixed(4)}`;

  // Shared calculation function for both pricing models.
  const calculatePrices = async (volatilityValue) => {
    const payload = {
      stock_price: stockPrice,
      strike_price: strikePrice,
      time_to_expiry: timeToExpiry,
      risk_free_rate: riskFreeRate / 100,
      volatility: volatilityValue / 100,
      dividend_yield: dividendYield,
    };

    if (isAmerican) {
      const response = await calculateAmericanOption({
        ...payload,
        steps: 500,
      });

      return response.result;
    }

    const response = await calculateOption(payload);

    return response.result;
  };

  // Calculate prices for the selected volatility.
  useEffect(() => {
    let isActive = true;

    const updatePrices = async () => {
      setLoading(true);
      setError('');

      try {
        const result = await calculatePrices(volatility);

        if (isActive) {
          setPrices(result);
        }
      } catch (err) {
        if (isActive) {
          setPrices(null);
          setError(
            err.response?.data?.detail ||
            'Unable to calculate option prices. Check your backend connection.'
          );
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    updatePrices();

    return () => {
      isActive = false;
    };
  }, [
    volatility,
    marketCode,
    instrumentCode,
    exerciseStyle,
    dividendYield,
  ]);

  // Generate the volatility sensitivity curve.
  // The chart recalculates when the selected instrument changes.
  useEffect(() => {
    let isActive = true;

    const updateChart = async () => {
      setChartLoading(true);
      setChartData([]);

      try {
        const results = [];

        for (let vol = 5; vol <= 50; vol += 5) {
          const result = await calculatePrices(vol);

          if (!isActive) return;

          results.push({
            volatility: vol,
            call: result.call_price,
            put: result.put_price,
          });
        }

        if (isActive) {
          setChartData(results);
        }
      } catch (err) {
        if (isActive) {
          setError(
            'Unable to load the volatility sensitivity chart.'
          );
        }
      } finally {
        if (isActive) {
          setChartLoading(false);
        }
      }
    };

    updateChart();

    return () => {
      isActive = false;
    };
  }, [
    marketCode,
    instrumentCode,
    exerciseStyle,
    dividendYield,
  ]);

  return (
    <section className="volatility-page">

      <div className="pricing-heading">
        <div className="eyebrow">
          MARKET SENSITIVITY ANALYSIS
        </div>

        <h1>Volatility Playground</h1>

        <p>
          Explore how changes in annual volatility affect
          theoretical option prices across different instruments.
        </p>
      </div>

      <div className="volatility-layout">

        {/* VOLATILITY CONTROLS */}
        <div className="volatility-control-panel">

          <div className="volatility-panel-heading">
            <div>
              <h2>Volatility Control</h2>
              <p>Move the slider to explore different scenarios.</p>
            </div>

            <div className="volatility-icon">
              <Activity size={20} />
            </div>
          </div>

          <div className="volatility-display">
            <span>ANNUAL VOLATILITY</span>
            <strong>{volatility}%</strong>
          </div>

          <input
            className="volatility-slider"
            type="range"
            min="1"
            max="50"
            step="1"
            value={volatility}
            onChange={(event) =>
              setVolatility(Number(event.target.value))
            }
          />

          <div className="slider-labels">
            <span>1%</span>
            <span>25%</span>
            <span>50%</span>
          </div>

          <div className="volatility-parameters">
            <h3>Model Parameters</h3>

            <div>
              <span>Market</span>
              <strong>
                {marketCode === 'INDIA' ? 'India' : 'United States'}
              </strong>
            </div>

            <div>
              <span>Instrument</span>
              <strong>{instrumentCode}</strong>
            </div>

            <div>
              <span>Underlying Price</span>
              <strong>{formatPrice(stockPrice)}</strong>
            </div>

            <div>
              <span>Strike Price</span>
              <strong>{formatPrice(strikePrice)}</strong>
            </div>

            <div>
              <span>Time to Expiry</span>
              <strong>1 Year</strong>
            </div>

            <div>
              <span>Risk-Free Rate</span>
              <strong>{riskFreeRate}%</strong>
            </div>

            <div>
              <span>Dividend Yield</span>
              <strong>{(dividendYield * 100).toFixed(2)}%</strong>
            </div>

            <div>
              <span>Exercise Style</span>
              <strong>{optionStyle}</strong>
            </div>
          </div>

        </div>

        {/* OPTION PRICE RESULTS */}
        <div className="volatility-results">

          <div className="volatility-result-heading">
            <div>
              <h2>Theoretical Option Prices</h2>
              <p>
                Calculated using {modelName}.
              </p>
            </div>

            <TrendingUp size={20} />
          </div>

          {error && (
            <p className="volatility-error">{error}</p>
          )}

          <div className="volatility-price-grid">

            <div className="volatility-price-card call-card">
              <span>{optionStyle} CALL</span>

              <strong>
                {loading || !prices
                  ? '...'
                  : formatPrice(prices.call_price)}
              </strong>

              <small>
                Right to buy the underlying asset
              </small>
            </div>

            <div className="volatility-price-card put-card">
              <span>{optionStyle} PUT</span>

              <strong>
                {loading || !prices
                  ? '...'
                  : formatPrice(prices.put_price)}
              </strong>

              <small>
                Right to sell the underlying asset
              </small>
            </div>

          </div>

          <div className="volatility-insight">
            <Activity size={17} />

            <p>
              Higher volatility generally increases both call
              and put option values because it increases the
              possibility of favorable price movements.
            </p>
          </div>

          <div className="volatility-insight">
            <TrendingUp size={17} />

            <p>
              Model used: <strong>{modelName}</strong>.
              {isAmerican
                ? ' The binomial tree accounts for possible early exercise.'
                : ' This model assumes European-style exercise.'}
            </p>
          </div>

        </div>

      </div>

      {/* VOLATILITY SENSITIVITY CHART */}
      <div className="volatility-chart-panel">

        <div className="volatility-chart-heading">
          <div>
            <h2>Volatility vs Option Price</h2>

            <p>
              Compare theoretical prices across volatility scenarios.
            </p>
          </div>

          <span>5% – 50%</span>
        </div>

        <div className="volatility-chart">

          {chartLoading && (
            <p className="volatility-loading">
              Generating sensitivity curve...
            </p>
          )}

          {!chartLoading && chartData.length > 0 && (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={chartData}
                margin={{
                  top: 15,
                  right: 15,
                  left: 0,
                  bottom: 5,
                }}
              >
                <defs>
                  <linearGradient
                    id="callGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="5%"
                      stopColor="#A58CFF"
                      stopOpacity={0.3}
                    />

                    <stop
                      offset="95%"
                      stopColor="#A58CFF"
                      stopOpacity={0}
                    />
                  </linearGradient>

                  <linearGradient
                    id="putGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="5%"
                      stopColor="#80DCB2"
                      stopOpacity={0.3}
                    />

                    <stop
                      offset="95%"
                      stopColor="#80DCB2"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#302E3A"
                  strokeDasharray="3 3"
                />

                <XAxis
                  dataKey="volatility"
                  stroke="#92909D"
                  tickFormatter={(value) => `${value}%`}
                />

                <YAxis
                  stroke="#92909D"
                  tickFormatter={(value) =>
                    `${currencySymbol}${value}`
                  }
                />

                <Tooltip
                  contentStyle={{
                    background: '#201E28',
                    border: '1px solid #393644',
                    borderRadius: '10px',
                    color: '#F4F2FA',
                  }}
                  formatter={(value) =>
                    formatPrice(value)
                  }
                  labelFormatter={(value) =>
                    `Volatility: ${value}%`
                  }
                />

                <ReferenceLine
                  x={Math.round(volatility / 5) * 5}
                  stroke="#FFFFFF"
                  strokeDasharray="4 4"
                  label={{
                    value: 'Selected range',
                    fill: '#FFFFFF',
                    fontSize: 11,
                  }}
                />

                <Area
                  type="monotone"
                  dataKey="call"
                  name="Call Price"
                  stroke="#A58CFF"
                  strokeWidth={2.5}
                  fill="url(#callGradient)"
                />

                <Area
                  type="monotone"
                  dataKey="put"
                  name="Put Price"
                  stroke="#80DCB2"
                  strokeWidth={2.5}
                  fill="url(#putGradient)"
                />

              </AreaChart>
            </ResponsiveContainer>
          )}

        </div>

        <div className="volatility-chart-legend">
          <span>
            <i className="legend-call" />
            Call Price
          </span>

          <span>
            <i className="legend-put" />
            Put Price
          </span>
        </div>

      </div>

      <p className="volatility-disclaimer">
        These are illustrative theoretical calculations using
        model inputs, not live market quotes or investment recommendations.
      </p>

    </section>
  );
}

export default VolatilityPlayground;
