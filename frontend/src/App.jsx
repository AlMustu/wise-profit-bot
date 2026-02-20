import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import CommandCenter from './pages/CommandCenter';
import ModuleHealth from './pages/ModuleHealth';
import MacroMonitor from './pages/MacroMonitor';
import QuantModels from './pages/QuantModels';
import AIBrain from './pages/AIBrain';
import TradeFeed from './pages/TradeFeed';
import Settings from './pages/Settings';
import BacktestEngine from './pages/BacktestEngine';

function App() {
    const [activePage, setActivePage] = useState('command-center');
    const [stats, setStats] = useState(null);
    const [isOnline, setIsOnline] = useState(true);

    // Fetch stats on mount and every 30 seconds
    useEffect(() => {
        const fetchStats = async () => {
            try {
                const response = await fetch('/api/stats');
                if (response.ok) {
                    const data = await response.json();
                    setStats(data);
                    setIsOnline(true);
                }
            } catch (error) {
                console.error('API Error:', error);
                setIsOnline(false);
                // Use mock stats when offline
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
            case 'command-center':
                return <CommandCenter stats={stats} />;
            case 'module-health':
                return <ModuleHealth />;
            case 'macro-monitor':
                return <MacroMonitor />;
            case 'quant-models':
                return <QuantModels />;
            case 'ai-brain':
                return <AIBrain />;
            case 'trade-feed':
                return <TradeFeed />;
            case 'settings':
                return <Settings />;
            case 'backtest-engine':
                return <BacktestEngine />;
            case 'api-management':
                return <Settings />;
            default:
                return <CommandCenter stats={stats} />;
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

export default App;
