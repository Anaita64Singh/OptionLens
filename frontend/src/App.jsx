
import { useState, useEffect } from 'react';

import PricingLab from './PricingLab';
import GreeksStudio from './GreeksStudio';
import VolatilityPlayground from './VolatilityPlayground';
import QuantIntelligence from './QuantIntelligence';
import { getMarkets, getMarketInstruments } from './api';

import './App.css';

import {
  Activity,
  BarChart3,
  BrainCircuit,
  ChartNoAxesCombined,
  FlaskConical,
  LayoutDashboard,
  Settings2,
  ArrowUpRight,
  Bell,
  Search,
  Plus,
  Globe2,
} from 'lucide-react';

const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Pricing Lab', icon: FlaskConical },
  { label: 'Greeks Studio', icon: Activity },
  { label: 'Volatility', icon: ChartNoAxesCombined },
  { label: 'Quant Intelligence', icon: BrainCircuit },
];

function App() {
  const [activePage, setActivePage] = useState('Overview');

  const [markets, setMarkets] = useState({});
  const [selectedMarket, setSelectedMarket] = useState('INDIA');

  const [instruments, setInstruments] = useState({});
  const [selectedInstrument, setSelectedInstrument] = useState('NIFTY');

  const [loadingMarkets, setLoadingMarkets] = useState(true);
  const [marketError, setMarketError] = useState('');

  // Fetch supported markets
  useEffect(() => {
    const fetchMarkets = async () => {
      try {
        const data = await getMarkets();
        setMarkets(data);
      } catch (error) {
        setMarketError('Unable to load markets. Check backend connection.');
      } finally {
        setLoadingMarkets(false);
      }
    };

    fetchMarkets();
  }, []);

  // Fetch instruments whenever market changes
  useEffect(() => {
    if (!markets[selectedMarket]) return;

    const fetchInstruments = async () => {
      try {
        setMarketError('');

        const data = await getMarketInstruments(selectedMarket);

        setInstruments(data.instruments || {});

        const availableInstruments = Object.keys(data.instruments || {});

        if (!availableInstruments.includes(selectedInstrument)) {
          setSelectedInstrument(availableInstruments[0] || '');
        }
      } catch (error) {
        setMarketError('Unable to load instruments for this market.');
        setInstruments({});
      }
    };

    fetchInstruments();
  }, [selectedMarket, markets]);

  const handleMarketChange = (event) => {
    const newMarket = event.target.value;

    setSelectedMarket(newMarket);
    setSelectedInstrument('');
  };

  const handleInstrumentChange = (event) => {
    setSelectedInstrument(event.target.value);
  };

  const currentMarket = markets[selectedMarket];

  return (
    <div className="app-shell">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">O</div>
          <span>
            Option<span className="brand-accent">Lens</span>
          </span>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav>
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.label}
                className={`nav-item ${
                  activePage === item.label ? 'active' : ''
                }`}
                onClick={() => setActivePage(item.label)}
              >
                <Icon size={18} />

                <span>{item.label}</span>

                {item.label === 'Pricing Lab' && (
                  <span className="nav-dot" />
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">

          <button className="nav-item">
            <Settings2 size={18} />
            <span>Settings</span>
          </button>

          <div className="profile">
            <div className="avatar">OL</div>

            <div>
              <strong>OptionLens User</strong>
              <small>Personal workspace</small>
            </div>
          </div>

        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* TOPBAR */}
        <header className="topbar">

          <div className="breadcrumb">
            Workspace <span>/</span> <strong>{activePage}</strong>
          </div>

          <div className="topbar-actions">

            <div className="market-selector">
              <Globe2 size={17} />

              <select
                value={selectedMarket}
                onChange={handleMarketChange}
                disabled={loadingMarkets}
                aria-label="Select market"
              >
                {Object.entries(markets).map(([code, market]) => (
                  <option key={code} value={code}>
                    {market.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="instrument-selector">
              <select
                value={selectedInstrument}
                onChange={handleInstrumentChange}
                disabled={loadingMarkets || Object.keys(instruments).length === 0}
                aria-label="Select instrument"
              >
                {Object.entries(instruments).map(([code, instrument]) => (
                  <option key={code} value={code}>
                    {code} — {instrument.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="status">
              <span className="status-dot" />
              Model ready
            </div>

            <button className="icon-button" aria-label="Search">
              <Search size={18} />
            </button>

            <button className="icon-button" aria-label="Notifications">
              <Bell size={18} />
            </button>

            <div className="top-avatar">OL</div>

          </div>
        </header>

        {/* PAGE CONTENT */}
        <section className="page-content">

          {marketError && (
            <div className="market-error">
              {marketError}
            </div>
          )}

          {/* OVERVIEW PAGE */}
          {activePage === 'Overview' && (
            <>

              <div className="welcome-row">

                <div>
                  <div className="eyebrow">
                    QUANTITATIVE ANALYTICS PLATFORM
                  </div>

                  <h1>Understand the market.</h1>

                  <p className="subtitle">
                    Explore option pricing, model behavior, and market sensitivities.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => setActivePage('Pricing Lab')}
                >
                  <Plus size={17} />
                  New analysis
                </button>

              </div>

              {/* HERO CARD */}
              <div className="hero-card">

                <div className="hero-copy">

                  <div className="hero-tag">
                    <span className="hero-tag-dot" />
                    BLACK–SCHOLES MODEL
                  </div>

                  <h2>
                    See the mathematics<br />
                    behind option prices.
                  </h2>

                  <p>
                    Go beyond the numbers. Explore how volatility, time,
                    and market variables shape an option's theoretical value.
                  </p>

                  <button
                    className="hero-button"
                    onClick={() => setActivePage('Pricing Lab')}
                  >
                    Open Pricing Lab <ArrowUpRight size={17} />
                  </button>

                </div>

                <div className="formula-art">

                  <div className="formula-label">
                    THE PRICING EQUATION
                  </div>

                  <div className="formula">
                    C = S₀N(d₁) − Ke<sup>−rT</sup>N(d₂)
                  </div>

                  <div className="formula-caption">
                    European call option · Black–Scholes–Merton
                  </div>

                  <div className="formula-orbit orbit-one" />
                  <div className="formula-orbit orbit-two" />

                </div>
              </div>

              {/* TOOL CARDS */}
              <div className="section-heading">

                <div>
                  <h2>Explore your workspace</h2>
                  <p>Choose a tool to begin your analysis.</p>
                </div>

              </div>

              <div className="tool-grid">

                <button
                  className="tool-card"
                  onClick={() => setActivePage('Pricing Lab')}
                >
                  <div className="tool-icon violet">
                    <FlaskConical size={20} />
                  </div>

                  <span className="tool-arrow">
                    <ArrowUpRight size={17} />
                  </span>

                  <h3>Pricing Lab</h3>

                  <p>
                    Calculate theoretical European call and put prices.
                  </p>

                  <span className="tool-link">
                    Explore pricing <ArrowUpRight size={14} />
                  </span>
                </button>

                <button
                  className="tool-card"
                  onClick={() => setActivePage('Greeks Studio')}
                >
                  <div className="tool-icon mint">
                    <Activity size={20} />
                  </div>

                  <span className="tool-arrow">
                    <ArrowUpRight size={17} />
                  </span>

                  <h3>Greeks Studio</h3>

                  <p>
                    Understand Delta, Gamma, Theta, Vega, and Rho.
                  </p>

                  <span className="tool-link">
                    Explore Greeks <ArrowUpRight size={14} />
                  </span>
                </button>

                <button
                  className="tool-card"
                  onClick={() => setActivePage('Volatility')}
                >
                  <div className="tool-icon orange">
                    <BarChart3 size={20} />
                  </div>

                  <span className="tool-arrow">
                    <ArrowUpRight size={17} />
                  </span>

                  <h3>Volatility Playground</h3>

                  <p>
                    See how changing volatility affects option prices.
                  </p>

                  <span className="tool-link">
                    Explore volatility <ArrowUpRight size={14} />
                  </span>
                </button>

              </div>

            </>
          )}

          {activePage === 'Pricing Lab' && (
             <PricingLab
                marketCode={selectedMarket}
                instrumentCode={selectedInstrument}
                exerciseStyle={
                  instruments[selectedInstrument]?.exercise_style || 'EUROPEAN'
                }
                dividendYield={
                    instruments[selectedInstrument]?.default_dividend_yield || 0
                }
              />
          )}

          {activePage === 'Greeks Studio' && (
            <GreeksStudio
              marketCode={selectedMarket}
              instrumentCode={selectedInstrument}
            />
          )}

          {activePage === 'Volatility' && (
              <VolatilityPlayground
                  marketCode={selectedMarket}
                  instrumentCode={selectedInstrument}
                  exerciseStyle={
                    instruments[selectedInstrument]?.exercise_style || 'EUROPEAN'
                  }
                  dividendYield={
                    instruments[selectedInstrument]?.default_dividend_yield || 0
                  }
                  currencySymbol={currentMarket?.currency_symbol || '$'}
              />
          )}
          {activePage === 'Quant Intelligence' && (
            <QuantIntelligence
                marketCode={selectedMarket}
                instrumentCode={selectedInstrument}
                exerciseStyle={instruments[selectedInstrument]?.exercise_style || 'EUROPEAN'}
                dividendYield={instruments[selectedInstrument]?.default_dividend_yield || 0}
                currencySymbol={currentMarket?.currency_symbol || '$'}
            />
          )}

          {/* FOOTER */}
          <footer className="footer">
            <span>OptionLens © 2026</span>
            <span>Powered by the Black–Scholes–Merton model</span>
          </footer>

        </section>
      </main>
    </div>
  );
}

export default App;
