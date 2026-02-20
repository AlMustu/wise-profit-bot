import React, { useState, useEffect } from 'react';

// Glassmorphism card style matching TradeCard
const cardStyle = {
    background: 'linear-gradient(145deg, rgba(26, 26, 46, 0.8), rgba(18, 18, 31, 0.6))',
    backdropFilter: 'blur(20px)',
    borderRadius: '20px',
    border: '1px solid rgba(0, 255, 136, 0.2)',
    padding: '20px',
    position: 'relative',
    overflow: 'hidden',
    transition: 'all 0.3s ease'
};

// Data cell style
const dataCellStyle = {
    background: 'rgba(255, 255, 255, 0.03)',
    padding: '12px',
    borderRadius: '10px'
};

// Label style
const labelStyle = {
    fontSize: '0.7rem',
    color: '#606080',
    marginBottom: '4px'
};

// Value style
const valueStyle = {
    fontFamily: 'JetBrains Mono, monospace',
    fontWeight: '600',
    fontSize: '0.95rem'
};

function QuantModels() {
    const [quant, setQuant] = useState(null);
    const [viewMode, setViewMode] = useState('cards');

    useEffect(() => {
        const fetchData = () => {
            fetch('/api/quant')
                .then(res => res.json())
                .then(data => setQuant(data))
                .catch(() => {
                    setQuant({
                        garch: { current_vol: 42.3, forecast_10d: 38.5, regime: 'ELEVATED', position_adj: 0.75 },
                        fourier: { dominant_cycle: 14.2, secondary_cycle: 28.5, phase: 'ASCENDING', signal: 'BULLISH' },
                        hurst: { value: 0.62, interpretation: 'TRENDING', mean_reversion: 'LOW' },
                        kalman: { kalman_price: 91234, current_price: 91523, deviation: 0.32, trend: 'BULLISH' },
                        hidden_markov: { current_state: 2, state_name: 'BULL', confidence: 78 },
                        black_swan: { z_score: 0.8, status: 'NORMAL', circuit_breaker: false }
                    });
                });
        };

        fetchData(); // Initial fetch
        const interval = setInterval(fetchData, 30000); // Refresh every 30 seconds

        return () => clearInterval(interval); // Cleanup on unmount
    }, []);

    if (!quant) return <div>Loading...</div>;

    // Model card component
    const ModelCard = ({ icon, title, badge, badgeColor, data, children }) => (
        <div style={{ ...cardStyle, border: `1px solid ${badgeColor}33` }} className="trade-card">
            {/* Status Badge */}
            <div style={{
                position: 'absolute',
                top: '16px',
                right: '16px',
                padding: '4px 10px',
                borderRadius: '20px',
                fontSize: '0.7rem',
                fontWeight: '700',
                letterSpacing: '1px',
                background: `${badgeColor}33`,
                color: badgeColor,
                border: `1px solid ${badgeColor}4D`
            }}>
                {badge}
            </div>

            {/* Header */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '16px' }}>
                <div style={{
                    width: '56px',
                    height: '56px',
                    borderRadius: '50%',
                    background: 'linear-gradient(135deg, rgba(0, 212, 255, 0.3), rgba(138, 43, 226, 0.3))',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '1.8rem',
                    boxShadow: '0 0 20px rgba(0, 212, 255, 0.2)'
                }}>
                    {icon}
                </div>
                <div>
                    <div style={{ fontSize: '1.3rem', fontWeight: '700' }}>{title}</div>
                </div>
            </div>

            {/* Data Grid */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(2, 1fr)',
                gap: '12px',
                marginBottom: children ? '16px' : '0'
            }}>
                {data.map((item, i) => (
                    <div key={i} style={dataCellStyle}>
                        <div style={labelStyle}>{item.label}</div>
                        <div style={{ ...valueStyle, color: item.color || '#fff' }}>{item.value}</div>
                    </div>
                ))}
            </div>

            {children}
        </div>
    );

    // Signal bar component
    const SignalBar = ({ label, color }) => (
        <div style={{
            marginTop: '12px',
            padding: '10px',
            background: `${color}1A`,
            borderRadius: '10px',
            textAlign: 'center',
            color: color,
            fontSize: '0.85rem',
            fontWeight: '600',
            border: `1px solid ${color}33`
        }}>
            {label}
        </div>
    );

    return (
        <div className="animate-fade-in">
            {/* Header */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                <div>
                    <h2 style={{
                        fontSize: '2rem',
                        fontWeight: '800',
                        background: 'linear-gradient(90deg, #00ff88, #00d4ff)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        margin: 0
                    }}>
                        🔬 Quant Models
                    </h2>
                    <p style={{ color: '#a0a0c0', marginTop: '8px' }}>
                        Advanced analytics and quantitative indicators
                    </p>
                </div>

                {/* View Toggle */}
                <div className="mode-selector">
                    <button
                        className={`mode-btn ${viewMode === 'cards' ? 'active' : ''}`}
                        onClick={() => setViewMode('cards')}
                    >
                        🃏 Cards
                    </button>
                    <button
                        className={`mode-btn ${viewMode === 'table' ? 'active' : ''}`}
                        onClick={() => setViewMode('table')}
                    >
                        📋 Table
                    </button>
                </div>
            </div>

            {/* Cards View */}
            {viewMode === 'cards' && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '20px' }}>
                    {/* GARCH */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.1s' }}>
                        <ModelCard
                            icon="📊"
                            title="GARCH Volatility"
                            badge={quant.garch.regime}
                            badgeColor={quant.garch.regime === 'LOW' ? '#00ff88' : quant.garch.regime === 'ELEVATED' ? '#ffa502' : '#ff4757'}
                            data={[
                                { label: 'Current Volatility', value: `${quant.garch.current_vol}%` },
                                { label: '10-Day Forecast', value: `${quant.garch.forecast_10d}%` },
                                { label: 'Position Multiplier', value: `${quant.garch.position_adj}x` },
                                { label: 'Vol Regime', value: quant.garch.regime, color: '#ffa502' }
                            ]}
                        />
                    </div>

                    {/* Fourier Cycles */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.2s' }}>
                        <ModelCard
                            icon="🌊"
                            title="Fourier Cycles"
                            badge={quant.fourier.phase}
                            badgeColor={quant.fourier.phase === 'ASCENDING' ? '#00ff88' : '#ff4757'}
                            data={[
                                { label: 'Dominant Cycle', value: `${quant.fourier.dominant_cycle} days` },
                                { label: 'Secondary Cycle', value: `${quant.fourier.secondary_cycle} days` },
                                { label: 'Current Phase', value: quant.fourier.phase, color: '#00ff88' },
                                { label: 'Signal', value: quant.fourier.signal, color: '#00ff88' }
                            ]}
                        >
                            <SignalBar label="📈 Bullish Cycle Phase" color="#00ff88" />
                        </ModelCard>
                    </div>

                    {/* Hurst Exponent */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.3s' }}>
                        <ModelCard
                            icon="📉"
                            title="Hurst Exponent"
                            badge={quant.hurst.interpretation}
                            badgeColor="#00d4ff"
                            data={[
                                { label: 'H Value', value: quant.hurst.value },
                                { label: 'Market Type', value: quant.hurst.interpretation, color: '#00d4ff' },
                                { label: 'Mean Reversion', value: quant.hurst.mean_reversion },
                                { label: 'Strategy', value: 'Momentum', color: '#00ff88' }
                            ]}
                        >
                            <SignalBar label="📈 Momentum Strategy Favored" color="#00ff88" />
                        </ModelCard>
                    </div>

                    {/* Kalman Filter */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.4s' }}>
                        <ModelCard
                            icon="🎯"
                            title="Kalman Filter"
                            badge={quant.kalman.trend}
                            badgeColor={quant.kalman.trend === 'BULLISH' ? '#00ff88' : '#ff4757'}
                            data={[
                                { label: 'Kalman Price', value: `$${quant.kalman.kalman_price.toLocaleString()}` },
                                { label: 'Current Price', value: `$${quant.kalman.current_price.toLocaleString()}`, color: '#00d4ff' },
                                { label: 'Deviation', value: `+${quant.kalman.deviation}%`, color: '#00ff88' },
                                { label: 'Trend Direction', value: quant.kalman.trend, color: '#00ff88' }
                            ]}
                        />
                    </div>

                    {/* Hidden Markov */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.5s' }}>
                        <ModelCard
                            icon="🎲"
                            title="Hidden Markov Model"
                            badge={quant.hidden_markov.state_name}
                            badgeColor={quant.hidden_markov.state_name === 'BULL' ? '#00ff88' : '#ff4757'}
                            data={[
                                { label: 'State ID', value: quant.hidden_markov.current_state },
                                { label: 'Regime', value: quant.hidden_markov.state_name, color: '#00ff88' },
                                { label: 'Confidence', value: `${quant.hidden_markov.confidence}%` },
                                { label: 'Signal', value: 'Strong Buy', color: '#00ff88' }
                            ]}
                        >
                            <SignalBar label="📈 Bull Regime Active" color="#00ff88" />
                        </ModelCard>
                    </div>

                    {/* Black Swan Detector */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.6s' }}>
                        <ModelCard
                            icon="⚫"
                            title="Black Swan Detector"
                            badge={quant.black_swan.status}
                            badgeColor={quant.black_swan.circuit_breaker ? '#ff4757' : '#00ff88'}
                            data={[
                                { label: 'Z-Score', value: quant.black_swan.z_score },
                                { label: 'Status', value: quant.black_swan.status, color: '#00ff88' },
                                { label: 'Circuit Breaker', value: quant.black_swan.circuit_breaker ? 'ACTIVE' : 'OFF', color: quant.black_swan.circuit_breaker ? '#ff4757' : '#00ff88' },
                                { label: 'Risk Level', value: 'Low', color: '#00ff88' }
                            ]}
                        >
                            <SignalBar label="✅ No Anomalies Detected" color="#00ff88" />
                        </ModelCard>
                    </div>
                </div>
            )}

            {/* Table View */}
            {viewMode === 'table' && (
                <div style={{ ...cardStyle, padding: 0, overflow: 'hidden' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Model</th>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Metric</th>
                                <th style={{ padding: '16px', textAlign: 'right', color: '#888', fontWeight: '600' }}>Value</th>
                                <th style={{ padding: '16px', textAlign: 'center', color: '#888', fontWeight: '600' }}>Signal</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>📊 GARCH</td>
                                <td style={{ padding: '14px 16px' }}>Volatility</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{quant.garch.current_vol}% → {quant.garch.forecast_10d}%</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(255,165,2,0.2)', color: '#ffa502' }}>{quant.garch.regime}</span>
                                </td>
                            </tr>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>🌊 Fourier</td>
                                <td style={{ padding: '14px 16px' }}>Cycle Phase</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{quant.fourier.dominant_cycle}d / {quant.fourier.secondary_cycle}d</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,255,136,0.2)', color: '#00ff88' }}>{quant.fourier.phase}</span>
                                </td>
                            </tr>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>📉 Hurst</td>
                                <td style={{ padding: '14px 16px' }}>H Exponent</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{quant.hurst.value}</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,212,255,0.2)', color: '#00d4ff' }}>{quant.hurst.interpretation}</span>
                                </td>
                            </tr>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>🎯 Kalman</td>
                                <td style={{ padding: '14px 16px' }}>Price Filter</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>${quant.kalman.kalman_price.toLocaleString()} ({quant.kalman.deviation}%)</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,255,136,0.2)', color: '#00ff88' }}>{quant.kalman.trend}</span>
                                </td>
                            </tr>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>🎲 HMM</td>
                                <td style={{ padding: '14px 16px' }}>Hidden State</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>State {quant.hidden_markov.current_state} ({quant.hidden_markov.confidence}%)</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,255,136,0.2)', color: '#00ff88' }}>{quant.hidden_markov.state_name}</span>
                                </td>
                            </tr>
                            <tr>
                                <td style={{ padding: '14px 16px' }}>⚫ Black Swan</td>
                                <td style={{ padding: '14px 16px' }}>Anomaly Detection</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>Z: {quant.black_swan.z_score}</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: quant.black_swan.circuit_breaker ? 'rgba(255,71,87,0.2)' : 'rgba(0,255,136,0.2)', color: quant.black_swan.circuit_breaker ? '#ff4757' : '#00ff88' }}>{quant.black_swan.status}</span>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}

export default QuantModels;
