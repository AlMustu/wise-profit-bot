import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { LogOut, User, ChevronDown, Zap } from 'lucide-react';
import AlertDropdown from './AlertDropdown';

function Header() {
    const { user, logout, isAuthenticated, getToken } = useAuth();
    const navigate = useNavigate();
    const [showMenu, setShowMenu] = useState(false);
    const [userTier, setUserTier] = useState('free');

    useEffect(() => {
        const fetchTier = async () => {
            if (!user) return;
            try {
                const token = await getToken();
                const res = await fetch('/api/user/tier-info', {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                if (res.ok) {
                    const data = await res.json();
                    setUserTier(data.tier || 'free');
                }
            } catch (err) {
                console.error("Failed to fetch tier info", err);
            }
        };
        fetchTier();
    }, [user, getToken]);

    const handleLogout = async () => {
        await logout();
        navigate('/');
    };

    return (
        <header className="header">
            <div>
                <h1 className="header-title">WISE PROFIT</h1>
                <p className="header-subtitle">AUTONOMOUS CRYPTO TRADING • 100+ AI MODULES • REAL-TIME EXECUTION</p>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
                <AlertDropdown />

                {userTier !== 'premium' && isAuthenticated && (
                    <button
                        className="btn btn-primary"
                        style={{ padding: '8px 16px', fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '8px' }}
                        onClick={() => navigate('/pricing')}
                    >
                        <Zap size={16} /> Upgrade to Premium
                    </button>
                )}

                {isAuthenticated && user && (
                    <div className="user-menu" onClick={() => setShowMenu(!showMenu)}>
                        <div className="user-avatar">
                            {user.photoURL ? (
                                <img src={user.photoURL} alt="" />
                            ) : (
                                <User size={18} />
                            )}
                        </div>
                        <span className="user-name">{user.displayName || user.email}</span>
                        <ChevronDown size={14} />
                        {showMenu && (
                            <div className="user-dropdown">
                                <div className="dropdown-info">
                                    <small>{user.email}</small>
                                </div>
                                <button onClick={handleLogout} className="dropdown-item">
                                    <LogOut size={16} /> Sign Out
                                </button>
                            </div>
                        )}
                    </div>
                )}
            </div>
        </header>
    );
}

export default Header;
