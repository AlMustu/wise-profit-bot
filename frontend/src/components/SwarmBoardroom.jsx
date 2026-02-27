import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Activity, ShieldAlert, Cpu, Route, Terminal } from 'lucide-react';

const SwarmBoardroom = () => {
    const [logs, setLogs] = useState([]);
    const [isActive, setIsActive] = useState(true);
    const scrollRef = useRef(null);

    useEffect(() => {
        let intervalId;

        const fetchLogs = async () => {
            if (!isActive) return;
            try {
                const token = localStorage.getItem('token');
                const res = await fetch('/api/swarm/logs', {
                    headers: { Authorization: `Bearer ${token}` }
                });
                if (res.ok) {
                    const data = await res.json();
                    // Filter out duplicates and keep latest 50
                    setLogs(prevLogs => {
                        const newLogs = data.filter(d => !prevLogs.some(p => p.timestamp === d.timestamp && p.thought === d.thought));
                        const merged = [...newLogs, ...prevLogs].sort((a, b) => b.timestamp - a.timestamp).slice(0, 50);
                        return merged;
                    });
                }
            } catch (err) {
                console.error("Failed to fetch swarm logs", err);
            }
        };

        // Initial fetch
        fetchLogs();

        // Poll every 3 seconds for new thoughts
        intervalId = setInterval(fetchLogs, 3000);

        return () => clearInterval(intervalId);
    }, [isActive]);

    // Auto-scroll to top when new logs arrive (since they are prepended)
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = 0;
        }
    }, [logs]);

    const getAgentIcon = (agent) => {
        if (agent.includes('Risk Officer')) return <ShieldAlert className="w-5 h-5 text-red-400" />;
        if (agent.includes('Alpha Analyst')) return <Cpu className="w-5 h-5 text-cyan-400" />;
        if (agent.includes('Execution')) return <Route className="w-5 h-5 text-emerald-400" />;
        return <Terminal className="w-5 h-5 text-gray-400" />;
    };

    const getLevelStyle = (level) => {
        switch (level) {
            case 'warning': return 'border-red-500/30 bg-red-900/10 text-red-200';
            case 'success': return 'border-emerald-500/30 bg-emerald-900/10 text-emerald-200';
            case 'info':
            default: return 'border-cyan-500/20 bg-slate-800/50 text-slate-300';
        }
    };

    return (
        <div className="bg-slate-900 border border-slate-700/50 rounded-xl overflow-hidden flex flex-col h-full shadow-2xl">
            {/* Header */}
            <div className="p-4 border-b border-slate-700/50 bg-slate-800/80 backdrop-blur flex justify-between items-center">
                <div className="flex items-center space-x-3">
                    <div className="p-2 bg-indigo-500/20 rounded-lg">
                        <Activity className="w-5 h-5 text-indigo-400" />
                    </div>
                    <div>
                        <h2 className="text-lg font-bold text-white tracking-wide">The Boardroom</h2>
                        <p className="text-xs text-slate-400">Live AI Swarm Consensus Feed</p>
                    </div>
                </div>

                {/* Connection Status indicator */}
                <div className="flex items-center space-x-2">
                    <span className="text-xs text-slate-400 uppercase tracking-widest font-semibold flex items-center">
                        <span className={`w-2 h-2 rounded-full mr-2 ${isActive ? 'bg-emerald-400 animate-pulse' : 'bg-red-400'}`}></span>
                        Neural Link {isActive ? 'Active' : 'Offline'}
                    </span>
                    <button
                        onClick={() => setIsActive(!isActive)}
                        className="ml-2 text-xs bg-slate-700 hover:bg-slate-600 px-2 py-1 rounded transition-colors"
                    >
                        {isActive ? 'Pause' : 'Resume'}
                    </button>
                </div>
            </div>

            {/* Log Container */}
            <div
                ref={scrollRef}
                className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar"
                style={{ maxHeight: '400px' }}
            >
                <AnimatePresence initial={false}>
                    {logs.length === 0 ? (
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="text-center py-10 text-slate-500 italic font-mono text-sm"
                        >
                            Listening for cross-agent neuro-chatter...
                        </motion.div>
                    ) : (
                        logs.map((log, index) => (
                            <motion.div
                                key={`${log.timestamp}-${index}`}
                                initial={{ opacity: 0, y: -20, scale: 0.95 }}
                                animate={{ opacity: 1, y: 0, scale: 1 }}
                                transition={{ duration: 0.3, type: "spring", stiffness: 200 }}
                                className={`flex space-x-3 p-3 rounded-lg border backdrop-blur-sm ${getLevelStyle(log.level)}`}
                            >
                                <div className="flex-shrink-0 mt-0.5">
                                    {getAgentIcon(log.agent)}
                                </div>

                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="text-xs font-bold uppercase tracking-wider opacity-80">
                                            {log.agent}
                                        </span>
                                        <span className="text-[10px] font-mono opacity-50">
                                            {new Date(log.timestamp).toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                                        </span>
                                    </div>
                                    <p className="text-sm font-mono leading-relaxed break-words">
                                        {log.thought}
                                    </p>
                                </div>
                            </motion.div>
                        ))
                    )}
                </AnimatePresence>
            </div>

            {/* Decorative Footer */}
            <div className="h-1 bg-gradient-to-r from-transparent via-indigo-500/50 to-transparent"></div>
        </div>
    );
};

export default SwarmBoardroom;
