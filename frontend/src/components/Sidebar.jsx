import React, { useState, useEffect } from 'react';

const navItems = [
    { id: 'command-center', icon: '📊', label: 'Command Center', badge: null },
    { id: 'module-health', icon: '🔧', label: 'Module Health', badge: '111' },
    { id: 'macro-monitor', icon: '🌍', label: 'Macro Monitor', badge: null },
    { id: 'quant-models', icon: '🔬', label: 'Quant Models', badge: null },
    { id: 'ai-brain', icon: '🧠', label: 'AI Brain', badge: 'NEW' },
    { id: 'trade-feed', icon: '📜', label: 'Trade Feed', badge: null },
    { id: 'backtest-engine', icon: '🧪', label: 'Backtest Engine', badge: 'NEW' },
    { id: 'settings', icon: '⚙️', label: 'Global Settings', badge: null },
    { id: 'admin', icon: '🛡️', label: 'Admin Panel', badge: 'ADMIN' },
];

function Sidebar({ activePage, setActivePage, isOnline, stats }) {
    const [time, setTime] = useState(new Date());
    const [moduleCount, setModuleCount] = useState(0);

    // Update clock
    useEffect(() => {
        const timer = setInterval(() => setTime(new Date()), 1000);
        return () => clearInterval(timer);
    }, []);

    // Animate module counter
    useEffect(() => {
        const target = 111;
        const timer = setInterval(() => {
            setModuleCount(prev => {
                if (prev >= target) return target;
                return prev + Math.ceil((target - prev) / 5);
            });
        }, 50);
        return () => clearInterval(timer);
    }, []);

    const formatUptime = () => {
        // Simple uptime display
        const hours = Math.floor((Date.now() % (24 * 60 * 60 * 1000)) / (60 * 60 * 1000));
        const mins = Math.floor((Date.now() % (60 * 60 * 1000)) / (60 * 1000));
        return `${hours}h ${mins}m`;
    };

    return (
        <aside className="sidebar">
            {/* Premium Logo */}
            <div className="sidebar-logo">
                <span className="sidebar-logo-icon">💰</span>
                <div className="sidebar-logo-text">
                    <span style={{ color: '#00ff88' }}>WISE</span>
                    <span style={{ color: '#00d4ff' }}> PROFIT</span>
                </div>
            </div>

            {/* Navigation */}
            <nav className="nav-section">
                <div className="nav-title">Navigation</div>
                {navItems.map((item, index) => (
                    <div
                        key={item.id}
                        className={`nav-item ${activePage === item.id ? 'active' : ''}`}
                        onClick={() => setActivePage(item.id)}
                        style={{ animationDelay: `${index * 0.05}s` }}
                    >
                        <span className="nav-icon">{item.icon}</span>
                        <span style={{ flex: 1 }}>{item.label}</span>
                        {item.badge && (
                            <span style={{
                                background: item.badge === 'NEW' ? 'linear-gradient(135deg, #ff006e, #8a2be2)' : 'rgba(0, 212, 255, 0.2)',
                                color: item.badge === 'NEW' ? 'white' : '#00d4ff',
                                padding: '2px 8px',
                                borderRadius: '10px',
                                fontSize: '0.65rem',
                                fontWeight: '700'
                            }}>
                                {item.badge}
                            </span>
                        )}
                    </div>
                ))}
            </nav>

            {/* Quick Stats */}
            <div style={{ marginTop: 'auto', paddingTop: '20px' }}>
                {/* Clock */}
                <div style={{
                    textAlign: 'center',
                    padding: '16px',
                    marginBottom: '12px',
                    background: 'rgba(26, 26, 46, 0.6)',
                    borderRadius: '12px',
                    border: '1px solid rgba(255, 255, 255, 0.05)'
                }}>
                    <div style={{ fontFamily: 'JetBrains Mono', fontSize: '1.5rem', fontWeight: '600', color: '#00d4ff' }}>
                        {time.toLocaleTimeString('en-US', { hour12: false })}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: '#606080', marginTop: '4px' }}>
                        {time.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
                    </div>
                </div>

                {/* Bot Status */}
                <div className={`bot-status ${isOnline ? 'running' : 'stopped'}`}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '16px' }}>
                        <span className={`status-dot ${isOnline ? 'online' : 'offline'}`}></span>
                        <span style={{
                            color: isOnline ? '#00ff88' : '#ff4757',
                            fontWeight: '700',
                            fontSize: '0.9rem',
                            letterSpacing: '1px'
                        }}>
                            {isOnline ? 'TRADING ACTIVE' : 'BOT OFFLINE'}
                        </span>
                    </div>

                    {stats && (
                        <div style={{ fontSize: '0.85rem' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                                <span style={{ color: '#606080' }}>Total P&L</span>
                                <span style={{
                                    color: stats.total_pnl >= 0 ? '#00ff88' : '#ff4757',
                                    fontWeight: '600',
                                    fontFamily: 'JetBrains Mono'
                                }}>
                                    {stats.total_pnl >= 0 ? '+' : ''}${stats.total_pnl?.toLocaleString()}
                                </span>
                            </div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                                <span style={{ color: '#606080' }}>Win Rate</span>
                                <span style={{ color: '#00d4ff', fontWeight: '600', fontFamily: 'JetBrains Mono' }}>
                                    {stats.win_rate}%
                                </span>
                            </div>
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                <span style={{ color: '#606080' }}>Open Trades</span>
                                <span style={{ color: '#fff', fontWeight: '600', fontFamily: 'JetBrains Mono' }}>
                                    {stats.open_positions}
                                </span>
                            </div>
                        </div>
                    )}
                </div>

                {/* Module Counter */}
                <div style={{
                    marginTop: '16px',
                    padding: '20px',
                    background: 'linear-gradient(145deg, rgba(0, 255, 136, 0.1), rgba(0, 212, 255, 0.05))',
                    borderRadius: '16px',
                    border: '1px solid rgba(0, 255, 136, 0.2)',
                    position: 'relative',
                    overflow: 'hidden'
                }}>
                    {/* Background glow */}
                    <div style={{
                        position: 'absolute',
                        top: '-50%',
                        left: '-50%',
                        width: '200%',
                        height: '200%',
                        background: 'radial-gradient(ellipse at center, rgba(0, 255, 136, 0.1) 0%, transparent 60%)',
                        animation: 'pulse 4s ease-in-out infinite'
                    }}></div>

                    <div style={{ position: 'relative', zIndex: 1 }}>
                        <div style={{ fontSize: '0.7rem', color: '#606080', marginBottom: '8px', letterSpacing: '2px' }}>
                            ACTIVE MODULES
                        </div>
                        <div style={{
                            fontSize: '2.5rem',
                            fontWeight: '800',
                            background: 'linear-gradient(135deg, #00ff88, #00d4ff)',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                            fontFamily: 'JetBrains Mono'
                        }}>
                            {moduleCount}
                        </div>
                        <div style={{
                            fontSize: '0.8rem',
                            color: '#00d4ff',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            marginTop: '4px'
                        }}>
                            <span style={{
                                width: '6px',
                                height: '6px',
                                background: '#00ff88',
                                borderRadius: '50%',
                                boxShadow: '0 0 8px #00ff88',
                                animation: 'pulse 2s ease-in-out infinite'
                            }}></span>
                            All Systems Operational
                        </div>
                    </div>
                </div>

                {/* Version */}
                <div style={{
                    textAlign: 'center',
                    marginTop: '16px',
                    fontSize: '0.7rem',
                    color: '#404055'
                }}>
                    Wise Profit v2.0 Ultimate
                </div>
            </div>
        </aside>
    );
}

export default Sidebar;
