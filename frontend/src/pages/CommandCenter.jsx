import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, AreaChart, Area, PieChart, Pie, Cell } from 'recharts';
import SwarmBoardroom from '../components/SwarmBoardroom';

function CommandCenter({ stats }) {
    const [signals, setSignals] = useState([]);
    const [equityData, setEquityData] = useState([]);
    const [activeMode, setActiveMode] = useState("Day Trading");
    const [currentTimeframe, setCurrentTimeframe] = useState("1h");
    const [modes, setModes] = useState({});
    const [livePrice, setLivePrice] = useState({ btc: 0, eth: 0, change: 0 });
    const [isLive, setIsLive] = useState(true);
    const [killing, setKilling] = useState(false);
    const refreshInterval = useRef(null);
    const { getToken } = useAuth();

    // Emergency Kill Switch Logic
    const handleKillAllTrades = async () => {
        if (!window.confirm("EMERGENCY KILL: Are you sure you want to market sell all active positions?")) return;
        setKilling(true);
        try {
            const token = await getToken();
            const res = await fetch('/api/kill-switch', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                }
            });
            const data = await res.json();
            if (res.ok) {
                alert(`SUCCESS: ${data.message} | Realized PnL: $${data.total_pnl}`);
            } else {
                alert(`ERROR: ${data.error || 'Failed to execute kill switch'}`);
            }
        } catch (e) {
            console.error("Kill switch error:", e);
            alert("Emergency abort failed: " + e.message);
        } finally {
            setKilling(false);
        }
    };

    // Manual Scan State
    const [scanSymbol, setScanSymbol] = useState("");
    const [scanResult, setScanResult] = useState(null);
    const [isScanning, setIsScanning] = useState(false);

    const handleManualScan = async () => {
        if (!scanSymbol) return;
        setIsScanning(true);
        setScanResult(null);
        try {
            const res = await fetch('/api/scan/manual', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ symbols: [scanSymbol.toUpperCase()] })
            });
            const data = await res.json();
            if (data.results && data.results.length > 0) {
                setScanResult(data.results[0]);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setIsScanning(false);
        }
    };

    // Animated counter for PnL
    const [displayPnl, setDisplayPnl] = useState(0);
    const targetPnl = stats?.total_pnl || 12847.53;

    useEffect(() => {
        // Animate PnL counter
        const diff = targetPnl - displayPnl;
        if (Math.abs(diff) > 0.01) {
            const timer = setTimeout(() => {
                setDisplayPnl(prev => prev + diff * 0.1);
            }, 50);
            return () => clearTimeout(timer);
        }
    }, [displayPnl, targetPnl]);

    // Fetch data on mount and set up refresh
    useEffect(() => {
        const fetchData = async () => {
            try {
                // Fetch signals
                const sigRes = await fetch('/api/signals');
                if (sigRes.ok) {
                    const sigData = await sigRes.json();
                    setSignals(sigData.slice(0, 5));
                }

                // Fetch equity curve
                const eqRes = await fetch('/api/equity');
                if (eqRes.ok) {
                    const eqData = await eqRes.json();
                    const chartData = eqData.dates?.map((date, i) => ({
                        date: date.slice(5),
                        value: eqData.values[i]
                    })) || [];
                    setEquityData(chartData);
                }

                // Fetch Trading Mode
                const modeRes = await fetch('/api/mode');
                if (modeRes.ok) {
                    const modeData = await modeRes.json();
                    setActiveMode(modeData.active_mode);
                    if (modeData.current_settings?.timeframe) {
                        setCurrentTimeframe(modeData.current_settings.timeframe);
                    }
                    setModes(modeData.available_modes || {});
                }

                // Fetch live prices (could use websocket in production)
                const priceRes = await fetch('/api/stats');
                if (priceRes.ok) {
                    const priceData = await priceRes.json();
                    setLivePrice({
                        btc: priceData.btc_price || 95000,
                        eth: priceData.eth_price || 3200,
                        change: priceData.btc_24h_change || 2.5
                    });
                }

                // Fetch bot status
                const token = await getToken();
                const headers = token ? { 'Authorization': `Bearer ${token}` } : {};

                const statusRes = await fetch('/api/bot/status', { headers });
                if (statusRes.ok) {
                    const statusData = await statusRes.json();
                    setIsLive(statusData.status === 'online');
                } else {
                    setIsLive(false);
                }
            } catch (err) {
                console.error("Fetch error:", err);
                setIsLive(false);
                // Set demo data
                generateDemoData();
            }
        };

        fetchData();
        // Refresh every 10 seconds
        refreshInterval.current = setInterval(fetchData, 10000);

        return () => clearInterval(refreshInterval.current);
    }, []);

    const generateDemoData = () => {
        // Demo signals
        setSignals([
            { time: new Date().toLocaleTimeString(), symbol: "BTC/USDT", signal: "BUY", price: 95234.56, score: 7.5, modules: "SMC + Hurst + Whale" },
            { time: new Date(Date.now() - 60000).toLocaleTimeString(), symbol: "ETH/USDT", signal: "BUY", price: 3245.23, score: 6.8, modules: "EMA + Fourier + ML" },
            { time: new Date(Date.now() - 180000).toLocaleTimeString(), symbol: "SOL/USDT", signal: "NEUTRAL", price: 142.56, score: 4.2, modules: "Ranging Market" },
        ]);

        // Demo equity
        const mockData = [];
        let value = 10000;
        for (let i = 0; i < 30; i++) {
            value += Math.random() * 500 - 100;
            mockData.push({ date: `Jan ${i + 1}`, value: Math.round(value) });
        }
        setEquityData(mockData);
    };

    const displayStats = stats || {
        total_pnl: 12847.53,
        daily_pnl: 523.12,
        win_rate: 73.5,
        open_positions: 3,
        max_drawdown: -4.2
    };

    const pieData = [
        { name: 'Technical', value: 30 },
        { name: 'Intelligence', value: 25 },
        { name: 'Quant', value: 20 },
        { name: 'Macro', value: 15 },
        { name: 'Sentiment', value: 10 },
    ];

    const COLORS = ['#00d4ff', '#8a2be2', '#00ff88', '#ff006e', '#ffa502'];

    const handleModeSwitch = (mode) => {
        fetch('/api/mode', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mode })
        })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    setActiveMode(mode);
                }
            });
    };

    const handleTimeframeSwitch = (tf) => {
        fetch('/api/timeframe', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ timeframe: tf })
        })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    setCurrentTimeframe(tf);
                }
            });
    };

    // Bot Control Handlers
    const handleStartBot = async () => {
        setKilling(true);
        try {
            const token = await getToken();
            const res = await fetch('/api/bot/start', {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await res.json();
            if (res.ok) {
                setIsLive(true);
            } else {
                alert('Failed to start bot: ' + (data.error || 'Unknown error'));
            }
        } catch (err) {
            alert('Error starting bot: ' + err.message);
        } finally {
            setKilling(false);
        }
    };

    const handleStopBot = async () => {
        setKilling(true);
        try {
            const token = await getToken();
            const res = await fetch('/api/bot/stop', {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await res.json();
            if (res.ok) {
                setIsLive(false);
            } else {
                alert('Failed to stop bot: ' + (data.error || 'Unknown error'));
            }
        } catch (err) {
            alert('Error stopping bot: ' + err.message);
        } finally {
            setKilling(false);
        }
    };

    return (
        <div className="animate-fade-in">
            {/* Header with Live Status */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                <div>
                    <h2 style={{
                        fontSize: '2rem',
                        fontWeight: '800',
                        background: 'linear-gradient(90deg, #00d4ff, #8a2be2)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        margin: 0
                    }}>
                        📊 Command Center
                    </h2>
                    <p style={{ color: '#a0a0c0', fontSize: '0.9rem', marginTop: '4px' }}>
                        Real-time trading intelligence dashboard
                    </p>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                    {/* Bot Controls */}
                    {isLive ? (
                        <button
                            className="btn"
                            style={{
                                background: 'rgba(255, 71, 87, 0.1)',
                                color: '#ff4757',
                                border: '1px solid rgba(255, 71, 87, 0.3)',
                                padding: '8px 16px',
                                gap: '8px'
                            }}
                            onClick={handleStopBot}
                            disabled={killing}
                        >
                            🛑 {killing ? 'Stopping...' : 'Stop Bot'}
                        </button>
                    ) : (
                        <button
                            className="btn btn-primary"
                            style={{
                                padding: '8px 16px',
                                gap: '8px'
                            }}
                            onClick={handleStartBot}
                            disabled={killing}
                        >
                            ▶️ {killing ? 'Starting...' : 'Start Bot'}
                        </button>
                    )}

                    {/* Live Indicator */}
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        background: isLive ? 'rgba(0, 255, 136, 0.1)' : 'rgba(255, 71, 87, 0.1)',
                        padding: '8px 16px',
                        borderRadius: '20px',
                        border: `1px solid ${isLive ? 'rgba(0, 255, 136, 0.3)' : 'rgba(255, 71, 87, 0.3)'}`
                    }}>
                        <span className={`status-dot ${isLive ? 'online' : 'offline'}`}></span>
                        <span style={{ color: isLive ? '#00ff88' : '#ff4757', fontWeight: '600' }}>
                            {isLive ? 'LIVE' : 'DEMO'}
                        </span>
                    </div>

                    {/* BTC Price Ticker */}
                    <div style={{
                        background: 'rgba(26, 26, 46, 0.8)',
                        padding: '8px 16px',
                        borderRadius: '12px',
                        border: '1px solid rgba(255, 255, 255, 0.1)',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '12px'
                    }}>
                        <span style={{ fontSize: '1.2rem' }}>₿</span>
                        <span style={{ fontFamily: 'JetBrains Mono', fontWeight: '600' }}>
                            ${livePrice.btc.toLocaleString()}
                        </span>
                        <span style={{
                            color: livePrice.change >= 0 ? '#00ff88' : '#ff4757',
                            fontSize: '0.85rem'
                        }}>
                            {livePrice.change >= 0 ? '↑' : '↓'} {Math.abs(livePrice.change).toFixed(2)}%
                        </span>
                    </div>

                    {/* Emergency Kill Switch */}
                    <button
                        onClick={handleKillAllTrades}
                        disabled={killing}
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            padding: '8px 18px',
                            borderRadius: '12px',
                            border: '1px solid rgba(255, 0, 0, 0.5)',
                            background: killing
                                ? 'rgba(255, 0, 0, 0.3)'
                                : 'linear-gradient(135deg, rgba(255, 0, 0, 0.2), rgba(180, 0, 0, 0.15))',
                            color: '#ff4444',
                            fontSize: '0.85rem',
                            fontWeight: '700',
                            cursor: killing ? 'wait' : 'pointer',
                            transition: 'all 0.3s ease',
                            letterSpacing: '0.5px',
                            animation: displayStats.open_positions > 0 ? 'pulse 2s infinite' : 'none'
                        }}
                        onMouseEnter={e => {
                            if (!killing) {
                                e.target.style.background = 'linear-gradient(135deg, rgba(255, 0, 0, 0.4), rgba(180, 0, 0, 0.3))';
                                e.target.style.borderColor = 'rgba(255, 0, 0, 0.8)';
                                e.target.style.boxShadow = '0 0 20px rgba(255, 0, 0, 0.4)';
                            }
                        }}
                        onMouseLeave={e => {
                            if (!killing) {
                                e.target.style.background = 'linear-gradient(135deg, rgba(255, 0, 0, 0.2), rgba(180, 0, 0, 0.15))';
                                e.target.style.borderColor = 'rgba(255, 0, 0, 0.5)';
                                e.target.style.boxShadow = 'none';
                            }
                        }}
                    >
                        {killing ? '⏳ Closing...' : '🛑 KILL ALL'}
                    </button>
                </div>
            </div>

            {/* Mode Selector */}
            <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '0.75rem', color: '#606080', marginBottom: '8px', letterSpacing: '1px' }}>
                    TRADING MODE
                </div>
                <div className="mode-selector" style={{ display: 'inline-flex' }}>
                    {["Ultra Scalping", "Scalping", "Day Trading", "Swing", "Investing"].map(mode => (
                        <button
                            key={mode}
                            onClick={() => handleModeSwitch(mode)}
                            className={`mode-btn ${activeMode === mode ? 'active' : ''}`}
                        >
                            {mode === 'Ultra Scalping' && '⚡ '}
                            {mode === 'Scalping' && '🔥 '}
                            {mode === 'Day Trading' && '📈 '}
                            {mode === 'Swing' && '🌊 '}
                            {mode === 'Investing' && '💎 '}
                            {mode}
                        </button>
                    ))}
                </div>
            </div>

            {/* Timeframe Selector */}
            <div style={{ marginBottom: '24px' }}>
                <div style={{ fontSize: '0.75rem', color: '#606080', marginBottom: '8px', letterSpacing: '1px' }}>
                    SCAN TIMEFRAME
                </div>
                <div className="mode-selector" style={{ display: 'inline-flex' }}>
                    {["1m", "5m", "15m", "1h", "4h", "1d"].map(tf => (
                        <button
                            key={tf}
                            onClick={() => handleTimeframeSwitch(tf)}
                            className={`mode-btn ${currentTimeframe === tf ? 'active' : ''}`}
                            style={{ minWidth: '60px' }}
                        >
                            {tf}
                        </button>
                    ))}
                </div>
                <span style={{
                    marginLeft: '16px',
                    color: '#a0a0c0',
                    fontSize: '0.85rem'
                }}>
                    Active: <span style={{ color: '#00d4ff', fontWeight: '600' }}>{activeMode}</span> @ <span style={{ color: '#00ff88', fontWeight: '600' }}>{currentTimeframe}</span>
                </span>
            </div>

            {/* Manual Scan Card */}
            <div className="glass-card" style={{ marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '16px', padding: '20px' }}>
                <div style={{ flex: 1 }}>
                    <h3 style={{ margin: '0 0 8px 0', fontSize: '1.1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        📡 Manual Intelligence
                    </h3>
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <input
                            type="text"
                            placeholder="SYMBOL (e.g. BTC/USDT)"
                            value={scanSymbol}
                            onChange={(e) => setScanSymbol(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleManualScan()}
                            style={{
                                background: 'rgba(0,0,0,0.2)',
                                border: '1px solid rgba(255,255,255,0.1)',
                                padding: '10px 16px',
                                borderRadius: '8px',
                                color: 'white',
                                fontFamily: 'JetBrains Mono',
                                flex: 1
                            }}
                        />
                        <button
                            onClick={handleManualScan}
                            disabled={isScanning}
                            className="btn-primary"
                            style={{
                                background: isScanning ? '#333' : 'linear-gradient(90deg, #00d4ff, #00ff88)',
                                color: '#000',
                                fontWeight: '700',
                                padding: '10px 24px',
                                borderRadius: '8px',
                                border: 'none',
                                cursor: isScanning ? 'wait' : 'pointer'
                            }}
                        >
                            {isScanning ? 'SCANNING...' : 'SCAN TARGET'}
                        </button>
                    </div>
                </div>

                {/* Scan Result Display */}
                {scanResult && (
                    <div style={{ flex: 1.5, borderLeft: '1px solid rgba(255,255,255,0.1)', paddingLeft: '20px' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                            <span style={{ fontSize: '1.2rem', fontWeight: '700' }}>{scanResult.symbol}</span>
                            <span className={`badge ${scanResult.signal === 'BUY' ? 'badge-green' : scanResult.signal === 'SELL' ? 'badge-red' : 'badge-gray'}`}>
                                {scanResult.signal}
                            </span>
                        </div>
                        <div style={{ display: 'flex', gap: '16px', fontSize: '0.9rem', color: '#ccc' }}>
                            <div>Score: <span style={{ color: '#00d4ff' }}>{scanResult.score.toFixed(1)}</span></div>
                            <div>Price: <span style={{ fontFamily: 'JetBrains Mono' }}>${scanResult.current_price}</span></div>
                        </div>
                        <div style={{ marginTop: '8px', fontSize: '0.85rem', color: '#a0a0c0' }}>
                            {scanResult.reason}
                        </div>
                    </div>
                )}
            </div>


            {/* Stats Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px', marginBottom: '24px' }}>
                {/* Total PnL */}
                <div className="metric-card">
                    <div className="metric-label">Total P&L</div>
                    <div className={`metric-value ${displayStats.total_pnl >= 0 ? 'positive' : 'negative'}`}
                        style={{ fontFamily: 'JetBrains Mono' }}>
                        {displayStats.total_pnl >= 0 ? '+' : ''}${displayPnl.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                </div>

                {/* Daily PnL */}
                <div className="metric-card">
                    <div className="metric-label">Today's P&L</div>
                    <div className={`metric-value ${displayStats.daily_pnl >= 0 ? 'positive' : 'negative'}`}
                        style={{ fontFamily: 'JetBrains Mono' }}>
                        {displayStats.daily_pnl >= 0 ? '+' : ''}${displayStats.daily_pnl.toLocaleString()}
                    </div>
                </div>

                {/* Win Rate */}
                <div className="metric-card">
                    <div className="metric-label">Win Rate</div>
                    <div className="metric-value" style={{ fontFamily: 'JetBrains Mono' }}>
                        {displayStats.win_rate}%
                    </div>
                    <div style={{
                        width: '100%',
                        height: '4px',
                        background: 'rgba(255,255,255,0.1)',
                        borderRadius: '2px',
                        marginTop: '8px',
                        overflow: 'hidden'
                    }}>
                        <div style={{
                            width: `${displayStats.win_rate}%`,
                            height: '100%',
                            background: 'linear-gradient(90deg, #00ff88, #00d4ff)',
                            borderRadius: '2px',
                            transition: 'width 1s ease'
                        }}></div>
                    </div>
                </div>

                {/* Open Positions */}
                <div className="metric-card">
                    <div className="metric-label">Open Positions</div>
                    <div className="metric-value" style={{ fontFamily: 'JetBrains Mono' }}>
                        {displayStats.open_positions}
                    </div>
                </div>

                {/* Max Drawdown */}
                <div className="metric-card">
                    <div className="metric-label">Max Drawdown</div>
                    <div className="metric-value negative" style={{ fontFamily: 'JetBrains Mono' }}>
                        {displayStats.max_drawdown}%
                    </div>
                </div>
            </div>

            {/* Charts Row */}
            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '20px', marginBottom: '24px' }}>
                {/* Equity Chart */}
                <div className="glass-card">
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                        <h3 style={{ margin: 0, fontSize: '1.1rem' }}>📈 Equity Curve</h3>
                        <span className="badge badge-green">+{((equityData[equityData.length - 1]?.value / 10000 - 1) * 100 || 0).toFixed(1)}%</span>
                    </div>
                    <ResponsiveContainer width="100%" height={200}>
                        <AreaChart data={equityData}>
                            <defs>
                                <linearGradient id="equityGradient" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="#00d4ff" stopOpacity={0.3} />
                                    <stop offset="95%" stopColor="#00d4ff" stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <XAxis dataKey="date" stroke="#606080" fontSize={11} />
                            <YAxis stroke="#606080" fontSize={11} domain={['dataMin - 500', 'dataMax + 500']} tickFormatter={v => `$${(v / 1000).toFixed(0)}k`} />
                            <Tooltip
                                contentStyle={{ background: '#1a1a2e', border: '1px solid #333', borderRadius: '8px' }}
                                formatter={(value) => [`$${value.toLocaleString()}`, 'Balance']}
                            />
                            <Area type="monotone" dataKey="value" stroke="#00d4ff" strokeWidth={2} fill="url(#equityGradient)" />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>

                {/* Module Distribution */}
                <div className="glass-card">
                    <h3 style={{ margin: '0 0 16px 0', fontSize: '1.1rem' }}>🧠 Signal Sources</h3>
                    <ResponsiveContainer width="100%" height={200}>
                        <PieChart>
                            <Pie
                                data={pieData}
                                innerRadius={50}
                                outerRadius={80}
                                paddingAngle={3}
                                dataKey="value"
                            >
                                {pieData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                ))}
                            </Pie>
                            <Tooltip
                                contentStyle={{ background: '#1a1a2e', border: '1px solid #333', borderRadius: '8px' }}
                            />
                        </PieChart>
                    </ResponsiveContainer>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', justifyContent: 'center' }}>
                        {pieData.map((entry, i) => (
                            <span key={entry.name} style={{
                                fontSize: '0.7rem',
                                color: COLORS[i],
                                display: 'flex',
                                alignItems: 'center',
                                gap: '4px'
                            }}>
                                <span style={{ width: '8px', height: '8px', background: COLORS[i], borderRadius: '50%' }}></span>
                                {entry.name}
                            </span>
                        ))}
                    </div>
                </div>
            </div>

            {/* Phase 9.4: Swarm Boardroom (Full Width) */}
            <div className="mb-6 h-[450px]">
                <SwarmBoardroom />
            </div>

            {/* Signal Feed */}
            <div className="glass-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                    <h3 style={{ margin: 0, fontSize: '1.1rem' }}>🎯 Live Signal Feed</h3>
                    <span style={{ color: '#a0a0c0', fontSize: '0.85rem' }}>
                        Last updated: {new Date().toLocaleTimeString()}
                    </span>
                </div>

                <table style={{ width: '100%' }}>
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>Symbol</th>
                            <th>Signal</th>
                            <th>Price</th>
                            <th>Score</th>
                            <th>Sources</th>
                        </tr>
                    </thead>
                    <tbody>
                        {signals.map((sig, i) => (
                            <tr key={i} className="animate-fade-in" style={{ animationDelay: `${i * 0.1}s` }}>
                                <td style={{ fontFamily: 'JetBrains Mono', color: '#606080' }}>{sig.time}</td>
                                <td style={{ fontWeight: '600' }}>{sig.symbol}</td>
                                <td>
                                    <span className={sig.signal === 'BUY' ? 'pnl-positive' : sig.signal === 'SELL' ? 'pnl-negative' : 'badge badge-cyan'}>
                                        {sig.signal}
                                    </span>
                                </td>
                                <td style={{ fontFamily: 'JetBrains Mono' }}>${sig.price?.toLocaleString()}</td>
                                <td>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                        <div style={{
                                            width: '40px',
                                            height: '4px',
                                            background: 'rgba(255,255,255,0.1)',
                                            borderRadius: '2px',
                                            overflow: 'hidden'
                                        }}>
                                            <div style={{
                                                width: `${(sig.score / 10) * 100}%`,
                                                height: '100%',
                                                background: sig.score >= 6 ? '#00ff88' : sig.score >= 4 ? '#ffa502' : '#ff4757',
                                                borderRadius: '2px'
                                            }}></div>
                                        </div>
                                        <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.85rem' }}>{sig.score}</span>
                                    </div>
                                </td>
                                <td style={{ color: '#a0a0c0', fontSize: '0.85rem' }}>{sig.modules}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Mode Info Card */}
            {modes[activeMode] && (
                <div className="glass-card" style={{ marginTop: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                            <span className="badge badge-purple">{activeMode}</span>
                            <span className="badge badge-cyan">{currentTimeframe}</span>
                        </div>
                        <p style={{ color: '#a0a0c0', margin: 0, fontSize: '0.9rem' }}>
                            {modes[activeMode]?.DESCRIPTION || "Optimized trading parameters active"}
                        </p>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                        <div style={{ fontSize: '0.8rem', color: '#606080' }}>Risk per trade</div>
                        <div style={{ fontSize: '1.2rem', fontWeight: '700', color: '#00d4ff' }}>
                            ${modes[activeMode]?.RISK_PER_TRADE || 25}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default CommandCenter;
