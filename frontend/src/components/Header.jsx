import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { LogOut, User, ChevronDown } from 'lucide-react';

function Header() {
    const { user, logout, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const [showMenu, setShowMenu] = useState(false);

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
        </header>
    );
}

export default Header;
