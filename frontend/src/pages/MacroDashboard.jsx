import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Activity, TrendingUp, TrendingDown, DollarSign, BarChart2, AlertTriangle, ArrowRight } from 'lucide-react';
import axios from 'axios';

const MacroDashboard = () => {
    const [macroData, setMacroData] = useState(null);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 60000); // refresh every minute
        return () => clearInterval(interval);
    }, []);

    const fetchData = async () => {
        try {
            const res = await axios.get('/api/macro-dashboard');
            if (res.data) {
                setMacroData(res.data);
            }
        } catch (err) {
            console.error("Failed to fetch macro data:", err);
        } finally {
            setIsLoading(false);
        }
    };

    if (isLoading) {
        return (
            <div className="flex-1 flex justify-center items-center backdrop-blur-md bg-black/40">
                <Activity className="w-12 h-12 text-blue-500 animate-spin" />
            </div>
        );
    }

    if (!macroData) {
        return <div className="text-white text-center mt-20">Failed to load macro dashboard.</div>;
    }

    const { fear_and_greed, traditional_macro, etf_flows } = macroData;

    // Helper for Fear and Greed gauge
    const getFngColor = (value) => {
        if (value <= 25) return 'text-red-500 bg-red-500';
        if (value <= 45) return 'text-orange-400 bg-orange-400';
        if (value <= 55) return 'text-yellow-400 bg-yellow-400';
        if (value <= 75) return 'text-green-400 bg-green-400';
        return 'text-emerald-500 bg-emerald-500';
    };

    return (
        <div className="flex-1 overflow-y-auto w-full">
            <div className="p-8 max-w-7xl mx-auto space-y-8">

                {/* Header Section */}
                <div className="flex flex-col md:flex-row items-start md:items-center justify-between mb-8">
                    <div>
                        <h1 className="text-4xl font-black text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-indigo-600 mb-2">
                            On-Chain & Macro Terminal
                        </h1>
                        <p className="text-blue-300/60 font-medium">Live DXY, ETF Flows, and Global Liquidity Metrics</p>
                    </div>
                    <div className="flex items-center gap-2 mt-4 md:mt-0 font-mono text-sm bg-white/5 px-4 py-2 border border-white/10 rounded-lg">
                        <Activity className="w-4 h-4 text-green-400/70" />
                        <span className="text-gray-400">DATA DELAY: <span className="text-green-400 font-bold">~50ms</span></span>
                    </div>
                </div>

                {/* Top 3 Metric Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

                    {/* Fear & Greed Gauge */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 relative overflow-hidden shadow-2xl flex flex-col justify-between"
                    >
                        <div className="flex items-center justify-between mb-6">
                            <div className="flex items-center gap-2">
                                <AlertTriangle className={`w-5 h-5 ${getFngColor(fear_and_greed?.value).split(' ')[0]}`} />
                                <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">Crypto Fear & Greed</h3>
                            </div>
                            <span className={`px-2 py-1 rounded text-xs font-bold border ${fear_and_greed?.change >= 0 ? 'bg-green-500/10 text-green-400 border-green-500/20' : 'bg-red-500/10 text-red-400 border-red-500/20'}`}>
                                {fear_and_greed?.change >= 0 ? '+' : ''}{fear_and_greed?.change} Today
                            </span>
                        </div>

                        <div className="flex items-end gap-4">
                            <span className={`text-6xl font-black ${getFngColor(fear_and_greed?.value).split(' ')[0]}`}>
                                {fear_and_greed?.value}
                            </span>
                            <div className="mb-2 uppercase tracking-wide font-bold text-gray-300">
                                {fear_and_greed?.classification}
                            </div>
                        </div>

                        {/* Simple visual gauge bar */}
                        <div className="w-full bg-white/10 h-2 mt-6 rounded-full overflow-hidden flex">
                            <div className="h-full bg-red-500 w-1/4"></div>
                            <div className="h-full bg-orange-400 w-1/4"></div>
                            <div className="h-full bg-yellow-400 w-1/4"></div>
                            <div className="h-full bg-green-500 w-1/4 relative">
                                <div
                                    className="absolute top-0 bottom-0 w-1 bg-white shadow-[0_0_8px_fff]"
                                    style={{ left: `${fear_and_greed?.value}%` }}
                                />
                            </div>
                        </div>
                    </motion.div>

                    {/* DXY (Dollar Index) */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: 0.1 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 flex flex-col justify-between"
                    >
                        <div className="flex items-center justify-between mb-6">
                            <div className="flex items-center gap-2">
                                <DollarSign className="w-5 h-5 text-indigo-400" />
                                <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">US Dollar Index (DXY)</h3>
                            </div>
                        </div>

                        <div className="flex items-end gap-4">
                            <span className="text-5xl font-black text-white">
                                {traditional_macro?.dxy?.value}
                            </span>
                        </div>

                        <div className="mt-4 flex items-center justify-between">
                            <span className={`text-sm font-bold flex items-center gap-1 ${traditional_macro?.dxy?.change_pct > 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {traditional_macro?.dxy?.change_pct > 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                                {traditional_macro?.dxy?.change_pct}%
                            </span>
                            <span className={`text-xs px-2 py-1 rounded font-bold uppercase border ${traditional_macro?.dxy?.status === 'BULLISH_FOR_CRYPTO' ? 'text-green-400 border-green-500/20 bg-green-500/10' : 'text-red-400 border-red-500/20 bg-red-500/10'}`}>
                                {traditional_macro?.dxy?.status.replace(/_/g, ' ')}
                            </span>
                        </div>
                    </motion.div>

                    {/* S&P 500 (SPY) */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: 0.2 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 flex flex-col justify-between"
                    >
                        <div className="flex items-center justify-between mb-6">
                            <div className="flex items-center gap-2">
                                <BarChart2 className="w-5 h-5 text-blue-400" />
                                <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">S&P 500 (SPY)</h3>
                            </div>
                        </div>

                        <div className="flex items-end gap-4">
                            <span className="text-5xl font-black text-white">
                                {traditional_macro?.spy?.value}
                            </span>
                        </div>

                        <div className="mt-4 flex items-center justify-between">
                            <span className={`text-sm font-bold flex items-center gap-1 ${traditional_macro?.spy?.change_pct > 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {traditional_macro?.spy?.change_pct > 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                                {traditional_macro?.spy?.change_pct}%
                            </span>
                            <span className={`text-xs px-2 py-1 rounded font-bold uppercase border ${traditional_macro?.spy?.status === 'BULLISH_FOR_CRYPTO' ? 'text-green-400 border-green-500/20 bg-green-500/10' : 'text-red-400 border-red-500/20 bg-red-500/10'}`}>
                                {traditional_macro?.spy?.status.replace(/_/g, ' ')}
                            </span>
                        </div>
                    </motion.div>
                </div>

                {/* Center Massive Panel: BTC ETF Flows */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.3 }}
                    className="bg-gradient-to-br from-[#131b2f] to-[#0a0d16] border border-white/10 rounded-3xl p-8 relative overflow-hidden"
                >
                    {/* Background glow */}
                    <div className={`absolute -right-20 -top-20 w-80 h-80 rounded-full blur-[100px] opacity-20 pointer-events-none ${etf_flows?.trend === 'INFLOW' ? 'bg-green-500' : 'bg-red-500'}`}></div>

                    <div className="flex flex-col md:flex-row items-center justify-between z-10 relative">
                        <div className="mb-6 md:mb-0">
                            <div className="flex items-center gap-3 mb-2">
                                <div className={`w-3 h-3 rounded-full animate-pulse ${etf_flows?.trend === 'INFLOW' ? 'bg-green-500' : 'bg-red-500'}`}></div>
                                <h2 className="text-xl text-gray-300 font-bold tracking-widest uppercase">Global BTC ETF Net Flows</h2>
                            </div>
                            <div className="flex items-baseline gap-4 mt-4">
                                <span className={`text-6xl md:text-8xl font-black tracking-tighter ${etf_flows?.trend === 'INFLOW' ? 'text-green-400' : 'text-red-500'}`}>
                                    {etf_flows?.net_flow_usd}
                                </span>
                                <span className="text-2xl font-bold text-gray-500 uppercase">{etf_flows?.trend}</span>
                            </div>
                        </div>

                        <div className="flex flex-col gap-4 min-w-[300px]">
                            <div className="bg-black/30 border border-white/5 rounded-xl p-4 backdrop-blur-sm">
                                <span className="text-xs text-gray-500 font-bold uppercase mb-1 block">Top Buyer</span>
                                <span className="text-lg text-white font-medium">{etf_flows?.top_buyer}</span>
                            </div>
                            <div className="bg-black/30 border border-white/5 rounded-xl p-4 backdrop-blur-sm">
                                <span className="text-xs text-gray-500 font-bold uppercase mb-1 block">Top Seller</span>
                                <span className="text-lg text-white font-medium">{etf_flows?.top_seller}</span>
                            </div>
                        </div>
                    </div>
                </motion.div>

            </div>
        </div>
    );
};

export default MacroDashboard;
