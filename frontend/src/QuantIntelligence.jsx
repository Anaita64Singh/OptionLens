import { useState } from 'react';
import { generateQuantInsights } from './api';
import {
  BrainCircuit,
  Sparkles,
  Activity,
  TrendingUp,
  Clock,
  Target,
  AlertCircle,
  RefreshCw,
} from 'lucide-react';

function QuantIntelligence({
  marketCode,
  instrumentCode,
  exerciseStyle: defaultExerciseStyle = 'EUROPEAN',
  dividendYield = 0,
  currencySymbol = '$',
}) {
  const [inputs, setInputs] = useState({
    stock_price: 100,
    strike_price: 100,
    time_to_expiry: 1,
    risk_free_rate: 0.05,
    volatility: 0.2,
    dividend_yield: dividendYield,
    exercise_style: defaultExerciseStyle,
    steps: 500,
  });

  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const updateInput = (event) => {
    const { name, value } = event.target;

    setInputs((previous) => ({
      ...previous,
      [name]: name === 'exercise_style' ? value : Number(value),
    }));

    setReport(null);
    setError('');
  };

  const generateReport = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError('');
    setReport(null);

    try {
      const result = await generateQuantInsights(inputs);
      setReport(result);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to generate the research brief. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const formatPrice = (value) => {
    if (typeof value !== 'number') return '—';

    return `${currencySymbol}${value.toFixed(4)}`;
  };

  const categoryIcon = (category) => {
    if (category.includes('Time')) return Clock;
    if (category.includes('Volatility')) return Activity;
    if (category.includes('Directional')) return TrendingUp;
    if (category.includes('Moneyness')) return Target;
    return Sparkles;
  };

  return (
    <div className="quant-page">
      <div className="quant-heading">
        <div>
          <div className="eyebrow">RESEARCH & INTELLIGENCE</div>
          <h1>Quant Intelligence</h1>
          <p>
            Turn quantitative calculations into structured research
            observations.
          </p>
        </div>

        <div className="quant-heading-icon">
          <BrainCircuit size={25} />
        </div>
      </div>

      <div className="quant-intro">
        <div className="quant-intro-icon">
          <Sparkles size={19} />
        </div>

        <div>
          <strong>Integrated Quantitative Research</strong>
          <p>
            Analyze option pricing, Greeks, volatility assumptions,
            and model sensitivities in one research brief.
          </p>
        </div>
      </div>

      <div className="quant-layout">
        <section className="quant-input-panel">
          <div className="quant-panel-heading">
            <div>
              <h2>Analysis Parameters</h2>
              <p>Configure the option model inputs.</p>
            </div>
          </div>

          <div className="quant-market-context">
            <span>SELECTED MARKET</span>
            <strong>{marketCode || '—'}</strong>
            <span>INSTRUMENT</span>
            <strong>{instrumentCode || '—'}</strong>
          </div>

          <form className="quant-form" onSubmit={generateReport}>
            <label>
              Exercise Style
              <select
                name="exercise_style"
                value={inputs.exercise_style}
                onChange={updateInput}
              >
                <option value="EUROPEAN">European</option>
                <option value="AMERICAN">American</option>
              </select>
            </label>

            <label>
              Underlying Price
              <input
                type="number"
                name="stock_price"
                min="0.01"
                step="any"
                value={inputs.stock_price}
                onChange={updateInput}
                required
              />
            </label>

            <label>
              Strike Price
              <input
                type="number"
                name="strike_price"
                min="0.01"
                step="any"
                value={inputs.strike_price}
                onChange={updateInput}
                required
              />
            </label>

            <label>
              Time to Expiry (Years)
              <input
                type="number"
                name="time_to_expiry"
                min="0.0001"
                step="any"
                value={inputs.time_to_expiry}
                onChange={updateInput}
                required
              />
            </label>

            <label>
              Risk-Free Rate
              <input
                type="number"
                name="risk_free_rate"
                step="any"
                value={inputs.risk_free_rate}
                onChange={updateInput}
                required
              />
            </label>

            <label>
              Annual Volatility
              <input
                type="number"
                name="volatility"
                min="0.0001"
                step="any"
                value={inputs.volatility}
                onChange={updateInput}
                required
              />
            </label>

            <label>
              Dividend Yield
              <input
                type="number"
                name="dividend_yield"
                step="any"
                value={inputs.dividend_yield}
                onChange={updateInput}
              />
            </label>

            {inputs.exercise_style === 'AMERICAN' && (
              <label>
                Binomial Tree Steps
                <input
                  type="number"
                  name="steps"
                  min="2"
                  max="1000"
                  value={inputs.steps}
                  onChange={updateInput}
                  required
                />
              </label>
            )}

            <button type="submit" disabled={loading}>
              {loading ? (
                <>
                  <RefreshCw size={16} className="quant-spin" />
                  Generating Research Brief...
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  Generate Research Brief
                </>
              )}
            </button>
          </form>

          <p className="quant-input-note">
            These are model assumptions supplied for analysis.
            They are not automatically live market quotes.
          </p>
        </section>

        <section className="quant-report-panel">
          {!report && !loading && !error && (
            <div className="quant-empty">
              <div className="quant-empty-icon">
                <BrainCircuit size={35} />
              </div>
              <h2>Your Research Brief</h2>
              <p>
                Configure your parameters and generate a brief
                to explore quantitative patterns and model observations.
              </p>
              <span>AWAITING ANALYSIS</span>
            </div>
          )}

          {loading && (
            <div className="quant-empty">
              <RefreshCw size={30} className="quant-loading-icon" />
              <h2>Analyzing Quantitative Data</h2>
              <p>
                Calculating option values and extracting
                model-based observations...
              </p>
            </div>
          )}

          {error && (
            <div className="quant-error" role="alert">
              <AlertCircle size={20} />
              <p>{error}</p>
            </div>
          )}

          {report && (
            <div className="quant-report">
              <div className="quant-report-heading">
                <div>
                  <span className="quant-report-label">
                    GENERATED RESEARCH BRIEF
                  </span>
                  <h2>Quantitative Overview</h2>
                </div>

                <span className="quant-success">
                  <span />
                  Analysis complete
                </span>
              </div>

              <div className="quant-model-info">
                <span>MODEL</span>
                <strong>{report.model}</strong>
                <span>EXERCISE STYLE</span>
                <strong>{report.exercise_style}</strong>
              </div>

              <div className="quant-price-grid">
                <div className="quant-price-card">
                  <span>CALL THEORETICAL VALUE</span>
                  <strong>{formatPrice(report.pricing.call_price)}</strong>
                </div>

                <div className="quant-price-card">
                  <span>PUT THEORETICAL VALUE</span>
                  <strong>{formatPrice(report.pricing.put_price)}</strong>
                </div>
              </div>

              <div className="quant-observations-heading">
                <div>
                  <h3>Research Observations</h3>
                  <p>
                    {report.insights.length} observations from
                    the quantitative engine
                  </p>
                </div>
              </div>

              <div className="quant-observations">
                {report.insights.map((insight, index) => {
                  const Icon = categoryIcon(insight.category);

                  return (
                    <article
                      className="quant-observation"
                      key={`${insight.title}-${index}`}
                    >
                      <div className="quant-observation-icon">
                        <Icon size={17} />
                      </div>

                      <div>
                        <span>{insight.category}</span>
                        <h4>{insight.title}</h4>
                        <p>{insight.observation}</p>
                      </div>
                    </article>
                  );
                })}
              </div>

              <div className="quant-disclaimer">
                <AlertCircle size={17} />
                <p>{report.disclaimer}</p>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

export default QuantIntelligence;
