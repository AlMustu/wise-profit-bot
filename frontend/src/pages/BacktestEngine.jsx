import React, { useState, useEffect, useRef } from 'react';
import TradingViewChart from '../components/TradingViewChart';

// ═══════════════════════════════════════════════════
// BACKTEST ENGINE — Advanced Strategy Backtesting
// ═══════════════════════════════════════════════════

// ────── KPI Card ──────
const KpiCard = ({ label, value, color = '#fff', icon, subtitle }) => (
    <div className="glass-card" style={{ padding: '16px 18px', borderRadius: '14px' }}>
        <div style={{ fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
            {icon} {label}
        </div>
        <div style={{
            fontFamily: 'JetBrains Mono, monospace', fontWeight: '700',
            fontSize: '1.35rem', color, lineHeight: 1.2
        }}>
            {value}
        </div>
        {subtitle && (
            <div style={{ fontSize: '0.7rem', color: '#505070', marginTop: '4px' }}>{subtitle}</div>
        )}
    </div>
);

// ────── Equity Curve (Canvas) ──────
const EquityChart = ({ equity = [], drawdown = [] }) => {
    const canvasRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas || equity.length < 2) return;
        const ctx = canvas.getContext('2d');
        const W = canvas.width = canvas.parentElement.clientWidth;
        const H = canvas.height = 300;
        ctx.clearRect(0, 0, W, H);

        const eqMin = Math.min(...equity) * 0.98;
        const eqMax = Math.max(...equity) * 1.02;
        const range = eqMax - eqMin || 1;
        const ddMax = Math.max(...drawdown, 1);
        const pts = equity.length;

        // Grid lines
        ctx.strokeStyle = 'rgba(255,255,255,0.04)';
        ctx.lineWidth = 1;
        for (let i = 0; i <= 5; i++) {
            const y = (H / 5) * i;
            ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
            // Labels
            const val = eqMax - (range / 5) * i;
            ctx.fillStyle = '#505070';
            ctx.font = '11px JetBrains Mono';
            ctx.fillText(`$${val.toFixed(0)}`, 6, y + 14);
        }

        // Drawdown fill (red, bottom)
        ctx.fillStyle = 'rgba(255, 71, 87, 0.12)';
        ctx.beginPath();
        ctx.moveTo(0, H);
        drawdown.forEach((d, i) => {
            ctx.lineTo((i / (pts - 1)) * W, H - (d / ddMax) * (H * 0.25));
        });
        ctx.lineTo(W, H);
        ctx.closePath();
        ctx.fill();

        // Equity gradient fill
        const grad = ctx.createLinearGradient(0, 0, 0, H);
        grad.addColorStop(0, 'rgba(0, 255, 136, 0.18)');
        grad.addColorStop(1, 'rgba(0, 255, 136, 0)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(0, H);
        equity.forEach((v, i) => {
            ctx.lineTo((i / (pts - 1)) * W, H - ((v - eqMin) / range) * (H - 30) - 15);
        });
        ctx.lineTo(W, H);
        ctx.closePath();
        ctx.fill();

        // Equity line
        ctx.strokeStyle = '#00ff88';
        ctx.lineWidth = 2.5;
        ctx.shadowColor = '#00ff88';
        ctx.shadowBlur = 10;
        ctx.beginPath();
        equity.forEach((v, i) => {
            const x = (i / (pts - 1)) * W;
            const y = H - ((v - eqMin) / range) * (H - 30) - 15;
            i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
        });
        ctx.stroke();
        ctx.shadowBlur = 0;

        // Start / End labels
        ctx.fillStyle = '#00ff88';
        ctx.font = 'bold 12px JetBrains Mono';
        ctx.fillText(`$${equity[equity.length - 1]?.toFixed(0)}`, W - 70, 20);
        ctx.fillStyle = '#606080';
        ctx.fillText(`$${equity[0]?.toFixed(0)}`, W - 70, H - 10);

    }, [equity, drawdown]);

    return <canvas ref={canvasRef} style={{ width: '100%', borderRadius: '12px' }} />;
};

// ────── Histogram (Canvas) ──────
const HistogramChart = ({ histogram = [] }) => {
    const canvasRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas || !histogram.length) return;
        const ctx = canvas.getContext('2d');
        const W = canvas.width = canvas.parentElement.clientWidth;
        const H = canvas.height = 240;
        ctx.clearRect(0, 0, W, H);

        const maxCount = Math.max(...histogram.map(h => h.count), 1);
        const barW = Math.max(4, (W - 60) / histogram.length - 2);
        const pad = 30;

        histogram.forEach((bar, i) => {
            const bh = (bar.count / maxCount) * (H - 50);
            const x = pad + i * ((W - 60) / histogram.length);
            const y = H - 25 - bh;

            const g = ctx.createLinearGradient(x, y, x, H - 25);
            g.addColorStop(0, bar.bin > 30 ? '#ff4757' : bar.bin > 15 ? '#ffa502' : '#00d4ff');
            g.addColorStop(1, 'rgba(0,0,0,0.4)');
            ctx.fillStyle = g;

            // Rounded top
            ctx.beginPath();
            ctx.roundRect(x, y, barW, bh, [3, 3, 0, 0]);
            ctx.fill();
        });

        // Axis labels
        ctx.fillStyle = '#606080';
        ctx.font = '10px JetBrains Mono';
        const labelIndexes = [0, Math.floor(histogram.length / 4), Math.floor(histogram.length / 2),
            Math.floor(histogram.length * 3 / 4), histogram.length - 1];
        labelIndexes.forEach(i => {
            if (histogram[i]) {
                const x = pad + i * ((W - 60) / histogram.length);
                ctx.fillText(`${histogram[i].bin}%`, x, H - 6);
            }
        });
        ctx.fillText('Max Drawdown %', W / 2 - 45, H - 6);
    }, [histogram]);

    return <canvas ref={canvasRef} style={{ width: '100%', borderRadius: '12px' }} />;
};


// ═══════════════════════════════════════════════════
// MAIN COMPONENT
// ═══════════════════════════════════════════════════
function BacktestEngine() {
    // ── Config ──
    const [symbol, setSymbol] = useState('BTC/USDT');
    const [customSymbol, setCustomSymbol] = useState('');
    const [strategy, setStrategy] = useState('core');
    const [timeframe, setTimeframe] = useState('1h');
    const [days, setDays] = useState(30);
    const [stopLoss, setStopLoss] = useState(1.5);
    const [takeProfit, setTakeProfit] = useState(5.0);
    const [threshold, setThreshold] = useState(3.0);
    const [initialBalance, setInitialBalance] = useState(1000);

    // ── Data ──
    const [symbols, setSymbols] = useState([]);
    const [strategies, setStrategies] = useState([]);
    const [results, setResults] = useState(null);
    const [monteCarlo, setMonteCarlo] = useState(null);
    const [walkForward, setWalkForward] = useState(null);

    // ── UI ──
    const [activeTab, setActiveTab] = useState('overview');
    const [loading, setLoading] = useState(false);
    const [loadingMC, setLoadingMC] = useState(false);
    const [loadingWF, setLoadingWF] = useState(false);
    const [error, setError] = useState(null);

    // ── Load strategies & symbols ──
    useEffect(() => {
        fetch('/api/backtest/symbols').then(r => r.json()).then(setSymbols)
            .catch(() => setSymbols([
                'BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT', 'XRP/USDT',
                'ADA/USDT', 'DOGE/USDT', 'AVAX/USDT', 'DOT/USDT', 'LINK/USDT',
                'UNI/USDT', 'ATOM/USDT', 'LTC/USDT', 'NEAR/USDT', 'ARB/USDT',
                'OP/USDT', 'APT/USDT', 'SUI/USDT', 'MATIC/USDT', 'FIL/USDT'
            ]));
        fetch('/api/backtest/strategies').then(r => r.json()).then(setStrategies)
            .catch(() => setStrategies([
                { id: 'core', name: 'Core Strategy Engine (Full 60+ Modules)', type: 'built-in' },
                { id: 'smc_only', name: 'Smart Money Concepts (SMC Only)', type: 'built-in' },
                { id: 'technical_only', name: 'Technical Analysis Only', type: 'built-in' },
                { id: 'momentum', name: 'Momentum Strategy', type: 'built-in' },
                { id: 'mean_reversion', name: 'Mean Reversion Strategy', type: 'built-in' },
                { id: 'scalper', name: 'Scalper (High Frequency)', type: 'built-in' },
                { id: 'supertrend_strategy', name: 'Supertrend Strategy', type: 'custom' },
            ]));
    }, []);

    // ── API Calls ──
    const runBacktest = async () => {
        setLoading(true); setError(null); setResults(null);
        setMonteCarlo(null); setWalkForward(null); setActiveTab('overview');
        try {
            const res = await fetch('/api/backtest/run', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    symbol: customSymbol || symbol, strategy, timeframe, days,
                    stop_loss: stopLoss / 100, take_profit: takeProfit / 100,
                    threshold, initial_balance: initialBalance
                })
            });
            const data = await res.json();
            if (data.error) setError(data.error); else setResults(data);
        } catch (e) { setError(e.message); }
        setLoading(false);
    };

    const runMonteCarlo = async () => {
        setLoadingMC(true);
        try {
            const res = await fetch('/api/backtest/monte-carlo', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ simulations: 1000 })
            });
            const data = await res.json();
            if (data.error) setError(data.error); else setMonteCarlo(data);
        } catch (e) { setError(e.message); }
        setLoadingMC(false);
    };

    const runWalkForward = async () => {
        setLoadingWF(true);
        try {
            const res = await fetch('/api/backtest/walk-forward', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    symbol: customSymbol || symbol, strategy, timeframe,
                    days: Math.max(days, 90), windows: 5
                })
            });
            const data = await res.json();
            if (data.error) setError(data.error); else setWalkForward(data);
        } catch (e) { setError(e.message); }
        setLoadingWF(false);
    };

    const pnlColor = (v) => v >= 0 ? '#00ff88' : '#ff4757';
    const rateColor = (v) => v >= 60 ? '#00ff88' : v >= 40 ? '#ffa502' : '#ff4757';

    const tabs = [
        { id: 'overview', label: '📊 Overview' },
        { id: 'visual', label: '📈 Visual Chart' },
        { id: 'trades', label: '📋 Trade Log' },
        { id: 'monte-carlo', label: '🎲 Monte Carlo' },
        { id: 'walk-forward', label: '🔄 Walk-Forward' },
    ];

    // Process Data for TradingView
    const processChartData = () => {
        if (!results || !results.market_data) return { candles: [], markers: [] };

        try {
            // Format Candles: { time, open, high, low, close }
            const candles = results.market_data.map(d => ({
                time: Math.floor(new Date(d.timestamp).getTime() / 1000),
                open: d.open,
                high: d.high,
                low: d.low,
                close: d.close
            })).sort((a, b) => a.time - b.time);

            // Format Markers (Trades)
            const markers = [];
            if (results.trades) {
                results.trades.forEach(t => {
                    if (t.entry_time) {
                        markers.push({
                            time: Math.floor(new Date(t.entry_time).getTime() / 1000),
                            position: 'belowBar',
                            color: '#00ff88',
                            shape: 'arrowUp',
                            text: `BUY @ $${t.entry_price}`
                        });
                    }
                    if (t.exit_time) {
                        markers.push({
                            time: Math.floor(new Date(t.exit_time).getTime() / 1000),
                            position: 'aboveBar',
                            color: t.pnl >= 0 ? '#00d4ff' : '#ff4757',
                            shape: 'arrowDown',
                            text: `SELL @ $${t.exit_price}\n${t.pnl_pct}%`
                        });
                    }
                });
            }

            // Sort markers chronologically (Lightweight Charts requires it)
            markers.sort((a, b) => a.time - b.time);

            // Remove exact duplicate times for markers (another Lightweight Charts quirk)
            const uniqueMarkers = [];
            const seenTimes = new Set();
            for (const m of markers) {
                // Slight hack: add 1s to exit if it matches entry exactly (rare but possible on 1m chart)
                let t = m.time;
                while (seenTimes.has(t)) t++;
                m.time = t;
                seenTimes.add(t);
                uniqueMarkers.push(m);
            }

            return { candles, markers: uniqueMarkers };
        } catch (e) {
            console.error("Error formatting chart data:", e);
            return { candles: [], markers: [] };
        }
    };

    const chartData = activeTab === 'visual' ? processChartData() : { candles: [], markers: [] };

    // ═══════════════ RENDER ═══════════════
    return (
        <div className="animate-fade-in">
            {/* HEADER */}
            <div style={{ marginBottom: '28px' }}>
                <h2 style={{
                    fontSize: '2.2rem', fontWeight: '800', margin: 0,
                    background: 'linear-gradient(90deg, #ff006e, #8a2be2, #00d4ff)',
                    WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent'
                }}>
                    🧪 Advanced Backtest Engine
                </h2>
                <p style={{ color: '#a0a0c0', marginTop: '8px', fontSize: '0.95rem' }}>
                    Walk-Forward Analysis · Monte Carlo Simulation · Regime-Aware Testing
                </p>
            </div>

            {/* ═══════ CONFIGURATION PANEL ═══════ */}
            <div className="glass-card" style={{
                marginBottom: '24px',
                border: '1px solid rgba(138, 43, 226, 0.25)',
                padding: '24px'
            }}>
                {/* Section header */}
                <div style={{
                    display: 'flex', alignItems: 'center', gap: '10px',
                    marginBottom: '20px', paddingBottom: '14px',
                    borderBottom: '1px solid rgba(255,255,255,0.06)'
                }}>
                    <span style={{ fontSize: '1.4rem' }}>⚙️</span>
                    <span style={{ fontSize: '1.1rem', fontWeight: '700' }}>Configuration</span>
                    <span style={{
                        marginLeft: 'auto', padding: '4px 12px', borderRadius: '20px',
                        fontSize: '0.7rem', fontWeight: '600', letterSpacing: '1px',
                        background: 'rgba(138, 43, 226, 0.2)', color: '#8a2be2',
                        border: '1px solid rgba(138, 43, 226, 0.3)'
                    }}>STRATEGY LAB</span>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '16px' }}>

                    {/* Symbol */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            SYMBOL
                        </label>
                        <select value={symbol} onChange={e => setSymbol(e.target.value)}>
                            {symbols.map(s => <option key={s} value={s}>{s}</option>)}
                        </select>
                    </div>

                    {/* Custom Symbol */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            CUSTOM SYMBOL (optional)
                        </label>
                        <input type="text" placeholder="e.g. PEPE/USDT"
                            value={customSymbol} onChange={e => setCustomSymbol(e.target.value.toUpperCase())} />
                    </div>

                    {/* Strategy */}
                    <div style={{ gridColumn: 'span 2' }}>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            STRATEGY
                        </label>
                        <select value={strategy} onChange={e => setStrategy(e.target.value)}>
                            <optgroup label="Built-in Strategies">
                                {strategies.filter(s => s.type === 'built-in').map(s =>
                                    <option key={s.id} value={s.id}>{s.name}</option>
                                )}
                            </optgroup>
                            {strategies.some(s => s.type === 'custom') && (
                                <optgroup label="Custom Strategies">
                                    {strategies.filter(s => s.type === 'custom').map(s =>
                                        <option key={s.id} value={s.id}>{s.name}</option>
                                    )}
                                </optgroup>
                            )}
                        </select>
                    </div>

                    {/* Timeframe */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            TIMEFRAME
                        </label>
                        <select value={timeframe} onChange={e => setTimeframe(e.target.value)}>
                            <option value="1m">1 Minute</option>
                            <option value="5m">5 Minutes</option>
                            <option value="15m">15 Minutes</option>
                            <option value="1h">1 Hour</option>
                            <option value="4h">4 Hours</option>
                            <option value="1d">1 Day</option>
                        </select>
                    </div>

                    {/* Initial Balance */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            INITIAL BALANCE ($)
                        </label>
                        <input type="number" min="100" max="100000" value={initialBalance}
                            onChange={e => setInitialBalance(+e.target.value)} />
                    </div>

                    {/* Days */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            HISTORY DAYS: <span style={{ color: '#00d4ff', fontFamily: 'JetBrains Mono' }}>{days}</span>
                        </label>
                        <input type="range" min="7" max="365" value={days} onChange={e => setDays(+e.target.value)}
                            style={{ accentColor: '#00d4ff' }} />
                    </div>

                    {/* Stop Loss */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            STOP LOSS: <span style={{ color: '#ff4757', fontFamily: 'JetBrains Mono' }}>{stopLoss}%</span>
                        </label>
                        <input type="range" min="0.5" max="5" step="0.1" value={stopLoss}
                            onChange={e => setStopLoss(+e.target.value)}
                            style={{ accentColor: '#ff4757' }} />
                    </div>

                    {/* Take Profit */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            TAKE PROFIT: <span style={{ color: '#00ff88', fontFamily: 'JetBrains Mono' }}>{takeProfit}%</span>
                        </label>
                        <input type="range" min="1" max="20" step="0.5" value={takeProfit}
                            onChange={e => setTakeProfit(+e.target.value)}
                            style={{ accentColor: '#00ff88' }} />
                    </div>

                    {/* Signal Threshold */}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.7rem', color: '#606080', letterSpacing: '1px', marginBottom: '6px' }}>
                            SIGNAL THRESHOLD: <span style={{ color: '#8a2be2', fontFamily: 'JetBrains Mono' }}>{threshold}</span>
                        </label>
                        <input type="range" min="1" max="8" step="0.5" value={threshold}
                            onChange={e => setThreshold(+e.target.value)}
                            style={{ accentColor: '#8a2be2' }} />
                    </div>
                </div>

                {/* Selected strategy description */}
                {strategies.find(s => s.id === strategy) && (
                    <div style={{
                        marginTop: '14px', padding: '10px 14px', borderRadius: '10px',
                        background: 'rgba(138, 43, 226, 0.08)', border: '1px solid rgba(138, 43, 226, 0.15)',
                        fontSize: '0.8rem', color: '#a0a0c0'
                    }}>
                        <span style={{ color: '#8a2be2', fontWeight: '600' }}>
                            {strategies.find(s => s.id === strategy)?.name}:
                        </span>{' '}
                        {strategies.find(s => s.id === strategy)?.description}
                    </div>
                )}

                {/* RUN BUTTON */}
                <div style={{ marginTop: '20px' }}>
                    <button className={loading ? 'btn-glass' : 'btn-primary'} onClick={runBacktest}
                        disabled={loading}
                        style={{
                            padding: '14px 40px', fontSize: '1rem', fontWeight: '800',
                            letterSpacing: '0.5px', minWidth: '220px'
                        }}>
                        {loading ? (
                            <span>
                                <span className="spinner" style={{ width: '16px', height: '16px', borderWidth: '2px', display: 'inline-block', verticalAlign: 'middle', marginRight: '10px' }} />
                                Running Backtest...
                            </span>
                        ) : '🚀 Run Backtest'}
                    </button>
                </div>
            </div>

            {/* ERROR */}
            {error && (
                <div className="glass-card" style={{
                    marginBottom: '20px', padding: '14px 18px',
                    border: '1px solid rgba(255, 71, 87, 0.4)'
                }}>
                    <span style={{ color: '#ff4757', fontWeight: '700' }}>❌ Error: </span>
                    <span style={{ color: '#ccc' }}>{error}</span>
                </div>
            )}

            {/* ═══════ RESULTS ═══════ */}
            {results && !results.error && (
                <>
                    {/* TAB BAR */}
                    <div className="mode-selector" style={{ marginBottom: '20px' }}>
                        {tabs.map(tab => (
                            <button key={tab.id} className={`mode-btn ${activeTab === tab.id ? 'active' : ''}`}
                                onClick={() => setActiveTab(tab.id)}>
                                {tab.label}
                            </button>
                        ))}
                    </div>

                    {/* ══════ OVERVIEW ══════ */}
                    {activeTab === 'overview' && (
                        <div className="animate-fade-in">
                            {/* KPI Grid */}
                            <div style={{
                                display: 'grid',
                                gridTemplateColumns: 'repeat(auto-fill, minmax(175px, 1fr))',
                                gap: '14px', marginBottom: '24px'
                            }}>
                                <KpiCard label="Total Return" icon="💰"
                                    value={`${results.total_return_pct >= 0 ? '+' : ''}${results.total_return_pct}%`}
                                    color={pnlColor(results.total_return_pct)}
                                    subtitle={`$${results.initial_balance} → $${results.final_balance}`} />
                                <KpiCard label="Win Rate" icon="🎯"
                                    value={`${results.win_rate}%`}
                                    color={rateColor(results.win_rate)}
                                    subtitle={`${results.wins}W / ${results.losses}L`} />
                                <KpiCard label="Sharpe Ratio" icon="📐" value={results.sharpe_ratio}
                                    color={results.sharpe_ratio > 1 ? '#00ff88' : '#ffa502'} />
                                <KpiCard label="Sortino Ratio" icon="📉" value={results.sortino_ratio}
                                    color={results.sortino_ratio > 1 ? '#00ff88' : '#ffa502'} />
                                <KpiCard label="Calmar Ratio" icon="⚖️" value={results.calmar_ratio}
                                    color={results.calmar_ratio > 1 ? '#00ff88' : '#ffa502'} />
                                <KpiCard label="Max Drawdown" icon="📉"
                                    value={`-${results.max_drawdown_pct}%`} color="#ff4757"
                                    subtitle={`${results.max_dd_duration} candle streak`} />
                                <KpiCard label="Profit Factor" icon="📊" value={results.profit_factor}
                                    color={results.profit_factor > 1.5 ? '#00ff88' : '#ffa502'} />
                                <KpiCard label="VaR (95%)" icon="⚠️" value={`${results.var_95}%`}
                                    color="#ffa502" subtitle="Value at Risk" />
                                <KpiCard label="Total Trades" icon="📈" value={results.total_trades}
                                    color="#00d4ff" subtitle={`Avg: ${results.avg_duration}`} />
                                <KpiCard label="Total P&L" icon="💵" value={`$${results.total_pnl}`}
                                    color={pnlColor(results.total_pnl)} />
                            </div>

                            {/* Equity Curve */}
                            <div className="glass-card" style={{ padding: '20px', marginBottom: '20px' }}>
                                <div style={{
                                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                                    marginBottom: '16px'
                                }}>
                                    <div style={{ fontWeight: '700', fontSize: '1.1rem' }}>📈 Equity Curve</div>
                                    <div style={{ display: 'flex', gap: '20px', fontSize: '0.75rem', color: '#606080' }}>
                                        <span><span style={{ color: '#00ff88' }}>━━</span> Equity</span>
                                        <span><span style={{ color: '#ff4757', opacity: 0.5 }}>▓▓</span> Drawdown</span>
                                    </div>
                                </div>
                                <EquityChart equity={results.equity_curve} drawdown={results.drawdown_curve} />
                            </div>

                            {/* Regime Stats */}
                            {results.regime_stats && (
                                <div style={{ marginBottom: '20px' }}>
                                    <div style={{ fontWeight: '700', fontSize: '1.1rem', marginBottom: '14px' }}>
                                        🏛️ Performance by Market Regime
                                    </div>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '14px' }}>
                                        {Object.entries(results.regime_stats).map(([regime, s]) => {
                                            const c = regime === 'BULL' ? '#00ff88' : regime === 'BEAR' ? '#ff4757' : '#00d4ff';
                                            const icon = regime === 'BULL' ? '🟢' : regime === 'BEAR' ? '🔴' : '🟡';
                                            return (
                                                <div key={regime} className="glass-card" style={{ border: `1px solid ${c}33`, padding: '18px' }}>
                                                    <div style={{ fontWeight: '700', color: c, marginBottom: '12px', fontSize: '1rem' }}>
                                                        {icon} {regime}
                                                    </div>
                                                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                                                        <div>
                                                            <div style={{ fontSize: '0.65rem', color: '#606080', letterSpacing: '1px' }}>TRADES</div>
                                                            <div style={{ fontFamily: 'JetBrains Mono', fontWeight: '600' }}>{s.trades}</div>
                                                        </div>
                                                        <div>
                                                            <div style={{ fontSize: '0.65rem', color: '#606080', letterSpacing: '1px' }}>WIN RATE</div>
                                                            <div style={{ fontFamily: 'JetBrains Mono', fontWeight: '600', color: rateColor(s.win_rate) }}>{s.win_rate}%</div>
                                                        </div>
                                                        <div>
                                                            <div style={{ fontSize: '0.65rem', color: '#606080', letterSpacing: '1px' }}>AVG PNL</div>
                                                            <div style={{ fontFamily: 'JetBrains Mono', fontWeight: '600', color: pnlColor(s.avg_pnl) }}>${s.avg_pnl}</div>
                                                        </div>
                                                        <div>
                                                            <div style={{ fontSize: '0.65rem', color: '#606080', letterSpacing: '1px' }}>TOTAL</div>
                                                            <div style={{ fontFamily: 'JetBrains Mono', fontWeight: '600', color: pnlColor(s.total_pnl) }}>${s.total_pnl}</div>
                                                        </div>
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                </div>
                            )}

                            {/* Monthly Returns */}
                            {results.monthly_returns?.length > 0 && (
                                <div>
                                    <div style={{ fontWeight: '700', fontSize: '1.1rem', marginBottom: '14px' }}>📅 Monthly Returns</div>
                                    <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
                                        <table>
                                            <thead>
                                                <tr>
                                                    <th>Month</th>
                                                    <th style={{ textAlign: 'right' }}>P&L</th>
                                                    <th style={{ textAlign: 'right' }}>Trades</th>
                                                    <th style={{ textAlign: 'right' }}>Win Rate</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {results.monthly_returns.map((m, i) => (
                                                    <tr key={i}>
                                                        <td style={{ fontFamily: 'JetBrains Mono' }}>{m.month}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', fontWeight: '600', color: pnlColor(m.pnl) }}>{m.pnl >= 0 ? '+' : ''}${m.pnl}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{m.trades}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', color: rateColor(m.win_rate) }}>{m.win_rate}%</td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    </div>
                                </div>
                            )}
                        </div>
                    )}

                    {/* ══════ VISUAL CHART (PHASE 5.3) ══════ */}
                    {activeTab === 'visual' && (
                        <div className="animate-fade-in glass-card" style={{ padding: '20px' }}>
                            <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <div style={{ fontWeight: '700', fontSize: '1.2rem' }}>
                                    Candlestick Execution Viewer <span style={{ color: '#00d4ff', fontSize: '0.9rem' }}>({symbol})</span>
                                </div>
                                <div style={{ fontSize: '0.8rem', color: '#606080' }}>
                                    <span style={{ color: '#00ff88' }}>▲</span> BUY &nbsp;&nbsp;&nbsp;
                                    <span style={{ color: '#ff4757' }}>▼</span> SELL (Loss) &nbsp;&nbsp;&nbsp;
                                    <span style={{ color: '#00d4ff' }}>▼</span> SELL (Profit)
                                </div>
                            </div>

                            {chartData.candles.length > 0 ? (
                                <TradingViewChart
                                    data={chartData.candles}
                                    markers={chartData.markers}
                                    colors={{
                                        backgroundColor: '#0a0a0f',
                                        textColor: '#a0a0c0',
                                        gridColor: 'rgba(255,255,255,0.05)',
                                        upColor: '#00ff88',
                                        downColor: '#ff4757'
                                    }}
                                />
                            ) : (
                                <div style={{ textAlign: 'center', padding: '60px', color: '#a0a0c0' }}>
                                    <div style={{ fontSize: '2rem', marginBottom: '10px' }}>⚠️</div>
                                    <div>No market data available for the visual chart.</div>
                                    <div style={{ fontSize: '0.8rem', marginTop: '6px' }}>Ensure the backend API returns `market_data` array.</div>
                                </div>
                            )}
                        </div>
                    )}

                    {/* ══════ TRADE LOG ══════ */}
                    {activeTab === 'trades' && (
                        <div className="animate-fade-in glass-card" style={{ padding: 0, overflow: 'auto', maxHeight: '600px' }}>
                            <table style={{ minWidth: '900px' }}>
                                <thead style={{ position: 'sticky', top: 0, background: '#12121f', zIndex: 5 }}>
                                    <tr>
                                        <th style={{ textAlign: 'center' }}>#</th>
                                        <th>Entry Time</th>
                                        <th>Exit Time</th>
                                        <th style={{ textAlign: 'right' }}>Entry $</th>
                                        <th style={{ textAlign: 'right' }}>Exit $</th>
                                        <th style={{ textAlign: 'right' }}>PnL</th>
                                        <th style={{ textAlign: 'right' }}>PnL %</th>
                                        <th style={{ textAlign: 'center' }}>Reason</th>
                                        <th style={{ textAlign: 'center' }}>Regime</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {(results.trades || []).map((t, i) => (
                                        <tr key={i}>
                                            <td style={{ textAlign: 'center', color: '#606080' }}>{i + 1}</td>
                                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.8rem' }}>{t.entry_time?.slice(0, 16)}</td>
                                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.8rem' }}>{t.exit_time?.slice(0, 16)}</td>
                                            <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>${t.entry_price}</td>
                                            <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>${t.exit_price}</td>
                                            <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', fontWeight: '600', color: pnlColor(t.pnl) }}>
                                                {t.pnl >= 0 ? '+' : ''}${t.pnl}
                                            </td>
                                            <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', color: pnlColor(t.pnl_pct) }}>
                                                {t.pnl_pct}%
                                            </td>
                                            <td style={{ textAlign: 'center' }}>
                                                <span className={t.reason === 'TAKE_PROFIT' ? 'badge-green badge' : t.reason === 'STOP_LOSS' ? 'pnl-negative' : 'badge-cyan badge'}
                                                    style={{ fontSize: '0.7rem' }}>
                                                    {t.reason}
                                                </span>
                                            </td>
                                            <td style={{ textAlign: 'center', fontSize: '0.8rem', color: t.regime === 'BULL' ? '#00ff88' : t.regime === 'BEAR' ? '#ff4757' : '#ffa502' }}>
                                                {t.regime === 'BULL' ? '🟢' : t.regime === 'BEAR' ? '🔴' : '🟡'} {t.regime}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}

                    {/* ══════ MONTE CARLO ══════ */}
                    {activeTab === 'monte-carlo' && (
                        <div className="animate-fade-in">
                            {!monteCarlo ? (
                                <div className="glass-card" style={{ textAlign: 'center', padding: '70px 20px' }}>
                                    <div style={{ fontSize: '3.5rem', marginBottom: '16px' }}>🎲</div>
                                    <div style={{ fontSize: '1.3rem', fontWeight: '700', marginBottom: '10px' }}>Monte Carlo Simulation</div>
                                    <p style={{ color: '#a0a0c0', maxWidth: '480px', margin: '0 auto 28px', lineHeight: 1.6 }}>
                                        Shuffle trade order <strong style={{ color: '#00d4ff' }}>1,000×</strong> to estimate drawdown distribution, ruin probability, and confidence bands.
                                    </p>
                                    <button className={loadingMC ? 'btn-glass' : 'btn-primary'}
                                        onClick={runMonteCarlo} disabled={loadingMC}
                                        style={{ padding: '14px 36px', fontSize: '1rem', fontWeight: '700' }}>
                                        {loadingMC ? '⏳ Simulating...' : '🎲 Run 1,000 Simulations'}
                                    </button>
                                </div>
                            ) : (
                                <>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '14px', marginBottom: '20px' }}>
                                        <KpiCard label="Median Max DD" icon="📊" value={`${monteCarlo.median_max_dd}%`} color="#ffa502" />
                                        <KpiCard label="95th Percentile DD" icon="⚠️" value={`${monteCarlo.p95_max_dd}%`} color="#ff4757" />
                                        <KpiCard label="99th Percentile DD" icon="💀" value={`${monteCarlo.p99_max_dd}%`} color="#ff4757" />
                                        <KpiCard label="Ruin Probability" icon="☠️"
                                            value={`${monteCarlo.ruin_probability}%`}
                                            color={monteCarlo.ruin_probability < 5 ? '#00ff88' : '#ff4757'}
                                            subtitle="50% capital loss" />
                                        <KpiCard label="Worst Case DD" icon="🔥" value={`${monteCarlo.worst_max_dd}%`} color="#ff4757" />
                                        <KpiCard label="Median Final $" icon="💰" value={`$${monteCarlo.median_final_balance}`} color="#00d4ff" />
                                        <KpiCard label="5th Pctl Final $" icon="📉" value={`$${monteCarlo.p5_final_balance}`} color="#ffa502" />
                                        <KpiCard label="95th Pctl Final $" icon="📈" value={`$${monteCarlo.p95_final_balance}`} color="#00ff88" />
                                    </div>
                                    <div className="glass-card" style={{ padding: '20px' }}>
                                        <div style={{ fontWeight: '700', marginBottom: '14px', fontSize: '1rem' }}>
                                            📊 Max Drawdown Distribution <span style={{ color: '#606080', fontWeight: '400', fontSize: '0.8rem' }}>({monteCarlo.simulations} simulations)</span>
                                        </div>
                                        <HistogramChart histogram={monteCarlo.histogram || []} />
                                    </div>
                                </>
                            )}
                        </div>
                    )}

                    {/* ══════ WALK-FORWARD ══════ */}
                    {activeTab === 'walk-forward' && (
                        <div className="animate-fade-in">
                            {!walkForward ? (
                                <div className="glass-card" style={{ textAlign: 'center', padding: '70px 20px' }}>
                                    <div style={{ fontSize: '3.5rem', marginBottom: '16px' }}>🔄</div>
                                    <div style={{ fontSize: '1.3rem', fontWeight: '700', marginBottom: '10px' }}>Walk-Forward Analysis</div>
                                    <p style={{ color: '#a0a0c0', maxWidth: '480px', margin: '0 auto 28px', lineHeight: 1.6 }}>
                                        Split data into <strong style={{ color: '#00d4ff' }}>5 windows</strong>. Optimize in-sample, validate out-of-sample. <strong style={{ color: '#00ff88' }}>Prevents overfitting</strong>.
                                    </p>
                                    <button className={loadingWF ? 'btn-glass' : 'btn-success'}
                                        onClick={runWalkForward} disabled={loadingWF}
                                        style={{ padding: '14px 36px', fontSize: '1rem', fontWeight: '700' }}>
                                        {loadingWF ? '⏳ Analyzing...' : '🔄 Run Walk-Forward (5 Windows)'}
                                    </button>
                                </div>
                            ) : (
                                <>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '14px', marginBottom: '20px' }}>
                                        <KpiCard label="Total OOS Return" icon="📈"
                                            value={`${walkForward.total_oos_return}%`}
                                            color={pnlColor(walkForward.total_oos_return)} />
                                        <KpiCard label="Windows Tested" icon="📊" value={walkForward.n_windows} color="#00d4ff" />
                                        <KpiCard label="Avg OOS Sharpe" icon="📐"
                                            value={walkForward.windows?.length ?
                                                (walkForward.windows.reduce((s, w) => s + w.oos_sharpe, 0) / walkForward.windows.length).toFixed(2) : 'N/A'}
                                            color="#00d4ff" />
                                    </div>

                                    <div className="glass-card" style={{ padding: 0, overflow: 'auto' }}>
                                        <table>
                                            <thead>
                                                <tr>
                                                    <th style={{ textAlign: 'center' }}>Window</th>
                                                    <th style={{ textAlign: 'right' }}>IS Candles</th>
                                                    <th style={{ textAlign: 'right' }}>OOS Candles</th>
                                                    <th style={{ textAlign: 'right' }}>Best SL</th>
                                                    <th style={{ textAlign: 'right' }}>Best TP</th>
                                                    <th style={{ textAlign: 'right' }}>IS Sharpe</th>
                                                    <th style={{ textAlign: 'right' }}>OOS Return</th>
                                                    <th style={{ textAlign: 'right' }}>OOS Win%</th>
                                                    <th style={{ textAlign: 'right' }}>OOS Trades</th>
                                                    <th style={{ textAlign: 'right' }}>OOS Sharpe</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {(walkForward.windows || []).map((w, i) => (
                                                    <tr key={i}>
                                                        <td style={{ textAlign: 'center', fontWeight: '600', color: '#00d4ff' }}>#{w.window}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{w.is_candles}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{w.oos_candles}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{(w.best_sl * 100).toFixed(1)}%</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{(w.best_tp * 100).toFixed(1)}%</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', color: pnlColor(w.is_sharpe) }}>{w.is_sharpe}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', fontWeight: '600', color: pnlColor(w.oos_return) }}>{w.oos_return}%</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', color: rateColor(w.oos_win_rate) }}>{w.oos_win_rate}%</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{w.oos_trades}</td>
                                                        <td style={{ textAlign: 'right', fontFamily: 'JetBrains Mono', fontWeight: '600', color: pnlColor(w.oos_sharpe) }}>{w.oos_sharpe}</td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    </div>
                                </>
                            )}
                        </div>
                    )}
                </>
            )}

            {/* NO RESULTS STATE */}
            {!results && !loading && (
                <div className="glass-card" style={{ textAlign: 'center', padding: '80px 20px' }}>
                    <div style={{ fontSize: '4rem', marginBottom: '16px', opacity: 0.8 }}>🧪</div>
                    <div style={{ fontSize: '1.4rem', fontWeight: '700', marginBottom: '12px' }}>
                        Configure & Run Your Backtest
                    </div>
                    <p style={{ color: '#a0a0c0', maxWidth: '500px', margin: '0 auto', lineHeight: 1.7 }}>
                        Select a symbol, strategy, and timeframe above, then hit{' '}
                        <strong style={{ color: '#00ff88' }}>Run Backtest</strong> to see full analytics including
                        equity curves, regime analysis, Monte Carlo simulations, and walk-forward validation.
                    </p>
                </div>
            )}

            {/* LOADING STATE */}
            {loading && (
                <div className="glass-card" style={{ textAlign: 'center', padding: '80px 20px' }}>
                    <div className="spinner" style={{ margin: '0 auto 20px', width: '50px', height: '50px' }} />
                    <div style={{ fontSize: '1.2rem', fontWeight: '600', color: '#00d4ff', marginBottom: '8px' }}>
                        Running Backtest...
                    </div>
                    <p style={{ color: '#606080' }}>
                        Testing {customSymbol || symbol} with {strategies.find(s => s.id === strategy)?.name || strategy} on {timeframe} ({days} days)
                    </p>
                </div>
            )}
        </div>
    );
}

export default BacktestEngine;
