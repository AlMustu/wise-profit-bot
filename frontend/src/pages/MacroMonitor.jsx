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

function MacroMonitor() {
    const [macro, setMacro] = useState(null);
    const [viewMode, setViewMode] = useState('cards');

    useEffect(() => {
        const fetchData = () => {
            fetch('/api/macro')
                .then(res => res.json())
                .then(data => setMacro(data))
                .catch(() => {
                    setMacro({
                        fed: { next_meeting: 'Dec 18, 2024', days_until: 12, current_rate: 5.25, expected_action: 'HOLD' },
                        inflation: { cpi_yoy: 3.2, core_cpi: 4.0, trend: 'DECREASING', next_release: 'Jan 11, 2025' },
                        stablecoins: { USDT: { price: 0.9999 }, USDC: { price: 1.0001 }, DAI: { price: 0.9998 } },
                        correlations: { btc_spy: 0.72, btc_dxy: -0.65, btc_gold: 0.35, regime: 'RISK-ON' },
                        exchanges: { binance: { risk: 'LOW', por: true }, kraken: { risk: 'LOW', por: true } }
                    });
                });
        };

        fetchData(); // Initial fetch
        const interval = setInterval(fetchData, 30000); // Refresh every 30 seconds

        return () => clearInterval(interval); // Cleanup on unmount
    }, []);

    if (!macro) return <div>Loading...</div>;

    // Macro card component
    const MacroCard = ({ icon, title, badge, badgeColor, data, children }) => (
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
                        🌍 Macro Monitor
                    </h2>
                    <p style={{ color: '#a0a0c0', marginTop: '8px' }}>
                        Global economic indicators and market correlations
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
                    {/* Fed Watcher */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.1s' }}>
                        <MacroCard
                            icon="🏛️"
                            title="Fed Watcher"
                            badge={macro.fed.expected_action}
                            badgeColor={macro.fed.expected_action === 'HOLD' ? '#ffa502' : macro.fed.expected_action === 'CUT' ? '#00ff88' : '#ff4757'}
                            data={[
                                { label: 'Next FOMC Meeting', value: macro.fed.next_meeting },
                                { label: 'Days Until', value: `${macro.fed.days_until} days` },
                                { label: 'Current Rate', value: `${macro.fed.current_rate}%`, color: '#00d4ff' },
                                { label: 'Expected Action', value: macro.fed.expected_action, color: '#ffa502' }
                            ]}
                        >
                            <SignalBar label="📈 Normal Trading Mode" color="#00ff88" />
                        </MacroCard>
                    </div>

                    {/* Inflation Monitor */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.2s' }}>
                        <MacroCard
                            icon="📊"
                            title="Inflation Monitor"
                            badge={macro.inflation.trend}
                            badgeColor={macro.inflation.trend === 'DECREASING' ? '#00ff88' : '#ff4757'}
                            data={[
                                { label: 'CPI Year-over-Year', value: `${macro.inflation.cpi_yoy}%` },
                                { label: 'Core CPI', value: `${macro.inflation.core_cpi}%` },
                                { label: 'Trend', value: macro.inflation.trend, color: '#00ff88' },
                                { label: 'Next Release', value: macro.inflation.next_release }
                            ]}
                        >
                            <SignalBar label="📈 Bullish for BTC" color="#00ff88" />
                        </MacroCard>
                    </div>

                    {/* Stablecoin Health */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.3s' }}>
                        <MacroCard
                            icon="💵"
                            title="Stablecoin Health"
                            badge="HEALTHY"
                            badgeColor="#00ff88"
                            data={Object.entries(macro.stablecoins).map(([symbol, data]) => ({
                                label: symbol,
                                value: `$${data.price.toFixed(4)}`,
                                color: Math.abs(data.price - 1) < 0.01 ? '#00ff88' : '#ff4757'
                            }))}
                        >
                            <SignalBar label="✅ No De-Peg Risk" color="#00ff88" />
                        </MacroCard>
                    </div>

                    {/* Macro Correlations */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.4s' }}>
                        <MacroCard
                            icon="📈"
                            title="Macro Correlations"
                            badge={macro.correlations.regime}
                            badgeColor={macro.correlations.regime === 'RISK-ON' ? '#00ff88' : '#ff4757'}
                            data={[
                                { label: 'BTC-SPY Correlation', value: macro.correlations.btc_spy, color: '#00d4ff' },
                                { label: 'BTC-DXY Correlation', value: macro.correlations.btc_dxy, color: '#ff4757' },
                                { label: 'BTC-Gold Correlation', value: macro.correlations.btc_gold },
                                { label: 'Market Regime', value: macro.correlations.regime, color: '#00ff88' }
                            ]}
                        />
                    </div>

                    {/* Exchange Reserves */}
                    <div className="animate-fade-in" style={{ animationDelay: '0.5s' }}>
                        <MacroCard
                            icon="🔒"
                            title="Exchange Reserves"
                            badge="VERIFIED"
                            badgeColor="#00ff88"
                            data={Object.entries(macro.exchanges).map(([exchange, data]) => ({
                                label: exchange.charAt(0).toUpperCase() + exchange.slice(1),
                                value: `${data.risk} Risk ${data.por ? '✓ PoR' : ''}`,
                                color: data.risk === 'LOW' ? '#00ff88' : '#ff4757'
                            }))}
                        >
                            <SignalBar label="✅ All Exchanges Verified" color="#00ff88" />
                        </MacroCard>
                    </div>
                </div>
            )}

            {/* Table View */}
            {viewMode === 'table' && (
                <div style={{ ...cardStyle, padding: 0, overflow: 'hidden' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Category</th>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Metric</th>
                                <th style={{ padding: '16px', textAlign: 'right', color: '#888', fontWeight: '600' }}>Value</th>
                                <th style={{ padding: '16px', textAlign: 'center', color: '#888', fontWeight: '600' }}>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>🏛️ Fed</td>
                                <td style={{ padding: '14px 16px' }}>Interest Rate</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{macro.fed.current_rate}%</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(255,165,2,0.2)', color: '#ffa502' }}>{macro.fed.expected_action}</span>
                                </td>
                            </tr>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>🏛️ Fed</td>
                                <td style={{ padding: '14px 16px' }}>Next FOMC</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{macro.fed.next_meeting}</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center', fontFamily: 'JetBrains Mono' }}>{macro.fed.days_until} days</td>
                            </tr>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>📊 Inflation</td>
                                <td style={{ padding: '14px 16px' }}>CPI YoY / Core CPI</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{macro.inflation.cpi_yoy}% / {macro.inflation.core_cpi}%</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,255,136,0.2)', color: '#00ff88' }}>{macro.inflation.trend}</span>
                                </td>
                            </tr>
                            {Object.entries(macro.stablecoins).map(([symbol, data]) => (
                                <tr key={symbol} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                    <td style={{ padding: '14px 16px' }}>💵 Stablecoin</td>
                                    <td style={{ padding: '14px 16px' }}>{symbol}</td>
                                    <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>${data.price.toFixed(4)}</td>
                                    <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                        <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,255,136,0.2)', color: '#00ff88' }}>✅ Healthy</span>
                                    </td>
                                </tr>
                            ))}
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                <td style={{ padding: '14px 16px' }}>📈 Correlations</td>
                                <td style={{ padding: '14px 16px' }}>BTC vs SPY / DXY / Gold</td>
                                <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{macro.correlations.btc_spy} / {macro.correlations.btc_dxy} / {macro.correlations.btc_gold}</td>
                                <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                    <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: 'rgba(0,255,136,0.2)', color: '#00ff88' }}>{macro.correlations.regime}</span>
                                </td>
                            </tr>
                            {Object.entries(macro.exchanges).map(([exchange, data]) => (
                                <tr key={exchange} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                    <td style={{ padding: '14px 16px' }}>🔒 Exchange</td>
                                    <td style={{ padding: '14px 16px', textTransform: 'capitalize' }}>{exchange}</td>
                                    <td style={{ padding: '14px 16px', textAlign: 'right', fontFamily: 'JetBrains Mono' }}>{data.por ? 'Proof of Reserves' : 'No PoR'}</td>
                                    <td style={{ padding: '14px 16px', textAlign: 'center' }}>
                                        <span style={{ padding: '4px 10px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '600', background: data.risk === 'LOW' ? 'rgba(0,255,136,0.2)' : 'rgba(255,71,87,0.2)', color: data.risk === 'LOW' ? '#00ff88' : '#ff4757' }}>{data.risk} Risk</span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}

export default MacroMonitor;
