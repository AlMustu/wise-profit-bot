import React, { useState, useEffect } from 'react';
import { Bell, X, CheckCircle, AlertTriangle, Info, ShieldAlert } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';

const AlertDropdown = () => {
    const [isOpen, setIsOpen] = useState(false);
    const [alerts, setAlerts] = useState([]);
    const [unreadCount, setUnreadCount] = useState(0);

    const fetchAlerts = async () => {
        try {
            const res = await axios.get('/api/alerts', {
                headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
            });
            if (res.data) {
                setAlerts(res.data);
                setUnreadCount(res.data.filter(a => !a.read).length);
            }
        } catch (err) {
            console.error("Failed to fetch alerts:", err);
        }
    };

    useEffect(() => {
        fetchAlerts();
        const interval = setInterval(fetchAlerts, 15000); // Check every 15s
        return () => clearInterval(interval);
    }, []);

    const handleClearAlerts = async () => {
        try {
            await axios.post('/api/alerts/clear', {}, {
                headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
            });
            setUnreadCount(0);
            setAlerts(alerts.map(a => ({ ...a, read: true })));
        } catch (err) {
            console.error("Failed to clear alerts", err);
        }
    };

    const getIcon = (level) => {
        switch (level) {
            case 'CRITICAL': return <ShieldAlert className="w-5 h-5 text-red-500" />;
            case 'WARNING': return <AlertTriangle className="w-5 h-5 text-orange-400" />;
            case 'SUCCESS': return <CheckCircle className="w-5 h-5 text-green-400" />;
            default: return <Info className="w-5 h-5 text-blue-400" />;
        }
    };

    const getBorderColor = (level) => {
        switch (level) {
            case 'CRITICAL': return 'border-red-500/30 bg-red-500/5';
            case 'WARNING': return 'border-orange-500/30 bg-orange-500/5';
            case 'SUCCESS': return 'border-green-500/30 bg-green-500/5';
            default: return 'border-blue-500/30 bg-blue-500/5';
        }
    };

    return (
        <div className="relative">
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="relative p-2 text-gray-400 hover:text-white transition-colors bg-white/5 border border-white/10 rounded-full hover:bg-white/10"
            >
                <Bell className="w-5 h-5" />
                {unreadCount > 0 && (
                    <span className="absolute top-0 right-0 flex h-4 w-4">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-4 w-4 bg-red-500 justify-center items-center text-[9px] font-bold text-white">
                            {unreadCount > 9 ? '9+' : unreadCount}
                        </span>
                    </span>
                )}
            </button>

            <AnimatePresence>
                {isOpen && (
                    <motion.div
                        initial={{ opacity: 0, y: 10, scale: 0.95 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 10, scale: 0.95 }}
                        className="absolute right-0 mt-3 w-80 md:w-96 bg-[#0f172a] border border-white/10 rounded-2xl shadow-2xl z-50 overflow-hidden"
                    >
                        <div className="p-4 border-b border-white/10 flex items-center justify-between bg-black/20">
                            <h3 className="font-bold text-white flex items-center gap-2">
                                <Bell className="w-4 h-4 text-indigo-400" /> System Alerts
                            </h3>
                            <div className="flex items-center gap-3">
                                {unreadCount > 0 && (
                                    <button onClick={handleClearAlerts} className="text-xs text-indigo-400 hover:text-indigo-300 font-medium">Mark all read</button>
                                )}
                                <button onClick={() => setIsOpen(false)} className="text-gray-500 hover:text-white">
                                    <X className="w-4 h-4" />
                                </button>
                            </div>
                        </div>

                        <div className="max-h-[400px] overflow-y-auto">
                            {alerts.length === 0 ? (
                                <div className="p-8 text-center text-gray-500 flex flex-col items-center gap-2">
                                    <Bell className="w-8 h-8 opacity-20" />
                                    <p>No recent alerts</p>
                                </div>
                            ) : (
                                <div className="flex flex-col">
                                    {alerts.map((alert, idx) => (
                                        <div
                                            key={alert.id || idx}
                                            className={`p-4 border-b border-white/5 relative ${getBorderColor(alert.level)} ${alert.read ? 'opacity-70' : ''}`}
                                        >
                                            {!alert.read && <div className="absolute left-0 top-0 bottom-0 w-1 bg-blue-500"></div>}
                                            <div className="flex items-start gap-3">
                                                <div className="mt-1">{getIcon(alert.level)}</div>
                                                <div className="flex-1">
                                                    <div className="flex items-center justify-between mb-1">
                                                        <span className="text-sm font-bold text-white">{alert.title}</span>
                                                        <span className="text-[10px] text-gray-500 font-mono">
                                                            {new Date(alert.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                                        </span>
                                                    </div>
                                                    <p className="text-xs text-gray-400 line-clamp-2 leading-relaxed">{alert.message}</p>
                                                    <div className="mt-2 inline-block px-2 py-0.5 rounded text-[9px] uppercase font-bold bg-white/5 border border-white/10 text-gray-400">
                                                        {alert.category}
                                                    </div>
                                                </div>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};

export default AlertDropdown;
