import React, { useState, useEffect } from 'react';

function Leaderboard() {
    const [traders, setTraders] = useState([]);

    useEffect(() => {
        // Simulated Top Traders Data
        const mockTraders = [
            { id: 1, name: 'WhaleSniper_99', return: '+342.5%', winRate: '92%', risk: 'High', followers: '12.4k', avatar: '🐋' },
            { id: 2, name: 'AlgoChad', return: '+215.8%', winRate: '88%', risk: 'Medium', followers: '8.2k', avatar: '🤖' },
            { id: 3, name: 'QuantMaster', return: '+185.2%', winRate: '86%', risk: 'Low', followers: '15.1k', avatar: '📈' },
            { id: 4, name: 'SMC_God', return: '+164.0%', winRate: '81%', risk: 'High', followers: '5.9k', avatar: '⚡' },
            { id: 5, name: 'Macro_Oracle', return: '+142.7%', winRate: '79%', risk: 'Low', followers: '22.3k', avatar: '🔮' },
            { id: 6, name: 'ICT_Student', return: '+128.4%', winRate: '76%', risk: 'Medium', followers: '4.1k', avatar: '📚' },
            { id: 7, name: 'DegenApe', return: '+115.9%', winRate: '68%', risk: 'Extreme', followers: '3.8k', avatar: '🦍' },
            { id: 8, name: 'AlphaSeeker', return: '+98.2%', winRate: '72%', risk: 'Medium', followers: '6.5k', avatar: '🐺' },
        ];

        // Simulating API loading delay
        setTimeout(() => setTraders(mockTraders), 600);
    }, []);

    return (
        <div className="animate-fade-in">
            {/* Header */}
            <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
                <div>
                    <h2 style={{
                        fontSize: '2rem',
                        fontWeight: '800',
                        background: 'linear-gradient(90deg, #ffd700, #ff8c00)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '12px',
                        margin: 0
                    }}>
                        🏆 Copy Trading Leaderboard
                    </h2>
                    <p style={{ color: '#a0a0c0', marginTop: '8px' }}>
                        Discover and automatically mirror the strategies of top-performing quants.
                    </p>
                </div>

                <div style={{
                    background: 'rgba(255, 215, 0, 0.1)',
                    padding: '8px 16px',
                    borderRadius: '20px',
                    border: '1px solid rgba(255, 215, 0, 0.2)',
                    color: '#ffd700',
                    fontSize: '0.85rem',
                    fontWeight: '700'
                }}>
                    Season 5 Ends: 14d 08h 22m
                </div>
            </div>

            {/* Leaderboard Table */}
            <div className="glass-card" style={{ padding: '0', overflow: 'hidden' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                    <thead>
                        <tr style={{
                            background: 'rgba(0,0,0,0.4)',
                            borderBottom: '1px solid rgba(255,255,255,0.05)',
                            textAlign: 'left',
                            fontSize: '0.85rem',
                            color: '#606080',
                            letterSpacing: '1px',
                            textTransform: 'uppercase'
                        }}>
                            <th style={{ padding: '16px 24px', fontWeight: '600' }}>Rank / Trader</th>
                            <th style={{ padding: '16px 24px', fontWeight: '600' }}>30d Return</th>
                            <th style={{ padding: '16px 24px', fontWeight: '600' }}>Win Rate</th>
                            <th style={{ padding: '16px 24px', fontWeight: '600' }}>Risk Profile</th>
                            <th style={{ padding: '16px 24px', fontWeight: '600' }}>Followers</th>
                            <th style={{ padding: '16px 24px', fontWeight: '600', textAlign: 'right' }}>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {traders.map((trader, index) => (
                            <tr key={trader.id} style={{
                                borderBottom: '1px solid rgba(255,255,255,0.03)',
                                transition: 'background 0.2s ease',
                                ':hover': { background: 'rgba(255,255,255,0.02)' }
                            }}>
                                <td style={{ padding: '16px 24px' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                                        <div style={{
                                            fontSize: '1.2rem',
                                            fontWeight: '800',
                                            color: index < 3 ? '#ffd700' : '#606080',
                                            width: '24px'
                                        }}>
                                            #{index + 1}
                                        </div>
                                        <div style={{
                                            width: '40px',
                                            height: '40px',
                                            borderRadius: '50%',
                                            background: 'linear-gradient(135deg, rgba(255,255,255,0.1), rgba(255,255,255,0.05))',
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            fontSize: '1.2rem',
                                            border: '1px solid rgba(255,255,255,0.1)'
                                        }}>
                                            {trader.avatar}
                                        </div>
                                        <div style={{ fontWeight: '600', fontSize: '1.05rem' }}>
                                            {trader.name}
                                        </div>
                                    </div>
                                </td>

                                <td style={{ padding: '16px 24px' }}>
                                    <span style={{
                                        color: '#00ff88',
                                        fontWeight: '700',
                                        fontFamily: 'JetBrains Mono',
                                        fontSize: '1.1rem'
                                    }}>
                                        {trader.return}
                                    </span>
                                </td>

                                <td style={{ padding: '16px 24px' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                        <div style={{
                                            width: '60px',
                                            height: '6px',
                                            background: 'rgba(255,255,255,0.1)',
                                            borderRadius: '3px',
                                            overflow: 'hidden'
                                        }}>
                                            <div style={{
                                                width: trader.winRate,
                                                height: '100%',
                                                background: '#00d4ff',
                                                borderRadius: '3px'
                                            }} />
                                        </div>
                                        <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.9rem', color: '#e0e0e0' }}>
                                            {trader.winRate}
                                        </span>
                                    </div>
                                </td>

                                <td style={{ padding: '16px 24px' }}>
                                    <span style={{
                                        padding: '4px 10px',
                                        borderRadius: '12px',
                                        fontSize: '0.8rem',
                                        fontWeight: '600',
                                        background:
                                            trader.risk === 'Low' ? 'rgba(0, 255, 136, 0.1)' :
                                                trader.risk === 'Medium' ? 'rgba(255, 165, 2, 0.1)' :
                                                    'rgba(255, 71, 87, 0.1)',
                                        color:
                                            trader.risk === 'Low' ? '#00ff88' :
                                                trader.risk === 'Medium' ? '#ffa502' :
                                                    '#ff4757',
                                        border: `1px solid ${trader.risk === 'Low' ? 'rgba(0, 255, 136, 0.2)' :
                                                trader.risk === 'Medium' ? 'rgba(255, 165, 2, 0.2)' :
                                                    'rgba(255, 71, 87, 0.2)'
                                            }`
                                    }}>
                                        {trader.risk}
                                    </span>
                                </td>

                                <td style={{ padding: '16px 24px', color: '#a0a0c0', fontWeight: '500' }}>
                                    👤 {trader.followers}
                                </td>

                                <td style={{ padding: '16px 24px', textAlign: 'right' }}>
                                    <button
                                        style={{
                                            background: 'linear-gradient(135deg, #00d4ff, #0099ff)',
                                            border: 'none',
                                            padding: '8px 16px',
                                            borderRadius: '6px',
                                            color: '#fff',
                                            fontWeight: '700',
                                            cursor: 'pointer',
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '6px',
                                            marginLeft: 'auto',
                                            transition: 'transform 0.1s ease',
                                            boxShadow: '0 4px 15px rgba(0, 212, 255, 0.2)'
                                        }}
                                        onMouseOver={(e) => e.currentTarget.style.transform = 'translateY(-1px)'}
                                        onMouseOut={(e) => e.currentTarget.style.transform = 'translateY(0)'}
                                    >
                                        <span>⚔️</span> Copy Bot
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>

                {traders.length === 0 && (
                    <div style={{ padding: '40px', textAlign: 'center', color: '#606080' }}>
                        <div className="spinner" style={{ width: '30px', height: '30px', margin: '0 auto 16px' }}></div>
                        Fetching global ranking data...
                    </div>
                )}
            </div>

            {/* Disclaimer */}
            <div style={{ marginTop: '20px', fontSize: '0.8rem', color: '#606080', textAlign: 'center' }}>
                * Past performance is not indicative of future results. Copy trading involves substantial risk.
            </div>
        </div>
    );
}

export default Leaderboard;
