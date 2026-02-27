import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';
import { Wallet, PieChart as PieIcon, Download, TrendingUp, TrendingDown, DollarSign } from 'lucide-react';
import axios from 'axios';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#64748b'];

const PortfolioTracker = () => {
    const [portfolio, setPortfolio] = useState(null);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        fetchPortfolio();
    }, []);

    const fetchPortfolio = async () => {
        try {
            const res = await axios.get('/api/portfolio', {
                headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
            });
            if (res.data && !res.data.error) {
                setPortfolio(res.data);
            }
        } catch (err) {
            console.error("Failed to fetch portfolio:", err);
        } finally {
            setIsLoading(false);
        }
    };

    const handleDownloadTaxReport = async () => {
        try {
            const response = await axios.get('/api/portfolio/tax-report', {
                responseType: 'blob',
                headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
            });

            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', 'crypto_tax_report.csv');
            document.body.appendChild(link);
            link.click();
            link.remove();
        } catch (err) {
            console.error("Failed to download tax report:", err);
            alert("Error generating tax report.");
        }
    };

    if (isLoading) {
        return (
            <div className="flex-1 flex justify-center items-center backdrop-blur-md bg-black/40">
                <div className="w-12 h-12 rounded-full border-4 border-blue-500 border-t-transparent animate-spin"></div>
            </div>
        );
    }

    if (!portfolio) {
        return <div className="text-white text-center mt-20">Failed to load portfolio.</div>;
    }

    const chartData = Object.entries(portfolio.assets).map(([symbol, data]) => ({
        name: symbol,
        value: data.value_usd,
        allocation: data.allocation_pct
    })).sort((a, b) => b.value - a.value);

    return (
        <div className="flex-1 overflow-y-auto w-full">
            <div className="p-8 max-w-7xl mx-auto space-y-8">

                {/* Header Section */}
                <div className="flex flex-col md:flex-row items-start md:items-center justify-between mb-8">
                    <div>
                        <h1 className="text-4xl font-black text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-indigo-600 mb-2">
                            Universal Portfolio
                        </h1>
                        <p className="text-blue-300/60 font-medium">Aggregated CEX, DEX, and Bot Equity</p>
                    </div>
                    <button
                        onClick={handleDownloadTaxReport}
                        className="mt-4 md:mt-0 flex items-center gap-2 bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-400 hover:to-purple-500 px-6 py-3 rounded-xl font-bold text-white shadow-lg transition-all"
                    >
                        <Download className="w-5 h-5" />
                        Export Tax Report (CSV)
                    </button>
                </div>

                {/* Top KPI Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <motion.div
                        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 shadow-xl relative overflow-hidden"
                    >
                        <div className="absolute -right-4 -top-4 w-24 h-24 bg-blue-500/10 rounded-full blur-2xl"></div>
                        <div className="flex items-center gap-3 mb-4">
                            <Wallet className="w-6 h-6 text-blue-400" />
                            <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">Total Equity</h3>
                        </div>
                        <div className="text-4xl font-black text-white">${portfolio.total_equity_usd.toLocaleString()}</div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 shadow-xl relative overflow-hidden"
                    >
                        <div className="absolute -right-4 -top-4 w-24 h-24 bg-green-500/10 rounded-full blur-2xl"></div>
                        <div className="flex items-center gap-3 mb-4">
                            <TrendingUp className="w-6 h-6 text-green-400" />
                            <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">Realized PnL</h3>
                        </div>
                        <div className={`text-4xl font-black ${portfolio.realized_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                            {portfolio.realized_pnl >= 0 ? '+' : ''}${portfolio.realized_pnl.toLocaleString()}
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 shadow-xl relative overflow-hidden"
                    >
                        <div className="absolute -right-4 -top-4 w-24 h-24 bg-orange-500/10 rounded-full blur-2xl"></div>
                        <div className="flex items-center gap-3 mb-4">
                            <TrendingDown className="w-6 h-6 text-orange-400" />
                            <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">Open PnL (Floating)</h3>
                        </div>
                        <div className={`text-4xl font-black ${portfolio.open_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                            {portfolio.open_pnl >= 0 ? '+' : ''}${portfolio.open_pnl.toLocaleString()}
                        </div>
                    </motion.div>
                </div>

                {/* Chart and Asset Table */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                    {/* Allocation Pie Chart */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.3 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 shadow-xl lg:col-span-1"
                    >
                        <div className="flex items-center gap-3 mb-6">
                            <PieIcon className="w-5 h-5 text-indigo-400" />
                            <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">Asset Allocation</h3>
                        </div>
                        <div className="h-64 w-full">
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Pie
                                        data={chartData}
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={60}
                                        outerRadius={80}
                                        paddingAngle={5}
                                        dataKey="value"
                                        stroke="none"
                                    >
                                        {chartData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip
                                        formatter={(value) => `$${value.toLocaleString()}`}
                                        contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', borderRadius: '8px', color: '#fff' }}
                                        itemStyle={{ color: '#fff' }}
                                    />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>

                        {/* Legend */}
                        <div className="mt-4 grid grid-cols-2 gap-2">
                            {chartData.slice(0, 6).map((item, idx) => (
                                <div key={item.name} className="flex items-center gap-2">
                                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: COLORS[idx % COLORS.length] }}></div>
                                    <span className="text-xs text-gray-300 font-medium">{item.name} ({item.allocation}%)</span>
                                </div>
                            ))}
                        </div>
                    </motion.div>

                    {/* Holdings Table */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.4 }}
                        className="bg-[#0b0f19] border border-white/10 rounded-2xl p-6 shadow-xl lg:col-span-2 overflow-hidden flex flex-col"
                    >
                        <div className="flex items-center gap-3 mb-6">
                            <DollarSign className="w-5 h-5 text-emerald-400" />
                            <h3 className="text-gray-400 font-bold uppercase tracking-wider text-sm">Active Holdings</h3>
                        </div>

                        <div className="overflow-x-auto">
                            <table className="w-full text-left border-collapse">
                                <thead>
                                    <tr className="border-b border-white/10 text-xs text-gray-400 uppercase tracking-wider">
                                        <th className="pb-3 text-left font-bold">Asset</th>
                                        <th className="pb-3 text-right font-bold">Balance</th>
                                        <th className="pb-3 text-right font-bold">Value (USD)</th>
                                        <th className="pb-3 text-right font-bold">Allocation</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {chartData.map((item, idx) => (
                                        <tr key={item.name} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                                            <td className="py-4 font-bold text-white flex items-center gap-3">
                                                <div className="w-8 h-8 rounded-full flex items-center justify-center font-bold text-xs" style={{ backgroundColor: `${COLORS[idx % COLORS.length]}20`, color: COLORS[idx % COLORS.length] }}>
                                                    {item.name.substring(0, 2)}
                                                </div>
                                                {item.name}
                                            </td>
                                            <td className="py-4 text-right text-gray-300 font-mono">
                                                {portfolio.assets[item.name].amount.toLocaleString(undefined, { maximumFractionDigits: 4 })}
                                            </td>
                                            <td className="py-4 text-right text-white font-bold font-mono">
                                                ${portfolio.assets[item.name].value_usd.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                                            </td>
                                            <td className="py-4 text-right">
                                                <div className="flex items-center justify-end gap-2">
                                                    <span className="text-gray-400 text-sm">{item.allocation}%</span>
                                                    <div className="w-16 h-1.5 bg-gray-800 rounded-full overflow-hidden">
                                                        <div className="h-full rounded-full" style={{ width: `${item.allocation}%`, backgroundColor: COLORS[idx % COLORS.length] }}></div>
                                                    </div>
                                                </div>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>

                        {chartData.length === 0 && (
                            <div className="flex-1 flex items-center justify-center text-gray-500 py-12">
                                No active holdings found in connected exchanges.
                            </div>
                        )}
                    </motion.div>
                </div>

            </div>
        </div>
    );
};

export default PortfolioTracker;
