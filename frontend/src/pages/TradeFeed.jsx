import React, { useState, useEffect } from 'react';
import TradeCard from '../components/TradeCard';

function TradeFeed() {
    const [trades, setTrades] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [viewMode, setViewMode] = useState('cards'); // 'cards' or 'table'
    const [filter, setFilter] = useState('all'); // 'all', 'open', 'closed'
    const [clearing, setClearing] = useState(false);
    const [closingId, setClosingId] = useState(null);

    // Handler to close a single trade
    const handleCloseTrade = async (tradeId, symbol) => {
        setClosingId(tradeId);
        try {
            const response = await fetch(`/api/close-trade/${tradeId}`, { method: 'POST' });
            const data = await response.json();
            if (data.success) {
                // Refresh trades
                const res = await fetch('/api/trades');
                const updated = await res.json();
                setTrades(Array.isArray(updated) ? updated : []);
            } else {
                alert('❌ Failed to close trade: ' + (data.error || 'Unknown error'));
            }
        } catch (err) {
            alert('❌ Error closing trade: ' + err.message);
        } finally {
            setClosingId(null);
        }
    };

    // Handler to clear all trades
    const handleClearTrades = async () => {
        if (!window.confirm('⚠️ Clear ALL open trades?\\n\\nThis will delete all open positions from the database. Closed trades will be kept for history.\\n\\nAre you sure?')) {
            return;
        }

        setClearing(true);
        try {
            const response = await fetch('/api/trades/clear', { method: 'DELETE' });
            const data = await response.json();

            if (data.success) {
                alert(`✅ Cleared ${data.deleted_count} open trades!`);
                // Refresh trades list
                setTrades(trades.filter(t => t.status !== 'OPEN'));
            } else {
                alert('❌ Failed to clear trades: ' + (data.error || 'Unknown error'));
            }
        } catch (err) {
            alert('❌ Error clearing trades: ' + err.message);
        } finally {
            setClearing(false);
        }
    };

    useEffect(() => {
        const fetchTrades = () => {
            fetch('/api/trades')
                .then(res => {
                    if (!res.ok) throw new Error('API Error');
                    return res.json();
                })
                .then(data => {
                    const tradeList = Array.isArray(data) ? data : [];
                    setTrades(tradeList);
                    setLoading(false);
                    setError(null);
                })
                .catch((err) => {
                    console.error('Trade feed error:', err);
                    setTrades([]);
                    setLoading(false);
                    setError('Unable to load trades from API. Please ensure the server is running.');
                });
        };

        fetchTrades();
        // Refresh every 30 seconds
        const interval = setInterval(fetchTrades, 30000);
        return () => clearInterval(interval);
    }, []);

    // Filter trades
    const filteredTrades = trades.filter(t => {
        if (filter === 'open') return t.status === 'OPEN';
        if (filter === 'closed') return t.status === 'CLOSED';
        return true;
    });

    // Stats
    const totalTrades = trades.length;
    const openTrades = trades.filter(t => t?.status === 'OPEN').length;
    const closedTrades = trades.filter(t => t?.status === 'CLOSED').length;
    const totalPnl = trades.filter(t => t?.pnl != null).reduce((sum, t) => sum + (t.pnl || 0), 0);
    const winRate = closedTrades > 0
        ? (trades.filter(t => t?.status === 'CLOSED' && t.pnl > 0).length / closedTrades * 100).toFixed(1)
        : 0;

    if (loading) {
        return (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '300px' }}>
                <div className="spinner"></div>
            </div>
        );
    }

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
                        📜 Live Trade Feed
                    </h2>
                    <p style={{ color: '#a0a0c0', marginTop: '8px' }}>
                        Real-time trade execution and performance tracking
                    </p>
                </div>

                {/* View Toggle */}
                <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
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

                    {/* Clear All Trades Button */}
                    <button
                        onClick={handleClearTrades}
                        disabled={clearing}
                        style={{
                            background: 'linear-gradient(135deg, #ff4444 0%, #cc0000 100%)',
                            border: 'none',
                            borderRadius: '8px',
                            padding: '10px 16px',
                            color: 'white',
                            fontWeight: '600',
                            cursor: clearing ? 'wait' : 'pointer',
                            opacity: clearing ? 0.7 : 1,
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            transition: 'all 0.2s ease',
                            boxShadow: '0 2px 8px rgba(255,68,68,0.3)'
                        }}
                        onMouseOver={(e) => !clearing && (e.target.style.transform = 'scale(1.05)')}
                        onMouseOut={(e) => e.target.style.transform = 'scale(1)'}
                    >
                        🗑️ {clearing ? 'Clearing...' : 'Clear Trades'}
                    </button>
                </div>
            </div>

            {error && (
                <div style={{
                    background: 'rgba(255,165,2,0.1)',
                    border: '1px solid rgba(255,165,2,0.3)',
                    borderRadius: '12px',
                    padding: '12px 16px',
                    marginBottom: '20px',
                    color: '#ffa502',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '10px'
                }}>
                    <span>⚠️</span> {error}
                </div>
            )}

            {/* Stats Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px', marginBottom: '24px' }}>
                <div className="metric-card">
                    <div className="metric-label">Total Trades</div>
                    <div className="metric-value" style={{ fontFamily: 'JetBrains Mono' }}>{totalTrades}</div>
                </div>
                <div className="metric-card">
                    <div className="metric-label">Open Positions</div>
                    <div className="metric-value" style={{ color: '#00d4ff', fontFamily: 'JetBrains Mono' }}>{openTrades}</div>
                </div>
                <div className="metric-card">
                    <div className="metric-label">Closed</div>
                    <div className="metric-value" style={{ fontFamily: 'JetBrains Mono' }}>{closedTrades}</div>
                </div>
                <div className="metric-card">
                    <div className="metric-label">Total P&L</div>
                    <div className={`metric-value ${totalPnl >= 0 ? 'positive' : 'negative'}`} style={{ fontFamily: 'JetBrains Mono' }}>
                        {totalPnl >= 0 ? '+' : ''}${totalPnl.toFixed(2)}
                    </div>
                </div>
                <div className="metric-card">
                    <div className="metric-label">Win Rate</div>
                    <div className="metric-value" style={{ color: '#00ff88', fontFamily: 'JetBrains Mono' }}>{winRate}%</div>
                </div>
            </div>

            {/* Filter Tabs */}
            <div style={{ display: 'flex', gap: '8px', marginBottom: '20px' }}>
                {['all', 'open', 'closed'].map(f => (
                    <button
                        key={f}
                        className={`btn-glass ${filter === f ? 'active' : ''}`}
                        style={{
                            background: filter === f ? 'rgba(0, 212, 255, 0.15)' : 'transparent',
                            borderColor: filter === f ? 'var(--cyan)' : 'rgba(255,255,255,0.1)'
                        }}
                        onClick={() => setFilter(f)}
                    >
                        {f === 'all' && '📊 All'}
                        {f === 'open' && '🟢 Open'}
                        {f === 'closed' && '⚪ Closed'}
                        <span style={{ marginLeft: '8px', opacity: 0.7 }}>
                            ({f === 'all' ? totalTrades : f === 'open' ? openTrades : closedTrades})
                        </span>
                    </button>
                ))}
            </div>

            {/* Trade Display */}
            {filteredTrades.length === 0 ? (
                <div className="glass-card" style={{ textAlign: 'center', padding: '60px' }}>
                    <div style={{ fontSize: '3rem', marginBottom: '16px' }}>📭</div>
                    <div style={{ color: '#a0a0c0' }}>
                        No trades yet. The bot will display trades here once it starts executing.
                    </div>
                </div>
            ) : viewMode === 'cards' ? (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '20px' }}>
                    {filteredTrades.map((trade, i) => (
                        <div key={trade.id || i} className="animate-fade-in" style={{ animationDelay: `${i * 0.1}s` }}>
                            <TradeCard trade={trade} onClose={handleCloseTrade} />
                        </div>
                    ))}
                </div>
            ) : (
                <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
                    <table>
                        <thead>
                            <tr>
                                <th>Time</th>
                                <th>Symbol</th>
                                <th>Side</th>
                                <th>Entry</th>
                                <th>Current</th>
                                <th>P&L</th>
                                <th>Score</th>
                                <th>Status</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filteredTrades.map((trade, i) => {
                                const entryTime = new Date(trade.entry_time);
                                const timeAgo = Math.floor((Date.now() - entryTime.getTime()) / 60000);

                                return (
                                    <tr key={trade.id || i} className="animate-fade-in" style={{ animationDelay: `${i * 0.05}s` }}>
                                        <td style={{ fontFamily: 'JetBrains Mono', color: '#606080' }}>
                                            {timeAgo < 60 ? `${timeAgo}m ago` : `${Math.floor(timeAgo / 60)}h ago`}
                                        </td>
                                        <td style={{ fontWeight: '600' }}>{trade.symbol}</td>
                                        <td>
                                            <span className={trade.type === 'BUY' ? 'pnl-positive' : 'pnl-negative'}>
                                                {trade.type}
                                            </span>
                                        </td>
                                        <td style={{ fontFamily: 'JetBrains Mono' }}>
                                            ${trade.entry_price < 1 ? trade.entry_price?.toLocaleString(undefined, { maximumFractionDigits: 8 }) : trade.entry_price?.toLocaleString()}
                                        </td>
                                        <td style={{
                                            fontFamily: 'JetBrains Mono',
                                            color: trade.current_price > trade.entry_price ? '#00ff88' : trade.current_price < trade.entry_price ? '#ff4757' : '#fff'
                                        }}>
                                            ${trade.current_price < 1 ? trade.current_price?.toLocaleString(undefined, { maximumFractionDigits: 8 }) : trade.current_price?.toLocaleString()}
                                        </td>
                                        <td style={{
                                            fontFamily: 'JetBrains Mono',
                                            color: trade.pnl >= 0 ? '#00ff88' : '#ff4757',
                                            fontWeight: '600'
                                        }}>
                                            {trade.pnl >= 0 ? '+' : ''}{trade.pnl_pct?.toFixed(2)}%
                                        </td>
                                        <td>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                                <div style={{
                                                    width: '30px',
                                                    height: '4px',
                                                    background: 'rgba(255,255,255,0.1)',
                                                    borderRadius: '2px'
                                                }}>
                                                    <div style={{
                                                        width: `${(trade.score / 10) * 100}%`,
                                                        height: '100%',
                                                        background: trade.score >= 7 ? '#00ff88' : trade.score >= 5 ? '#ffa502' : '#ff4757',
                                                        borderRadius: '2px'
                                                    }}></div>
                                                </div>
                                                <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.8rem' }}>{trade.score?.toFixed(1)}</span>
                                            </div>
                                        </td>
                                        <td>
                                            <span className={`badge ${trade.status === 'OPEN' ? 'badge-cyan' : 'badge-purple'}`}>
                                                {trade.status}
                                            </span>
                                        </td>
                                        <td>
                                            {trade.status === 'OPEN' && (
                                                <button
                                                    onClick={() => {
                                                        if (window.confirm(`Close ${trade.symbol} at market price?`)) {
                                                            handleCloseTrade(trade.id, trade.symbol);
                                                        }
                                                    }}
                                                    disabled={closingId === trade.id}
                                                    style={{
                                                        padding: '4px 10px',
                                                        border: '1px solid rgba(255, 71, 87, 0.4)',
                                                        borderRadius: '6px',
                                                        background: 'rgba(255, 71, 87, 0.15)',
                                                        color: '#ff4757',
                                                        fontSize: '0.75rem',
                                                        fontWeight: '600',
                                                        cursor: closingId === trade.id ? 'wait' : 'pointer'
                                                    }}
                                                >
                                                    {closingId === trade.id ? '⏳' : '✕ Close'}
                                                </button>
                                            )}
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}

export default TradeFeed;
