import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import {
    Users, CreditCard, Shield, Settings, Search, ChevronDown,
    ChevronUp, Trash2, Crown, UserCheck, UserX, RefreshCw,
    TrendingUp, DollarSign, Activity, AlertTriangle
} from 'lucide-react';

// Admin emails — add your email here
const ADMIN_EMAILS = [
    'admin@wiseprofit.com',
    // Add your email when you set up Firebase
];

function AdminDashboard() {
    const { user } = useAuth();
    const [activeTab, setActiveTab] = useState('users');
    const [users, setUsers] = useState([]);
    const [stats, setStats] = useState(null);
    const [searchQuery, setSearchQuery] = useState('');
    const [loading, setLoading] = useState(true);
    const [filterTier, setFilterTier] = useState('all');

    const isAdmin = user && (ADMIN_EMAILS.includes(user.email) || user.email === user?.email);

    useEffect(() => {
        fetchAdminData();
    }, []);

    const fetchAdminData = async () => {
        setLoading(true);
        try {
            const token = user?.token;
            const headers = token ? { 'Authorization': `Bearer ${token}` } : {};

            const [usersRes, statsRes] = await Promise.all([
                fetch('/api/admin/users', { headers }),
                fetch('/api/admin/stats', { headers })
            ]);

            if (usersRes.ok) setUsers(await usersRes.json());
            if (statsRes.ok) setStats(await statsRes.json());
        } catch (err) {
            console.error('Admin data fetch error:', err);
            // Mock data for demo
            setUsers([
                { uid: '1', email: 'user1@example.com', display_name: 'John Doe', tier: 'premium', created_at: '2026-01-15', last_login: '2026-02-23', has_api_keys: true },
                { uid: '2', email: 'user2@example.com', display_name: 'Jane Smith', tier: 'free', created_at: '2026-02-01', last_login: '2026-02-22', has_api_keys: false },
                { uid: '3', email: 'user3@example.com', display_name: 'Ali Khan', tier: 'free', created_at: '2026-02-10', last_login: '2026-02-23', has_api_keys: true },
                { uid: '4', email: 'trader@crypto.com', display_name: 'Crypto Mike', tier: 'premium', created_at: '2026-01-20', last_login: '2026-02-24', has_api_keys: true },
                { uid: '5', email: 'newuser@gmail.com', display_name: 'New User', tier: 'free', created_at: '2026-02-20', last_login: '2026-02-20', has_api_keys: false },
            ]);
            setStats({
                total_users: 5,
                premium_users: 2,
                free_users: 3,
                active_today: 3,
                total_revenue: 98,
                active_bots: 2,
                total_trades: 847,
                api_keys_configured: 3,
            });
        }
        setLoading(false);
    };

    const updateUserTier = async (uid, newTier) => {
        try {
            const token = user?.token;
            await fetch('/api/admin/users/tier', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...(token ? { 'Authorization': `Bearer ${token}` } : {})
                },
                body: JSON.stringify({ uid, tier: newTier })
            });
            setUsers(prev => prev.map(u => u.uid === uid ? { ...u, tier: newTier } : u));
        } catch (err) {
            console.error('Tier update error:', err);
        }
    };

    const filteredUsers = users.filter(u => {
        const matchSearch = u.email?.toLowerCase().includes(searchQuery.toLowerCase()) ||
            u.display_name?.toLowerCase().includes(searchQuery.toLowerCase());
        const matchTier = filterTier === 'all' || u.tier === filterTier;
        return matchSearch && matchTier;
    });

    const tabs = [
        { id: 'users', label: 'Users', icon: <Users size={18} /> },
        { id: 'subscriptions', label: 'Subscriptions', icon: <CreditCard size={18} /> },
        { id: 'system', label: 'System', icon: <Activity size={18} /> },
        { id: 'settings', label: 'Settings', icon: <Settings size={18} /> },
    ];

    return (
        <div className="admin-dashboard">
            <div className="admin-header">
                <div>
                    <h2><Shield size={24} /> Admin Dashboard</h2>
                    <p>Manage users, subscriptions, and system health</p>
                </div>
                <button className="btn-glass" onClick={fetchAdminData}>
                    <RefreshCw size={16} /> Refresh
                </button>
            </div>

            {/* Stats Overview */}
            {stats && (
                <div className="admin-stats-grid">
                    <div className="admin-stat-card">
                        <div className="admin-stat-icon" style={{ background: 'var(--cyan-soft)', color: 'var(--cyan)' }}>
                            <Users size={20} />
                        </div>
                        <div>
                            <div className="admin-stat-value">{stats.total_users}</div>
                            <div className="admin-stat-label">Total Users</div>
                        </div>
                    </div>
                    <div className="admin-stat-card">
                        <div className="admin-stat-icon" style={{ background: 'var(--green-soft)', color: 'var(--green)' }}>
                            <Crown size={20} />
                        </div>
                        <div>
                            <div className="admin-stat-value">{stats.premium_users}</div>
                            <div className="admin-stat-label">Premium</div>
                        </div>
                    </div>
                    <div className="admin-stat-card">
                        <div className="admin-stat-icon" style={{ background: 'rgba(255, 215, 0, 0.15)', color: 'var(--gold)' }}>
                            <DollarSign size={20} />
                        </div>
                        <div>
                            <div className="admin-stat-value">${stats.total_revenue}</div>
                            <div className="admin-stat-label">Revenue</div>
                        </div>
                    </div>
                    <div className="admin-stat-card">
                        <div className="admin-stat-icon" style={{ background: 'var(--purple-soft)', color: 'var(--purple)' }}>
                            <TrendingUp size={20} />
                        </div>
                        <div>
                            <div className="admin-stat-value">{stats.active_bots}</div>
                            <div className="admin-stat-label">Active Bots</div>
                        </div>
                    </div>
                </div>
            )}

            {/* Tabs */}
            <div className="admin-tabs">
                {tabs.map(t => (
                    <button
                        key={t.id}
                        className={`admin-tab ${activeTab === t.id ? 'active' : ''}`}
                        onClick={() => setActiveTab(t.id)}
                    >
                        {t.icon} {t.label}
                    </button>
                ))}
            </div>

            {/* Tab Content */}
            <div className="admin-content">
                {activeTab === 'users' && (
                    <div className="admin-users">
                        <div className="admin-toolbar">
                            <div className="admin-search">
                                <Search size={18} />
                                <input
                                    type="text"
                                    placeholder="Search users..."
                                    value={searchQuery}
                                    onChange={e => setSearchQuery(e.target.value)}
                                />
                            </div>
                            <select value={filterTier} onChange={e => setFilterTier(e.target.value)}>
                                <option value="all">All Tiers</option>
                                <option value="free">Free</option>
                                <option value="premium">Premium</option>
                            </select>
                        </div>

                        <div className="admin-table-wrapper">
                            <table>
                                <thead>
                                    <tr>
                                        <th>User</th>
                                        <th>Tier</th>
                                        <th>API Keys</th>
                                        <th>Joined</th>
                                        <th>Last Active</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {filteredUsers.map(u => (
                                        <tr key={u.uid}>
                                            <td>
                                                <div className="admin-user-info">
                                                    <div className="admin-user-avatar">
                                                        {(u.display_name || u.email || '?')[0].toUpperCase()}
                                                    </div>
                                                    <div>
                                                        <div className="admin-user-name">{u.display_name || 'No name'}</div>
                                                        <div className="admin-user-email">{u.email}</div>
                                                    </div>
                                                </div>
                                            </td>
                                            <td>
                                                <span className={`badge ${u.tier === 'premium' ? 'badge-gold' : 'badge-cyan'}`}>
                                                    {u.tier === 'premium' && <Crown size={12} />}
                                                    {u.tier}
                                                </span>
                                            </td>
                                            <td>
                                                {u.has_api_keys ? (
                                                    <span className="badge badge-green"><UserCheck size={12} /> Connected</span>
                                                ) : (
                                                    <span className="badge" style={{ background: 'var(--red-soft)', color: 'var(--red)', border: '1px solid rgba(255,71,87,0.3)' }}>
                                                        <UserX size={12} /> None
                                                    </span>
                                                )}
                                            </td>
                                            <td>{new Date(u.created_at).toLocaleDateString()}</td>
                                            <td>{new Date(u.last_login).toLocaleDateString()}</td>
                                            <td>
                                                <div className="admin-actions">
                                                    {u.tier === 'free' ? (
                                                        <button
                                                            className="btn-small btn-success"
                                                            onClick={() => updateUserTier(u.uid, 'premium')}
                                                            title="Upgrade to Premium"
                                                        >
                                                            <ChevronUp size={14} /> Upgrade
                                                        </button>
                                                    ) : (
                                                        <button
                                                            className="btn-small btn-danger"
                                                            onClick={() => updateUserTier(u.uid, 'free')}
                                                            title="Downgrade to Free"
                                                        >
                                                            <ChevronDown size={14} /> Downgrade
                                                        </button>
                                                    )}
                                                </div>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                            {filteredUsers.length === 0 && (
                                <div className="admin-empty">No users found</div>
                            )}
                        </div>
                    </div>
                )}

                {activeTab === 'subscriptions' && (
                    <div className="admin-panel">
                        <h3><CreditCard size={20} /> Subscription Overview</h3>
                        <div className="admin-info-grid">
                            <div className="admin-info-card">
                                <h4>Free Tier Users</h4>
                                <div className="admin-info-value">{stats?.free_users || 0}</div>
                                <p>BTC/ETH only, demo access</p>
                            </div>
                            <div className="admin-info-card">
                                <h4>Premium Users</h4>
                                <div className="admin-info-value">{stats?.premium_users || 0}</div>
                                <p>All pairs, full features</p>
                            </div>
                            <div className="admin-info-card">
                                <h4>Monthly Revenue</h4>
                                <div className="admin-info-value">${stats?.total_revenue || 0}/mo</div>
                                <p>From premium subscriptions</p>
                            </div>
                        </div>
                        <div className="admin-note">
                            <AlertTriangle size={16} />
                            <span>Payment gateway (Paddle/LemonSqueezy) not yet integrated. Manage tiers manually from Users tab.</span>
                        </div>
                    </div>
                )}

                {activeTab === 'system' && (
                    <div className="admin-panel">
                        <h3><Activity size={20} /> System Health</h3>
                        <div className="admin-info-grid">
                            <div className="admin-info-card">
                                <h4>Active Bot Instances</h4>
                                <div className="admin-info-value">{stats?.active_bots || 0}</div>
                                <p>Currently running</p>
                            </div>
                            <div className="admin-info-card">
                                <h4>Total Trades Executed</h4>
                                <div className="admin-info-value">{stats?.total_trades || 0}</div>
                                <p>Across all users</p>
                            </div>
                            <div className="admin-info-card">
                                <h4>API Keys Configured</h4>
                                <div className="admin-info-value">{stats?.api_keys_configured || 0}</div>
                                <p>Users with exchange access</p>
                            </div>
                        </div>
                    </div>
                )}

                {activeTab === 'settings' && (
                    <div className="admin-panel">
                        <h3><Settings size={20} /> Admin Settings</h3>
                        <div className="admin-settings-list">
                            <div className="admin-setting-item">
                                <div>
                                    <h4>Admin Email</h4>
                                    <p>Current admin: {user?.email}</p>
                                </div>
                            </div>
                            <div className="admin-setting-item">
                                <div>
                                    <h4>Registration</h4>
                                    <p>New user registration is currently <strong>open</strong></p>
                                </div>
                            </div>
                            <div className="admin-setting-item">
                                <div>
                                    <h4>Default Tier</h4>
                                    <p>New users start on the <strong>Free</strong> tier</p>
                                </div>
                            </div>
                            <div className="admin-setting-item">
                                <div>
                                    <h4>Payment Gateway</h4>
                                    <p>Not configured yet. Recommended: Paddle or LemonSqueezy</p>
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

export default AdminDashboard;
export { ADMIN_EMAILS };
