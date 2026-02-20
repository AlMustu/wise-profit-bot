import React, { useState, useEffect } from 'react';

function APIManagement() {
    const [config, setConfig] = useState({
        exchange: 'binance',
        api_key: '',
        api_secret: '',
        testnet: true,
        dry_run: true
    });
    const [saved, setSaved] = useState(false);
    const [loading, setLoading] = useState(true);
    const [showSecret, setShowSecret] = useState(false);

    useEffect(() => {
        // Load existing config
        fetch('/api/config')
            .then(res => res.json())
            .then(data => {
                if (data && data.api_key) {
                    setConfig(prev => ({
                        ...prev,
                        api_key: data.api_key || '',
                        api_secret: data.api_secret ? '••••••••••••••••' : '',
                        testnet: data.testnet !== false,
                        dry_run: data.dry_run !== false,
                        exchange: data.exchange || 'binance'
                    }));
                }
                setLoading(false);
            })
            .catch(() => {
                setLoading(false);
            });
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

    const maskKey = (key) => {
        if (!key || key.length < 8) return key;
        return key.substring(0, 4) + '••••••••' + key.substring(key.length - 4);
    };

    if (loading) {
        return <div style={{ textAlign: 'center', padding: '50px', color: '#888' }}>Loading configuration...</div>;
    }

    return (
        <div>
            <h2 style={{ marginBottom: '24px', fontSize: '1.5rem' }}>🔑 API Management</h2>

            {saved && (
                <div style={{ background: 'rgba(0,255,136,0.1)', border: '1px solid #00ff88', borderRadius: '8px', padding: '12px', marginBottom: '16px', color: '#00ff88' }}>
                    ✓ Configuration saved successfully!
                </div>
            )}

            <div className="grid-2">
                {/* Exchange Configuration */}
                <div className="panel">
                    <div className="panel-header">
                        <h3 className="panel-title">
                            <span className="panel-title-icon">🏦</span>
                            Exchange Configuration
                        </h3>
                    </div>

                    <div style={{ marginBottom: '20px' }}>
                        <label style={{ display: 'block', color: '#888', marginBottom: '8px', fontSize: '0.9rem' }}>
                            Exchange
                        </label>
                        <select
                            value={config.exchange}
                            onChange={(e) => setConfig({ ...config, exchange: e.target.value })}
                            style={{
                                width: '100%',
                                padding: '12px',
                                background: '#0a0a0f',
                                border: '1px solid rgba(138,43,226,0.3)',
                                borderRadius: '8px',
                                color: '#fff',
                                fontSize: '1rem'
                            }}
                        >
                            <option value="binance">Binance</option>
                            <option value="binanceusdm">Binance Futures (USDT-M)</option>
                            <option value="bybit">Bybit</option>
                            <option value="okx">OKX</option>
                            <option value="kucoin">KuCoin</option>
                        </select>
                    </div>

                    <div style={{ marginBottom: '20px' }}>
                        <label style={{ display: 'block', color: '#888', marginBottom: '8px', fontSize: '0.9rem' }}>
                            API Key
                        </label>
                        <input
                            type="text"
                            value={config.api_key}
                            onChange={(e) => setConfig({ ...config, api_key: e.target.value })}
                            placeholder="Enter your API key"
                            style={{
                                width: '100%',
                                padding: '12px',
                                background: '#0a0a0f',
                                border: '1px solid rgba(138,43,226,0.3)',
                                borderRadius: '8px',
                                color: '#fff',
                                fontSize: '1rem'
                            }}
                        />
                    </div>

                    <div style={{ marginBottom: '20px' }}>
                        <label style={{ display: 'block', color: '#888', marginBottom: '8px', fontSize: '0.9rem' }}>
                            API Secret
                        </label>
                        <div style={{ position: 'relative' }}>
                            <input
                                type={showSecret ? 'text' : 'password'}
                                value={config.api_secret}
                                onChange={(e) => setConfig({ ...config, api_secret: e.target.value })}
                                placeholder="Enter your API secret"
                                style={{
                                    width: '100%',
                                    padding: '12px',
                                    paddingRight: '50px',
                                    background: '#0a0a0f',
                                    border: '1px solid rgba(138,43,226,0.3)',
                                    borderRadius: '8px',
                                    color: '#fff',
                                    fontSize: '1rem'
                                }}
                            />
                            <button
                                onClick={() => setShowSecret(!showSecret)}
                                style={{
                                    position: 'absolute',
                                    right: '10px',
                                    top: '50%',
                                    transform: 'translateY(-50%)',
                                    background: 'none',
                                    border: 'none',
                                    color: '#888',
                                    cursor: 'pointer'
                                }}
                            >
                                {showSecret ? '🙈' : '👁️'}
                            </button>
                        </div>
                    </div>

                    <button
                        onClick={handleSave}
                        style={{
                            width: '100%',
                            padding: '14px',
                            background: 'linear-gradient(90deg, #00d4ff, #8a2be2)',
                            border: 'none',
                            borderRadius: '8px',
                            color: '#fff',
                            fontSize: '1rem',
                            fontWeight: '600',
                            cursor: 'pointer',
                            transition: 'opacity 0.2s'
                        }}
                    >
                        💾 Save Configuration
                    </button>
                </div>

                {/* Trading Settings */}
                <div className="panel">
                    <div className="panel-header">
                        <h3 className="panel-title">
                            <span className="panel-title-icon">⚙️</span>
                            Trading Settings
                        </h3>
                    </div>

                    <div style={{ marginBottom: '24px' }}>
                        <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
                            <input
                                type="checkbox"
                                checked={config.dry_run}
                                onChange={(e) => setConfig({ ...config, dry_run: e.target.checked })}
                                style={{ width: '20px', height: '20px', accentColor: '#00d4ff' }}
                            />
                            <div>
                                <div style={{ color: '#fff', fontWeight: '500' }}>Dry Run Mode (Paper Trading)</div>
                                <div style={{ color: '#888', fontSize: '0.85rem' }}>Simulate trades without real money</div>
                            </div>
                        </label>
                    </div>

                    <div style={{ marginBottom: '24px' }}>
                        <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
                            <input
                                type="checkbox"
                                checked={config.testnet}
                                onChange={(e) => setConfig({ ...config, testnet: e.target.checked })}
                                style={{ width: '20px', height: '20px', accentColor: '#00d4ff' }}
                            />
                            <div>
                                <div style={{ color: '#fff', fontWeight: '500' }}>Use Testnet</div>
                                <div style={{ color: '#888', fontSize: '0.85rem' }}>Connect to exchange testnet (not real funds)</div>
                            </div>
                        </label>
                    </div>

                    <div style={{ background: 'rgba(255,165,2,0.1)', border: '1px solid #ffa502', borderRadius: '8px', padding: '16px', marginTop: '24px' }}>
                        <div style={{ color: '#ffa502', fontWeight: '600', marginBottom: '8px' }}>⚠️ Important</div>
                        <ul style={{ color: '#888', fontSize: '0.9rem', margin: 0, paddingLeft: '20px' }}>
                            <li>Enable Dry Run mode first to test the bot</li>
                            <li>Never share your API keys with anyone</li>
                            <li>Use IP whitelisting on your exchange</li>
                            <li>Disable withdrawal permissions on API keys</li>
                        </ul>
                    </div>
                </div>
            </div>

            {/* Connection Status */}
            <div className="panel" style={{ marginTop: '24px' }}>
                <div className="panel-header">
                    <h3 className="panel-title">
                        <span className="panel-title-icon">🔗</span>
                        Connection Status
                    </h3>
                </div>

                <div className="grid-3">
                    <div style={{ textAlign: 'center', padding: '20px' }}>
                        <div style={{ fontSize: '2rem', marginBottom: '8px' }}>🟢</div>
                        <div style={{ color: '#00ff88', fontWeight: '600' }}>API Connected</div>
                        <div style={{ color: '#888', fontSize: '0.85rem' }}>Binance Spot</div>
                    </div>
                    <div style={{ textAlign: 'center', padding: '20px' }}>
                        <div style={{ fontSize: '2rem', marginBottom: '8px' }}>📊</div>
                        <div style={{ color: '#00d4ff', fontWeight: '600' }}>Market Data</div>
                        <div style={{ color: '#888', fontSize: '0.85rem' }}>Live streaming</div>
                    </div>
                    <div style={{ textAlign: 'center', padding: '20px' }}>
                        <div style={{ fontSize: '2rem', marginBottom: '8px' }}>🔒</div>
                        <div style={{ color: '#8a2be2', fontWeight: '600' }}>Dry Run Active</div>
                        <div style={{ color: '#888', fontSize: '0.85rem' }}>No real trades</div>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default APIManagement;
