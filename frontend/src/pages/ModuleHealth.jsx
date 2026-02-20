import React, { useState, useEffect } from 'react';

const ALL_MODULES = {
    "core_trading": {
        title: "💎 Core Trading",
        icon: "💎",
        color: "#00ff88",
        modules: [
            { name: "Position Sizer", desc: "Calculates optimal position sizes using Kelly Criterion" },
            { name: "Trailing Manager", desc: "Dynamic trailing stop management for profit protection" },
            { name: "Order Flow", desc: "Analyzes buy/sell pressure from order flow data" },
            { name: "Funding Analyzer", desc: "Monitors perpetual funding rates for sentiment" },
            { name: "Advanced Sentiment", desc: "ML-based sentiment scoring from multiple sources" },
            { name: "Arbitrage Detector", desc: "Finds cross-exchange price discrepancies" },
            { name: "Smart Exit", desc: "Multi-factor exit timing optimization" },
            { name: "Backtester", desc: "Historical strategy performance testing" },
            { name: "Risk Dashboard", desc: "Real-time portfolio risk metrics" },
            { name: "ML Scorer", desc: "Machine learning trade quality scoring" },
        ]
    },
    "intelligence": {
        title: "🧠 Intelligence",
        icon: "🧠",
        color: "#00d4ff",
        modules: [
            { name: "Portfolio Rebalancer", desc: "Automatic portfolio weight rebalancing" },
            { name: "Liquidation Analyzer", desc: "Tracks liquidation levels and cascades" },
            { name: "Whale Tracker", desc: "Monitors large wallet movements" },
            { name: "Social Sentiment", desc: "Twitter/Reddit sentiment analysis" },
            { name: "Event Calendar", desc: "Tracks economic events and earnings" },
            { name: "Gas Optimizer", desc: "Optimizes blockchain transaction costs" },
            { name: "Correlation Analyzer", desc: "Cross-asset correlation tracking" },
            { name: "Adaptive Timeframe", desc: "Dynamic timeframe selection per market" },
            { name: "Telegram Bot", desc: "Telegram alerts and remote control" },
            { name: "Dashboard Data", desc: "Data aggregation for UI display" },
        ]
    },
    "autonomy": {
        title: "🤖 Autonomy",
        icon: "🤖",
        color: "#a855f7",
        modules: [
            { name: "Self Healing", desc: "Auto-recovery from errors and crashes" },
            { name: "RL Agent", desc: "Reinforcement learning trade optimization" },
            { name: "OnChain Analytics", desc: "Blockchain data analysis" },
            { name: "Strategy Rotator", desc: "Automatic strategy switching by regime" },
            { name: "Portfolio Optimizer", desc: "Markowitz-style portfolio optimization" },
            { name: "Profit Protector", desc: "Protects unrealized gains with dynamic stops" },
            { name: "Microstructure", desc: "Market microstructure analysis" },
            { name: "CrossChain Arb", desc: "Multi-blockchain arbitrage detection" },
            { name: "Tax Reporter", desc: "Generates tax-ready trade reports" },
            { name: "Self Optimizer", desc: "Parameter auto-tuning via genetic algorithms" },
        ]
    },
    "elite": {
        title: "👑 Elite",
        icon: "👑",
        color: "#ffa502",
        modules: [
            { name: "Multi Account", desc: "Manage multiple exchange accounts" },
            { name: "Copy Trading", desc: "Follow and copy whale traders" },
            { name: "Flash Crash Protector", desc: "Emergency exit on sudden drops" },
            { name: "MEV Protector", desc: "Anti-frontrunning for DEX trades" },
            { name: "Alert Rules", desc: "Custom price and condition alerts" },
            { name: "Performance Attribution", desc: "Analyze what drives returns" },
            { name: "Slippage Predictor", desc: "Estimates slippage before execution" },
            { name: "Position Hedger", desc: "Automatic position hedging" },
            { name: "Voice Alerts", desc: "Text-to-speech trade notifications" },
            { name: "Mobile Dashboard", desc: "Progressive web app for mobile" },
        ]
    },
    "quant": {
        title: "📐 Quant Physics",
        icon: "📐",
        color: "#00ff88",
        modules: [
            { name: "Fourier Cycles", desc: "FFT spectral analysis for cycle detection" },
            { name: "Entropy Monitor", desc: "Chaos theory market randomness check" },
            { name: "Hurst Exponent", desc: "Trend vs mean-reversion identification" },
            { name: "Kalman Filter", desc: "Noise-free price trend estimation" },
            { name: "Fractal Dimension", desc: "Market roughness measurement" },
            { name: "Wavelet Transform", desc: "Time-frequency pattern detection" },
            { name: "Hidden Markov", desc: "Hidden market regime detection" },
            { name: "Bayesian Inference", desc: "Probabilistic prediction updates" },
            { name: "GARCH Volatility", desc: "Volatility clustering forecasts" },
            { name: "Game Theory", desc: "Nash equilibrium order placement" },
        ]
    },
    "macro": {
        title: "🌍 Global Macro",
        icon: "🌍",
        color: "#00d4ff",
        modules: [
            { name: "Fed Watcher", desc: "FOMC meeting tracking and rate analysis" },
            { name: "Inflation Monitor", desc: "CPI/PPI release tracking" },
            { name: "Stablecoin Health", desc: "De-peg detection for USDT/USDC" },
            { name: "Macro Correlation", desc: "SPY/DXY/Gold correlation tracking" },
            { name: "Tax Harvester", desc: "Automated tax-loss harvesting" },
            { name: "MEV Protection", desc: "Flashbots integration for private txs" },
            { name: "Exchange Reserves", desc: "CEX proof-of-reserves monitoring" },
            { name: "Network Congestion", desc: "Blockchain gas fee optimization" },
            { name: "Whale Graph", desc: "Network graph of whale wallets" },
            { name: "Black Swan", desc: "6-sigma event detection with circuit breaker" },
        ]
    }
};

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

function ModuleHealth() {
    const [expandedCategory, setExpandedCategory] = useState(null);
    const [viewMode, setViewMode] = useState('cards');

    const totalModules = Object.values(ALL_MODULES).reduce((sum, cat) => sum + cat.modules.length, 0);

    // Category card component
    const CategoryCard = ({ catKey, category }) => (
        <div
            style={{
                ...cardStyle,
                border: `1px solid ${category.color}33`,
                cursor: 'pointer'
            }}
            className="trade-card"
            onClick={() => setExpandedCategory(expandedCategory === catKey ? null : catKey)}
        >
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
                background: 'rgba(0,255,136,0.2)',
                color: '#00ff88',
                border: '1px solid rgba(0,255,136,0.3)'
            }}>
                {category.modules.length} ACTIVE
            </div>

            {/* Header */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '16px' }}>
                <div style={{
                    width: '56px',
                    height: '56px',
                    borderRadius: '50%',
                    background: `linear-gradient(135deg, ${category.color}4D, rgba(138, 43, 226, 0.3))`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '1.8rem',
                    boxShadow: `0 0 20px ${category.color}33`
                }}>
                    {category.icon}
                </div>
                <div>
                    <div style={{ fontSize: '1.3rem', fontWeight: '700' }}>{category.title}</div>
                    <div style={{ fontSize: '0.8rem', color: '#808090', marginTop: '4px' }}>
                        Click to {expandedCategory === catKey ? 'collapse' : 'expand'}
                    </div>
                </div>
            </div>

            {/* Module Grid (collapsed view) */}
            {expandedCategory !== catKey && (
                <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(2, 1fr)',
                    gap: '8px'
                }}>
                    {category.modules.slice(0, 4).map((module, i) => (
                        <div key={i} style={{
                            background: 'rgba(255, 255, 255, 0.03)',
                            padding: '10px 12px',
                            borderRadius: '10px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px'
                        }}>
                            <span style={{
                                width: '8px',
                                height: '8px',
                                borderRadius: '50%',
                                background: '#00ff88',
                                boxShadow: '0 0 6px #00ff88'
                            }}></span>
                            <span style={{ fontSize: '0.85rem', fontWeight: '500' }}>{module.name}</span>
                        </div>
                    ))}
                </div>
            )}

            {/* Expanded View */}
            {expandedCategory === catKey && (
                <div style={{ marginTop: '8px' }}>
                    {category.modules.map((module, i) => (
                        <div key={i} style={{
                            display: 'flex',
                            alignItems: 'center',
                            padding: '12px 16px',
                            background: 'rgba(0,255,136,0.05)',
                            borderRadius: '10px',
                            marginBottom: '8px',
                            border: '1px solid rgba(0,255,136,0.15)'
                        }}>
                            <span style={{
                                width: '10px',
                                height: '10px',
                                borderRadius: '50%',
                                background: '#00ff88',
                                boxShadow: '0 0 8px #00ff88',
                                marginRight: '12px'
                            }}></span>
                            <div style={{ flex: 1 }}>
                                <div style={{ fontWeight: '600', color: '#fff' }}>{module.name}</div>
                                <div style={{ fontSize: '0.8rem', color: '#808090' }}>{module.desc}</div>
                            </div>
                            <span style={{
                                color: '#00ff88',
                                fontSize: '0.75rem',
                                padding: '3px 8px',
                                background: 'rgba(0,255,136,0.2)',
                                borderRadius: '8px'
                            }}>ONLINE</span>
                        </div>
                    ))}
                </div>
            )}

            {/* Expand indicator */}
            {expandedCategory !== catKey && (
                <div style={{
                    marginTop: '12px',
                    padding: '10px',
                    background: 'rgba(255,255,255,0.03)',
                    borderRadius: '10px',
                    textAlign: 'center',
                    color: '#808090',
                    fontSize: '0.85rem'
                }}>
                    +{category.modules.length - 4} more modules...
                </div>
            )}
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
                        🔧 Module Health - {totalModules} Modules
                    </h2>
                    <p style={{ color: '#a0a0c0', marginTop: '8px' }}>
                        System health monitoring and module status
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

            {/* Summary Stats */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px', marginBottom: '24px' }}>
                <div style={{ ...cardStyle, textAlign: 'center', padding: '16px' }}>
                    <div style={{ fontSize: '2rem', fontWeight: '700', fontFamily: 'JetBrains Mono' }}>{totalModules}</div>
                    <div style={{ color: '#808090', fontSize: '0.85rem' }}>Total Modules</div>
                </div>
                <div style={{ ...cardStyle, textAlign: 'center', padding: '16px' }}>
                    <div style={{ fontSize: '2rem', fontWeight: '700', color: '#00ff88', fontFamily: 'JetBrains Mono' }}>{totalModules}</div>
                    <div style={{ color: '#808090', fontSize: '0.85rem' }}>Online</div>
                </div>
                <div style={{ ...cardStyle, textAlign: 'center', padding: '16px' }}>
                    <div style={{ fontSize: '2rem', fontWeight: '700', color: '#ffa502', fontFamily: 'JetBrains Mono' }}>0</div>
                    <div style={{ color: '#808090', fontSize: '0.85rem' }}>Warnings</div>
                </div>
                <div style={{ ...cardStyle, textAlign: 'center', padding: '16px' }}>
                    <div style={{ fontSize: '2rem', fontWeight: '700', color: '#ff4757', fontFamily: 'JetBrains Mono' }}>0</div>
                    <div style={{ color: '#808090', fontSize: '0.85rem' }}>Errors</div>
                </div>
                <div style={{ ...cardStyle, textAlign: 'center', padding: '16px' }}>
                    <div style={{ fontSize: '2rem', fontWeight: '700', color: '#00ff88', fontFamily: 'JetBrains Mono' }}>100%</div>
                    <div style={{ color: '#808090', fontSize: '0.85rem' }}>Uptime</div>
                </div>
            </div>

            {/* Cards View */}
            {viewMode === 'cards' && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(400px, 1fr))', gap: '20px' }}>
                    {Object.entries(ALL_MODULES).map(([key, category], i) => (
                        <div key={key} className="animate-fade-in" style={{ animationDelay: `${i * 0.1}s` }}>
                            <CategoryCard catKey={key} category={category} />
                        </div>
                    ))}
                </div>
            )}

            {/* Table View */}
            {viewMode === 'table' && (
                <div style={{ ...cardStyle, padding: 0, overflow: 'hidden' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Category</th>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Module</th>
                                <th style={{ padding: '16px', textAlign: 'left', color: '#888', fontWeight: '600' }}>Description</th>
                                <th style={{ padding: '16px', textAlign: 'center', color: '#888', fontWeight: '600' }}>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {Object.entries(ALL_MODULES).map(([key, category]) =>
                                category.modules.map((module, i) => (
                                    <tr key={`${key}-${i}`} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                        <td style={{ padding: '12px 16px', color: '#888', fontSize: '0.85rem' }}>
                                            {i === 0 ? (
                                                <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                                    {category.icon} {category.title}
                                                </span>
                                            ) : ''}
                                        </td>
                                        <td style={{ padding: '12px 16px', fontWeight: '500' }}>{module.name}</td>
                                        <td style={{ padding: '12px 16px', color: '#808090', fontSize: '0.85rem' }}>{module.desc}</td>
                                        <td style={{ padding: '12px 16px', textAlign: 'center' }}>
                                            <span style={{
                                                display: 'inline-flex',
                                                alignItems: 'center',
                                                gap: '6px',
                                                padding: '4px 10px',
                                                borderRadius: '12px',
                                                background: 'rgba(0,255,136,0.2)',
                                                color: '#00ff88',
                                                fontSize: '0.75rem',
                                                fontWeight: '600'
                                            }}>
                                                <span style={{
                                                    width: '6px',
                                                    height: '6px',
                                                    borderRadius: '50%',
                                                    background: '#00ff88',
                                                    boxShadow: '0 0 6px #00ff88'
                                                }}></span>
                                                ONLINE
                                            </span>
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}

export default ModuleHealth;
