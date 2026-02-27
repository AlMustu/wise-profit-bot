import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import AdminDashboard from './pages/AdminDashboard';
import CommandCenter from './pages/CommandCenter';
import ModuleHealth from './pages/ModuleHealth';
import MacroDashboard from './pages/MacroDashboard';
import QuantModels from './pages/QuantModels';
import AIBrain from './pages/AIBrain';
import TradeFeed from './pages/TradeFeed';
import Settings from './pages/Settings';
import BacktestEngine from './pages/BacktestEngine';
import PricingPage from './pages/PricingPage';
import Leaderboard from './pages/Leaderboard';
import NewsTerminal from './pages/NewsTerminal';
import PortfolioTracker from './pages/PortfolioTracker';

function Dashboard() {
    const [activePage, setActivePage] = useState('command-center');
    const [stats, setStats] = useState(null);
    const [isOnline, setIsOnline] = useState(true);
    const { getToken } = useAuth();

    useEffect(() => {
        const fetchStats = async () => {
            try {
                const token = await getToken();
                const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
                const response = await fetch('/api/stats', { headers });
                if (response.ok) {
                    const data = await response.json();
                    setStats(data);
                    setIsOnline(true);
                }
            } catch (error) {
                console.error('API Error:', error);
                setIsOnline(false);
                setStats({
                    total_pnl: 12847.53,
                    daily_pnl: 523.12,
                    win_rate: 73.5,
                    open_positions: 3,
                    total_trades: 847,
                    sharpe_ratio: 2.34,
                    max_drawdown: -4.2,
                });
            }
        };

        fetchStats();
        const interval = setInterval(fetchStats, 30000);
        return () => clearInterval(interval);
    }, []);

    const renderPage = () => {
        switch (activePage) {
            case 'command-center': return <CommandCenter stats={stats} />;
            case 'module-health': return <ModuleHealth />;
            case 'macro-dashboard': return <MacroDashboard />;
            case 'portfolio-tracker': return <PortfolioTracker />;
            case 'quant-models': return <QuantModels />;
            case 'ai-brain': return <AIBrain />;
            case 'leaderboard': return <Leaderboard />;
            case 'trade-feed': return <TradeFeed />;
            case 'news-terminal': return <NewsTerminal />;
            case 'settings': return <Settings />;
            case 'backtest-engine': return <BacktestEngine />;
            case 'api-management': return <Settings />;
            case 'admin': return <AdminDashboard />;
            default: return <CommandCenter stats={stats} />;
        }
    };

    return (
        <div className="app">
            <Sidebar
                activePage={activePage}
                setActivePage={setActivePage}
                isOnline={isOnline}
                stats={stats}
            />
            <main className="main-content">
                <Header />
                {renderPage()}
            </main>
        </div>
    );
}

function AppRoutes() {
    const { isAuthenticated, loading } = useAuth();

    if (loading) {
        return (
            <div className="auth-loading">
                <div className="loading-spinner" />
                <p>Initializing Wise Profit...</p>
            </div>
        );
    }

    return (
        <Routes>
            {/* Public Routes */}
            <Route path="/" element={
                isAuthenticated ? <Navigate to="/dashboard" replace /> : <LandingPage />
            } />
            <Route path="/login" element={
                isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />
            } />

            {/* Demo Route (accessible without login) */}
            <Route path="/demo" element={<Dashboard />} />

            {/* Protected Routes */}
            <Route path="/dashboard" element={
                <ProtectedRoute>
                    <Dashboard />
                </ProtectedRoute>
            } />

            {/* Admin Route */}
            <Route path="/admin" element={
                <ProtectedRoute>
                    <Dashboard />
                </ProtectedRoute>
            } />

            {/* Pricing Route */}
            <Route path="/pricing" element={
                <ProtectedRoute>
                    <PricingPage />
                </ProtectedRoute>
            } />

            {/* Catch-all redirect */}
            <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
    );
}

function App() {
    return (
        <Router>
            <AuthProvider>
                <AppRoutes />
            </AuthProvider>
        </Router>
    );
}

export default App;
