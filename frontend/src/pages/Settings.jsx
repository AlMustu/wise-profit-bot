import React, { useState, useEffect } from 'react';

function Settings() {
    const [config, setConfig] = useState({
        // API
        exchange: 'binance',
        api_key: '',
        api_secret: '',
        testnet: true,
        dry_run: true,

        // Scanner
        auto_scan_top_symbols: true,
        scan_limit: 200,
        scan_min_price: 0.0,
        scan_max_price: 1000000.0,
        quote_currency: 'USDT',

        // Strategy Basics
        min_confluence: 2,
        weight_ema: 1.0,
        weight_rsi: 1.0,

        // Risk
        stop_loss_pct: 0.02,
        take_profit_pct: 0.05,

        // --- STRATEGY MODULE TOGGLES ---
        strategy_smc: true,
        strategy_patterns: true,
        strategy_divergence: true,
        strategy_harmonics: false,
        strategy_astro: false,
        strategy_liquidation: true,
        strategy_funding: true,
        strategy_snr: true,
        strategy_volume: true,

        // --- PHASE 7 EXOTIC TOGGLES ---
        strategy_airdrop: false,
        strategy_memecoin: false,
        strategy_lending: true,
        strategy_prediction: false,

        // --- PHASE 8 INTELLIGENCE TOGGLES ---
        enable_news_aggregator: true,
        enable_macro_dashboard: true,
        enable_smart_alerts: true,

        // --- PHASE 9 SWARM AGENT TOGGLES ---
        enable_risk_officer: true,
        enable_alpha_analyst: true,
        enable_execution_agent: true,

        // --- WEIGHTS ---
        weight_institutional: 2.0,
        weight_astro: 1.0
    });

    const [saved, setSaved] = useState(false);
    const [loading, setLoading] = useState(true);
    const [showSecret, setShowSecret] = useState(false);
    const [testResult, setTestResult] = useState(null);
    const [testing, setTesting] = useState(false);

    useEffect(() => {
        // Load existing config
        fetch('/api/config')
            .then(res => res.json())
            .then(data => {
                if (data) {
                    // Map API response keys to state keys if needed
                    // For now assuming 1:1 mapping or manual mapping below
                    setConfig(prev => ({
                        ...prev,
                        ...data,
                        api_secret: data.api_secret ? '••••••••••••••••' : ''
                    }));
                }
                setLoading(false);
            })
            .catch(() => setLoading(false));
    }, []);

    const handleSave = async () => {
        try {
            const response = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(config)
            });

            if (response.ok) {
                setSaved(true);
                setTimeout(() => setSaved(false), 3000);
            }
        } catch (error) {
            console.error('Failed to save config:', error);
        }
    };

    const runIntegrationTests = async () => {
        setTesting(true);
        setTestResult(null);
        try {
            const res = await fetch('/api/test/integration', { method: 'POST' });
            const data = await res.json();
            setTestResult(data);
        } catch (e) {
            setTestResult({ success: false, output: "Network Error" });
        }
        setTesting(false);
    };

    if (loading) return <div style={{ textAlign: 'center', padding: '50px' }}>Loading settings...</div>;

    return (
        <div>
            <h2 style={{ marginBottom: '24px', fontSize: '1.5rem' }}>⚙️ Global Configuration</h2>

            {saved && (
                <div style={{ background: 'rgba(0,255,136,0.1)', border: '1px solid #00ff88', borderRadius: '8px', padding: '12px', marginBottom: '16px', color: '#00ff88' }}>
                    ✓ Configuration saved successfully!
                </div>
            )}

            <div className="grid-2">
                {/* 1. API & Exchange */}
                <div className="panel">
                    <div className="panel-header">
                        <h3 className="panel-title">🏦 Exchange & API</h3>
                    </div>
                    <div className="form-group" style={{ marginBottom: '15px' }}>
                        <label className="label">Exchange</label>
                        <select
                            className="input"
                            value={config.exchange}
                            onChange={e => setConfig({ ...config, exchange: e.target.value })}
                        >
                            <option value="binance">Binance</option>
                            <option value="binanceusdm">Binance Futures</option>
                            <option value="bybit">Bybit</option>
                        </select>
                    </div>
                    <div className="form-group" style={{ marginBottom: '15px' }}>
                        <label className="label">API Key</label>
                        <input className="input" type="text" value={config.api_key} onChange={e => setConfig({ ...config, api_key: e.target.value })} />
                    </div>
                    <div className="form-group" style={{ marginBottom: '15px' }}>
                        <label className="label">API Secret</label>
                        <div style={{ position: 'relative' }}>
                            <input
                                className="input"
                                type={showSecret ? "text" : "password"}
                                value={config.api_secret}
                                onChange={e => setConfig({ ...config, api_secret: e.target.value })}
                            />
                            <button onClick={() => setShowSecret(!showSecret)} style={{ position: 'absolute', right: 5, top: 5, background: 'none', border: 'none', cursor: 'pointer' }}>👁️</button>
                        </div>
                    </div>
                    <div className="form-group">
                        <label className="checkbox-label">
                            <input type="checkbox" checked={config.dry_run} onChange={e => setConfig({ ...config, dry_run: e.target.checked })} />
                            Dry Run Mode (Paper Trading)
                        </label>
                    </div>
                    {config.dry_run && (
                        <div className="form-group" style={{ marginTop: '10px' }}>
                            <label className="label">💵 Paper Balance ($)</label>
                            <input
                                className="input"
                                type="number"
                                min="100"
                                max="1000000"
                                step="100"
                                value={config.paper_balance || 1000}
                                onChange={e => setConfig({ ...config, paper_balance: parseFloat(e.target.value) })}
                            />
                            <small style={{ color: 'var(--text-secondary)', fontSize: '0.75rem' }}>Simulated balance for paper trading mode</small>
                        </div>
                    )}
                    <div className="form-group" style={{ marginTop: '15px' }}>
                        <label className="label">💰 Trade Amount ($)</label>
                        <input
                            className="input"
                            type="number"
                            min="10"
                            max="10000"
                            step="10"
                            value={config.risk_per_trade || 50}
                            onChange={e => setConfig({ ...config, risk_per_trade: parseFloat(e.target.value) })}
                        />
                        <small style={{ color: 'var(--text-secondary)', fontSize: '0.75rem' }}>Amount in $ per trade (default: $50)</small>
                    </div>
                </div>

                {/* 2. Scanner Settings */}
                <div className="panel">
                    <div className="panel-header">
                        <h3 className="panel-title">📡 Scanner Configuration</h3>
                    </div>
                    <div className="form-group">
                        <label className="checkbox-label">
                            <input type="checkbox" checked={config.auto_scan_top_symbols} onChange={e => setConfig({ ...config, auto_scan_top_symbols: e.target.checked })} />
                            Auto Scan Top Pairs
                        </label>
                    </div>
                    <div className="form-group" style={{ marginBottom: '15px' }}>
                        <label className="label">Symbol Limit (Top N)</label>
                        <input className="input" type="number" value={config.scan_limit} onChange={e => setConfig({ ...config, scan_limit: parseInt(e.target.value) })} />
                    </div>
                    <div className="grid-2">
                        <div className="form-group">
                            <label className="label">Min Price ($)</label>
                            <input className="input" type="number" step="0.000001" value={config.scan_min_price} onChange={e => setConfig({ ...config, scan_min_price: parseFloat(e.target.value) })} />
                        </div>
                        <div className="form-group">
                            <label className="label">Max Price ($)</label>
                            <input className="input" type="number" step="0.1" value={config.scan_max_price} onChange={e => setConfig({ ...config, scan_max_price: parseFloat(e.target.value) })} />
                        </div>
                    </div>
                    <div className="form-group" style={{ marginBottom: '15px' }}>
                        <label className="label">Quote Currency</label>
                        <select
                            className="input"
                            value={config.quote_currency}
                            onChange={e => setConfig({ ...config, quote_currency: e.target.value })}
                            style={{ padding: '10px', fontSize: '14px' }}
                        >
                            <option value="USDT">USDT (Tether)</option>
                            <option value="BTC">BTC (Bitcoin pairs)</option>
                            <option value="USDC">USDC (USD Coin)</option>
                            <option value="BUSD">BUSD (Binance USD)</option>
                            <option value="ETH">ETH (Ethereum pairs)</option>
                            <option value="FDUSD">FDUSD (First Digital USD)</option>
                        </select>
                        <small style={{ display: 'block', color: '#666', marginTop: '5px' }}>
                            Select which currency to trade against (e.g. BTC/USDT, ETH/USDT)
                        </small>
                    </div>
                </div>

                {/* 3. Strategy Sniper Mode */}
                <div className="panel">
                    <div className="panel-header">
                        <h3 className="panel-title">🎯 Strategy & Sniper Mode</h3>
                    </div>
                    <div className="form-group" style={{ marginBottom: '15px' }}>
                        <label className="label">Sniper Confluence (Min Signals)</label>
                        <input className="input" type="number" min="1" max="5" value={config.min_confluence} onChange={e => setConfig({ ...config, min_confluence: parseInt(e.target.value) })} />
                        <small style={{ display: 'block', color: '#666', marginTop: '5px' }}>
                            Must be at least 2 for "High Precision". Set to 3 for Extreme mode.
                        </small>
                    </div>
                    <div className="form-group">
                        <label className="label">Risk Per Trade (%)</label>
                        <input className="input" type="number" step="0.1" value={config.risk_pct} placeholder="Default from Mode" disabled style={{ opacity: 0.5 }} />
                        <small style={{ color: '#666' }}>Controlled by Active Mode (Scalping/Swing/etc)</small>
                    </div>
                </div>

                {/* 5. STRATEGY MODULES CONTROL PANEL */}
                <div className="panel" style={{ gridColumn: 'span 2' }}>
                    <div className="panel-header">
                        <h3 className="panel-title">🧠 Strategy Modules</h3>
                        <small style={{ color: '#888' }}>Toggle engines ON/OFF. Your bot will only use enabled modules.</small>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '15px', marginBottom: '20px' }}>
                        {/* Core Technical */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#00d4ff' }}>📊 Technical Analysis</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_smc} onChange={e => setConfig({ ...config, strategy_smc: e.target.checked })} />
                                <span>Smart Money Concepts</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_patterns} onChange={e => setConfig({ ...config, strategy_patterns: e.target.checked })} />
                                <span>Chart & Candle Patterns</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_divergence} onChange={e => setConfig({ ...config, strategy_divergence: e.target.checked })} />
                                <span>RSI Divergences</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_snr} onChange={e => setConfig({ ...config, strategy_snr: e.target.checked })} />
                                <span>Support & Resistance</span>
                            </label>
                            <label className="checkbox-label">
                                <input type="checkbox" checked={config.strategy_volume} onChange={e => setConfig({ ...config, strategy_volume: e.target.checked })} />
                                <span>Volume Analysis</span>
                            </label>
                        </div>

                        {/* Institutional */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#ff6b6b' }}>🏦 Institutional Data</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_liquidation} onChange={e => setConfig({ ...config, strategy_liquidation: e.target.checked })} />
                                <span>Liquidation Heatmaps</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_funding} onChange={e => setConfig({ ...config, strategy_funding: e.target.checked })} />
                                <span>Funding Rate Arbitrage</span>
                            </label>
                            <div style={{ marginTop: '15px' }}>
                                <label className="label">Institutional Weight: {config.weight_institutional}x</label>
                                <input
                                    type="range" min="0.5" max="5" step="0.5"
                                    value={config.weight_institutional}
                                    onChange={e => setConfig({ ...config, weight_institutional: parseFloat(e.target.value) })}
                                    style={{ width: '100%' }}
                                />
                            </div>
                        </div>

                        {/* Exotic */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#a855f7' }}>✨ Exotic & AI</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_astro} onChange={e => setConfig({ ...config, strategy_astro: e.target.checked })} />
                                <span>Financial Astrology</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_harmonics} onChange={e => setConfig({ ...config, strategy_harmonics: e.target.checked })} />
                                <span>Harmonic Patterns</span>
                            </label>
                            <div style={{ marginTop: '15px' }}>
                                <label className="label">Astro Weight: {config.weight_astro}x</label>
                                <input
                                    type="range" min="0" max="3" step="0.5"
                                    value={config.weight_astro}
                                    onChange={e => setConfig({ ...config, weight_astro: parseFloat(e.target.value) })}
                                    style={{ width: '100%' }}
                                />
                            </div>
                        </div>
                    </div>

                    <div style={{ background: 'rgba(168, 85, 247, 0.1)', border: '1px solid #a855f7', padding: '12px', borderRadius: '8px', marginBottom: '15px' }}>
                        <strong>💡 Pro Tip:</strong> Enable "Liquidation Heatmaps" + "Funding Rate" for institutional-grade alpha.
                        Keep "Financial Astrology" disabled unless you want moon-phase weighting.
                    </div>
                </div>

                {/* PHASE 7: EXOTIC & NICHE (ALL-IN-ONE BOT) */}
                <div className="panel" style={{ gridColumn: 'span 2', background: 'linear-gradient(135deg, rgba(255, 107, 107, 0.05), rgba(168, 85, 247, 0.05))', border: '1px solid rgba(255, 107, 107, 0.3)' }}>
                    <div className="panel-header">
                        <h3 className="panel-title">🚀 Phase 7: Exotic & Niche Automation</h3>
                        <small style={{ color: '#888' }}>The All-In-One Crypto Hub. Enable DeFi automation and exotic trading vectors.</small>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '15px' }}>

                        {/* Airdrops */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#00ff88' }}>🪂 Airdrop Farmer</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_airdrop} onChange={e => setConfig({ ...config, strategy_airdrop: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Auto-farm L2 Chains (Base, ZKsync)</span>
                            </label>
                            <small style={{ color: '#666', fontSize: '0.75rem' }}>Automates micro-txs to qualify for token airdrops.</small>
                        </div>

                        {/* Memecoins */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#ffcc00' }}>🐕 Memecoin Sniper</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_memecoin} onChange={e => setConfig({ ...config, strategy_memecoin: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Snipe new DEX pairs</span>
                            </label>
                            <small style={{ color: '#666', fontSize: '0.75rem' }}>Scans Birdeye/Raydium for viral micro-caps.</small>
                        </div>

                        {/* Lending */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#00d4ff' }}>🏦 Lending APY Optimizer</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_lending} onChange={e => setConfig({ ...config, strategy_lending: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Auto-rotate idle cash</span>
                            </label>
                            <small style={{ color: '#666', fontSize: '0.75rem' }}>Deploys unused capital to Aave/Compound.</small>
                        </div>

                        {/* Prediction Markets */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#ff6b6b' }}>🔮 Prediction Hedging</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.strategy_prediction} onChange={e => setConfig({ ...config, strategy_prediction: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Polymarket API link</span>
                            </label>
                            <small style={{ color: '#666', fontSize: '0.75rem' }}>Buys macro prediction shares to hedge risk.</small>
                        </div>

                    </div>
                </div>

                {/* PHASE 8 & 9: INTELLIGENCE & SWARM AGENTS */}
                <div className="panel" style={{ gridColumn: 'span 2', background: 'linear-gradient(135deg, rgba(0, 212, 255, 0.05), rgba(0, 255, 136, 0.05))', border: '1px solid rgba(0, 212, 255, 0.3)' }}>
                    <div className="panel-header">
                        <h3 className="panel-title">🧠 Phase 8 & 9: The Ultimate All-In-One AI Swarm</h3>
                        <small style={{ color: '#888' }}>Control the autonomous Neural Agents, Macro Intelligence, and Breaking News Feeds.</small>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '15px' }}>

                        {/* Phase 8 */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#00d4ff' }}>📰 Phase 8: Intelligence Hub</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.enable_news_aggregator} onChange={e => setConfig({ ...config, enable_news_aggregator: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Breaking News & YFinance Feeds</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.enable_macro_dashboard} onChange={e => setConfig({ ...config, enable_macro_dashboard: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Macro & On-Chain Monitor (DXY, ETFs)</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.enable_smart_alerts} onChange={e => setConfig({ ...config, enable_smart_alerts: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Smart Push Alerts (Telegram/Web)</span>
                            </label>
                        </div>

                        {/* Phase 9 */}
                        <div style={{ background: '#0a0a0f', padding: '15px', borderRadius: '8px', border: '1px solid #222' }}>
                            <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#a855f7' }}>🤖 Phase 9: Swarm Agents</div>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.enable_risk_officer} onChange={e => setConfig({ ...config, enable_risk_officer: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Risk Officer Asset Protector (CRO)</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.enable_alpha_analyst} onChange={e => setConfig({ ...config, enable_alpha_analyst: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Alpha Analyst Researcher (Self-Evolving AI)</span>
                            </label>
                            <label className="checkbox-label" style={{ marginBottom: '8px' }}>
                                <input type="checkbox" checked={config.enable_execution_agent} onChange={e => setConfig({ ...config, enable_execution_agent: e.target.checked })} />
                                <span style={{ fontSize: '0.9rem' }}>Execution Agent (Smart Order Routing/Icebergs)</span>
                            </label>
                        </div>

                    </div>
                </div>

                {/* 5. TRADING BEHAVIOR - KEY CONTROLS */}
                <div className="panel" style={{ gridColumn: 'span 2', background: 'linear-gradient(135deg, rgba(0,212,255,0.05), rgba(138,43,226,0.05))', border: '2px solid rgba(0,212,255,0.3)' }}>
                    <div className="panel-header">
                        <h3 className="panel-title">🎚️ Trading Behavior</h3>
                        <small style={{ color: '#888' }}>Control how aggressively the bot trades. Lower threshold = more trades but higher risk.</small>
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px' }}>
                        {/* Signal Threshold Slider */}
                        <div style={{ background: '#0a0a0f', padding: '20px', borderRadius: '12px', border: '1px solid #222' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
                                <label className="label" style={{ fontSize: '1rem', color: '#fff', margin: 0 }}>Signal Threshold</label>
                                <span style={{
                                    fontSize: '1.5rem',
                                    fontWeight: 'bold',
                                    fontFamily: 'JetBrains Mono',
                                    color: (config.signal_threshold || 4) <= 3 ? '#ff6b6b' : (config.signal_threshold || 4) >= 5 ? '#00ff88' : '#00d4ff'
                                }}>
                                    {(config.signal_threshold || 4).toFixed(1)}
                                </span>
                            </div>
                            <input
                                type="range"
                                min="2"
                                max="6"
                                step="0.5"
                                value={config.signal_threshold || 4}
                                onChange={e => setConfig({ ...config, signal_threshold: parseFloat(e.target.value) })}
                                style={{ width: '100%', height: '8px', marginBottom: '10px' }}
                            />
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: '#666' }}>
                                <span>🔥 Aggressive (2.0)</span>
                                <span>Default (4.0)</span>
                                <span>⚡ Sniper (6.0)</span>
                            </div>
                            <div style={{ marginTop: '15px', padding: '10px', background: 'rgba(0,0,0,0.3)', borderRadius: '8px' }}>
                                <div style={{ color: '#888', fontSize: '0.85rem' }}>
                                    {(config.signal_threshold || 4) <= 3 ?
                                        '⚠️ Aggressive: More trades, higher risk. Bot may enter without full confirmation.' :
                                        (config.signal_threshold || 4) >= 5 ?
                                            '🎯 Sniper Mode: Fewer trades, waits for perfect setups. Very safe.' :
                                            '✅ Balanced: Good mix of opportunity and risk management.'
                                    }
                                </div>
                            </div>
                        </div>

                        {/* MTF Filter & Aggressive Mode */}
                        <div style={{ background: '#0a0a0f', padding: '20px', borderRadius: '12px', border: '1px solid #222' }}>
                            <label className="label" style={{ fontSize: '1rem', color: '#fff', marginBottom: '15px', display: 'block' }}>Trade Filters</label>

                            {/* MTF Filter Toggle */}
                            <div style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                padding: '15px',
                                background: config.strategy_mtf_filter !== false ? 'rgba(0,255,136,0.1)' : 'rgba(255,71,87,0.1)',
                                borderRadius: '8px',
                                marginBottom: '15px',
                                border: `1px solid ${config.strategy_mtf_filter !== false ? 'rgba(0,255,136,0.3)' : 'rgba(255,71,87,0.3)'}`
                            }}>
                                <div>
                                    <div style={{ fontWeight: 'bold', color: '#fff' }}>Multi-Timeframe Filter</div>
                                    <div style={{ fontSize: '0.8rem', color: '#888' }}>
                                        {config.strategy_mtf_filter !== false ?
                                            'Only trade when higher timeframe confirms trend' :
                                            'Trade regardless of higher timeframe trend (risky!)'
                                        }
                                    </div>
                                </div>
                                <label style={{ position: 'relative', display: 'inline-block', width: '60px', height: '30px' }}>
                                    <input
                                        type="checkbox"
                                        checked={config.strategy_mtf_filter !== false}
                                        onChange={e => setConfig({ ...config, strategy_mtf_filter: e.target.checked })}
                                        style={{ opacity: 0, width: 0, height: 0 }}
                                    />
                                    <span style={{
                                        position: 'absolute',
                                        cursor: 'pointer',
                                        top: 0, left: 0, right: 0, bottom: 0,
                                        background: config.strategy_mtf_filter !== false ? '#00ff88' : '#ff4757',
                                        borderRadius: '30px',
                                        transition: '0.3s'
                                    }}>
                                        <span style={{
                                            position: 'absolute',
                                            height: '24px', width: '24px',
                                            left: config.strategy_mtf_filter !== false ? '33px' : '3px',
                                            bottom: '3px',
                                            background: 'white',
                                            borderRadius: '50%',
                                            transition: '0.3s'
                                        }}></span>
                                    </span>
                                </label>
                            </div>

                            {/* Aggressive Mode One-Click */}
                            <button
                                onClick={() => {
                                    const isAggressive = (config.signal_threshold || 4) <= 3 && config.strategy_mtf_filter === false;
                                    if (isAggressive) {
                                        // Reset to normal
                                        setConfig({ ...config, signal_threshold: 4.0, strategy_mtf_filter: true });
                                    } else {
                                        // Enable aggressive
                                        setConfig({ ...config, signal_threshold: 3.0, strategy_mtf_filter: false });
                                    }
                                }}
                                style={{
                                    width: '100%',
                                    padding: '15px',
                                    background: (config.signal_threshold || 4) <= 3 && config.strategy_mtf_filter === false ?
                                        'linear-gradient(45deg, #ff6b6b, #ff4757)' :
                                        'linear-gradient(45deg, #333, #222)',
                                    border: 'none',
                                    borderRadius: '8px',
                                    color: '#fff',
                                    fontSize: '1rem',
                                    fontWeight: 'bold',
                                    cursor: 'pointer',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    gap: '10px'
                                }}
                            >
                                {(config.signal_threshold || 4) <= 3 && config.strategy_mtf_filter === false ?
                                    <>🔥 AGGRESSIVE MODE ACTIVE - Click to Reset</> :
                                    <>⚡ Enable Aggressive Mode (More Trades)</>
                                }
                            </button>
                            <div style={{ marginTop: '10px', fontSize: '0.75rem', color: '#666', textAlign: 'center' }}>
                                Aggressive Mode: Threshold 3.0 + MTF Filter OFF
                            </div>
                        </div>
                    </div>
                </div>

                {/* 4. System Tests */}

                <div className="panel">
                    <div className="panel-header">
                        <h3 className="panel-title">🧪 System Health & Tests</h3>
                    </div>
                    <div style={{ marginBottom: '15px' }}>
                        Run integration tests to verify "Sniper Mode" logic and Exchange connectivity.
                    </div>
                    <button
                        onClick={runIntegrationTests}
                        disabled={testing}
                        style={{
                            width: '100%',
                            padding: '12px',
                            background: testing ? '#444' : '#00d4ff',
                            border: 'none',
                            borderRadius: '6px',
                            color: '#000',
                            fontWeight: 'bold',
                            cursor: testing ? 'not-allowed' : 'pointer'
                        }}
                    >
                        {testing ? 'Running Tests...' : '▶ Run Verification Tests'}
                    </button>
                    {testResult && (
                        <div style={{ marginTop: '15px', padding: '10px', background: '#0a0a0f', borderRadius: '4px', border: testResult.success ? '1px solid #00ff88' : '1px solid red' }}>
                            <div style={{ color: testResult.success ? '#00ff88' : 'red', fontWeight: 'bold' }}>
                                {testResult.success ? 'TESTS PASSED' : 'TESTS FAILED'}
                            </div>
                            <pre style={{ fontSize: '0.8rem', color: '#ccc', overflowX: 'auto' }}>
                                {testResult.output}
                            </pre>
                        </div>
                    )}
                </div>
            </div>

            <button
                onClick={handleSave}
                style={{
                    position: 'fixed',
                    bottom: '30px',
                    right: '30px',
                    padding: '15px 30px',
                    background: 'linear-gradient(45deg, #00ff88, #00d4ff)',
                    border: 'none',
                    borderRadius: '30px',
                    color: '#000',
                    fontSize: '1.2rem',
                    fontWeight: 'bold',
                    boxShadow: '0 4px 15px rgba(0,212,255,0.4)',
                    cursor: 'pointer',
                    zIndex: 100
                }}
            >
                💾 Save All Changes
            </button>

            <style>{`
                .label { display: block; color: #888; margin-bottom: 5px; font-size: 0.9rem; }
                .input { width: 100%; padding: 10px; background: #0a0a0f; border: 1px solid #333; borderRadius: 6px; color: white; }
                .checkbox-label { display: flex; align-items: center; gap: 10px; color: white; cursor: pointer; }
            `}</style>
        </div>
    );
}

export default Settings;
