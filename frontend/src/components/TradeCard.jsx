import React from 'react';

/**
 * Premium Trade Card Component
 * Displays individual trade information with glassmorphism design
 */
function TradeCard({ trade, compact = false, onClose = null }) {
    const {
        symbol = 'BTC/USDT',
        type = 'BUY',
        entry_price = 0,
        current_price = 0,
        amount = 0,
        pnl = 0,
        pnl_pct = 0,
        entry_time = new Date().toISOString(),
        status = 'OPEN',
        score = 0,
        sources = []
    } = trade || {};

    const isProfit = pnl >= 0;
    const base = symbol.split('/')[0];

    // Calculate time ago
    const getTimeAgo = (isoTime) => {
        const diff = Date.now() - new Date(isoTime).getTime();
        const mins = Math.floor(diff / 60000);
        const hours = Math.floor(diff / 3600000);
        if (hours > 0) return `${hours}h ${mins % 60}m ago`;
        return `${mins}m ago`;
    };

    // Coin icons (emoji fallback)
    const coinIcons = {
        BTC: '₿',
        ETH: 'Ξ',
        SOL: '◎',
        BNB: '🔶',
        XRP: '✕',
        ADA: '₳',
        DOGE: '🐕',
        DOT: '●',
        MATIC: '⬡',
        AVAX: '🔺'
    };

    if (compact) {
        return (
            <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px 16px',
                background: 'rgba(26, 26, 46, 0.6)',
                borderRadius: '12px',
                border: '1px solid rgba(255, 255, 255, 0.05)',
                transition: 'all 0.3s ease'
            }}>
                {/* Coin Icon */}
                <div style={{
                    width: '40px',
                    height: '40px',
                    borderRadius: '50%',
                    background: 'linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(138, 43, 226, 0.2))',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '1.2rem'
                }}>
                    {coinIcons[base] || base.charAt(0)}
                </div>

                {/* Symbol & Type */}
                <div style={{ flex: 1 }}>
                    <div style={{ fontWeight: '600' }}>{symbol}</div>
                    <div style={{ fontSize: '0.75rem', color: '#606080' }}>{type} • {getTimeAgo(entry_time)}</div>
                </div>

                {/* PnL */}
                <div style={{ textAlign: 'right' }}>
                    <div style={{
                        color: isProfit ? '#00ff88' : '#ff4757',
                        fontWeight: '700',
                        fontFamily: 'JetBrains Mono'
                    }}>
                        {isProfit ? '+' : ''}{pnl_pct.toFixed(2)}%
                    </div>
                    <div style={{
                        fontSize: '0.8rem',
                        color: isProfit ? 'rgba(0, 255, 136, 0.7)' : 'rgba(255, 71, 87, 0.7)',
                        fontFamily: 'JetBrains Mono'
                    }}>
                        ${Math.abs(pnl).toFixed(2)}
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div style={{
            background: 'linear-gradient(145deg, rgba(26, 26, 46, 0.8), rgba(18, 18, 31, 0.6))',
            backdropFilter: 'blur(20px)',
            borderRadius: '20px',
            border: `1px solid ${isProfit ? 'rgba(0, 255, 136, 0.2)' : 'rgba(255, 71, 87, 0.2)'}`,
            padding: '20px',
            position: 'relative',
            overflow: 'hidden',
            transition: 'all 0.3s ease'
        }}
            className="trade-card"
        >
            {/* Status Indicator */}
            <div style={{
                position: 'absolute',
                top: '16px',
                right: '16px',
                padding: '4px 10px',
                borderRadius: '20px',
                fontSize: '0.7rem',
                fontWeight: '700',
                letterSpacing: '1px',
                background: status === 'OPEN'
                    ? 'rgba(0, 212, 255, 0.2)'
                    : isProfit
                        ? 'rgba(0, 255, 136, 0.2)'
                        : 'rgba(255, 71, 87, 0.2)',
                color: status === 'OPEN'
                    ? '#00d4ff'
                    : isProfit
                        ? '#00ff88'
                        : '#ff4757',
                border: `1px solid ${status === 'OPEN'
                    ? 'rgba(0, 212, 255, 0.3)'
                    : isProfit
                        ? 'rgba(0, 255, 136, 0.3)'
                        : 'rgba(255, 71, 87, 0.3)'}`
            }}>
                {status}
            </div>

            {/* Header */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '16px' }}>
                {/* Coin Icon */}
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
                    {coinIcons[base] || base.charAt(0)}
                </div>

                <div>
                    <div style={{ fontSize: '1.3rem', fontWeight: '700' }}>{symbol}</div>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        marginTop: '4px'
                    }}>
                        <span style={{
                            padding: '2px 8px',
                            borderRadius: '4px',
                            fontSize: '0.75rem',
                            fontWeight: '600',
                            background: type === 'BUY' ? 'rgba(0, 255, 136, 0.2)' : 'rgba(255, 71, 87, 0.2)',
                            color: type === 'BUY' ? '#00ff88' : '#ff4757'
                        }}>
                            {type}
                        </span>
                        <span style={{ color: '#606080', fontSize: '0.8rem' }}>
                            {getTimeAgo(entry_time)}
                        </span>
                    </div>
                </div>
            </div>

            {/* Price Info */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: '1fr 1fr 1fr',
                gap: '12px',
                marginBottom: '16px'
            }}>
                <div style={{
                    background: 'rgba(255, 255, 255, 0.03)',
                    padding: '12px',
                    borderRadius: '10px'
                }}>
                    <div style={{ fontSize: '0.7rem', color: '#606080', marginBottom: '4px' }}>Entry Price</div>
                    <div style={{ fontFamily: 'JetBrains Mono', fontWeight: '600' }}>
                        ${entry_price < 1 ? entry_price.toLocaleString(undefined, { maximumFractionDigits: 8 }) : entry_price.toLocaleString()}
                    </div>
                </div>
                <div style={{
                    background: 'rgba(255, 255, 255, 0.03)',
                    padding: '12px',
                    borderRadius: '10px'
                }}>
                    <div style={{ fontSize: '0.7rem', color: '#606080', marginBottom: '4px' }}>Current Price</div>
                    <div style={{
                        fontFamily: 'JetBrains Mono',
                        fontWeight: '600',
                        color: current_price > entry_price ? '#00ff88' : current_price < entry_price ? '#ff4757' : '#fff'
                    }}>
                        ${current_price < 1 ? current_price.toLocaleString(undefined, { maximumFractionDigits: 8 }) : current_price.toLocaleString()}
                    </div>
                </div>
                <div style={{
                    background: 'rgba(255, 255, 255, 0.03)',
                    padding: '12px',
                    borderRadius: '10px'
                }}>
                    <div style={{ fontSize: '0.7rem', color: '#606080', marginBottom: '4px' }}>Position Size</div>
                    <div style={{ fontFamily: 'JetBrains Mono', fontWeight: '600', color: '#a0a0c0' }}>
                        ${(entry_price * amount).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                </div>
            </div>

            {/* PnL Display */}
            <div style={{
                background: isProfit
                    ? 'linear-gradient(135deg, rgba(0, 255, 136, 0.15), rgba(0, 212, 255, 0.1))'
                    : 'linear-gradient(135deg, rgba(255, 71, 87, 0.15), rgba(255, 0, 110, 0.1))',
                padding: '16px',
                borderRadius: '12px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '16px'
            }}>
                <div>
                    <div style={{ fontSize: '0.7rem', color: '#a0a0c0', marginBottom: '4px' }}>Unrealized P&L</div>
                    <div style={{
                        fontSize: '1.5rem',
                        fontWeight: '800',
                        fontFamily: 'JetBrains Mono',
                        color: isProfit ? '#00ff88' : '#ff4757',
                        textShadow: isProfit ? '0 0 20px rgba(0, 255, 136, 0.5)' : '0 0 20px rgba(255, 71, 87, 0.5)'
                    }}>
                        {isProfit ? '+' : ''}{pnl_pct.toFixed(2)}%
                    </div>
                </div>
                <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '0.7rem', color: '#a0a0c0', marginBottom: '4px' }}>USD Value</div>
                    <div style={{
                        fontSize: '1.2rem',
                        fontWeight: '700',
                        fontFamily: 'JetBrains Mono',
                        color: isProfit ? '#00ff88' : '#ff4757'
                    }}>
                        {isProfit ? '+' : ''}${pnl.toFixed(2)}
                    </div>
                </div>
            </div>

            {/* Close Trade Button (OPEN trades only) */}
            {status === 'OPEN' && onClose && (
                <div style={{ marginBottom: '12px' }}>
                    <button
                        onClick={() => {
                            if (window.confirm(`Close ${symbol} trade at market price?`)) {
                                onClose(trade.id, symbol);
                            }
                        }}
                        style={{
                            width: '100%',
                            padding: '10px 16px',
                            border: '1px solid rgba(255, 71, 87, 0.4)',
                            borderRadius: '10px',
                            background: 'linear-gradient(135deg, rgba(255, 71, 87, 0.15), rgba(255, 0, 110, 0.1))',
                            color: '#ff4757',
                            fontSize: '0.85rem',
                            fontWeight: '700',
                            cursor: 'pointer',
                            transition: 'all 0.3s ease',
                            letterSpacing: '0.5px'
                        }}
                        onMouseEnter={e => {
                            e.target.style.background = 'linear-gradient(135deg, rgba(255, 71, 87, 0.3), rgba(255, 0, 110, 0.2))';
                            e.target.style.borderColor = 'rgba(255, 71, 87, 0.7)';
                            e.target.style.boxShadow = '0 0 15px rgba(255, 71, 87, 0.3)';
                        }}
                        onMouseLeave={e => {
                            e.target.style.background = 'linear-gradient(135deg, rgba(255, 71, 87, 0.15), rgba(255, 0, 110, 0.1))';
                            e.target.style.borderColor = 'rgba(255, 71, 87, 0.4)';
                            e.target.style.boxShadow = 'none';
                        }}
                    >
                        ✕ Close Trade at Market
                    </button>
                </div>
            )}

            {/* Signal Score & Sources */}
            {(score > 0 || sources.length > 0) && (
                <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    paddingTop: '12px',
                    borderTop: '1px solid rgba(255, 255, 255, 0.05)'
                }}>
                    {score > 0 && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <span style={{ fontSize: '0.75rem', color: '#606080' }}>Signal Score:</span>
                            <div style={{
                                width: '60px',
                                height: '6px',
                                background: 'rgba(255, 255, 255, 0.1)',
                                borderRadius: '3px',
                                overflow: 'hidden'
                            }}>
                                <div style={{
                                    width: `${(score / 10) * 100}%`,
                                    height: '100%',
                                    background: score >= 7 ? '#00ff88' : score >= 5 ? '#ffa502' : '#ff4757',
                                    borderRadius: '3px'
                                }}></div>
                            </div>
                            <span style={{
                                fontFamily: 'JetBrains Mono',
                                fontSize: '0.8rem',
                                color: score >= 7 ? '#00ff88' : score >= 5 ? '#ffa502' : '#ff4757'
                            }}>
                                {score.toFixed(1)}
                            </span>
                        </div>
                    )}
                    {sources.length > 0 && (
                        <div style={{ display: 'flex', gap: '4px' }}>
                            {sources.slice(0, 3).map((src, i) => (
                                <span key={i} style={{
                                    padding: '2px 6px',
                                    background: 'rgba(138, 43, 226, 0.2)',
                                    color: '#8a2be2',
                                    borderRadius: '4px',
                                    fontSize: '0.65rem',
                                    fontWeight: '600'
                                }}>
                                    {src}
                                </span>
                            ))}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

export default TradeCard;
