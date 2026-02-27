import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Newspaper, ExternalLink, Activity, ArrowRight, TrendingUp, TrendingDown, Minus } from 'lucide-react';
import axios from 'axios';

const NewsTerminal = () => {
    const [news, setNews] = useState([]);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        fetchNews();
        const interval = setInterval(fetchNews, 60000); // refresh every minute
        return () => clearInterval(interval);
    }, []);

    const fetchNews = async () => {
        try {
            // In production, use your actual API endpoints
            const res = await axios.get('/api/news');
            if (res.data) {
                setNews(res.data);
            }
        } catch (err) {
            console.error("Failed to fetch news:", err);
        } finally {
            setIsLoading(false);
        }
    };

    const getSentimentIcon = (sentiment) => {
        switch (sentiment) {
            case 'BULLISH':
                return <TrendingUp className="text-green-400 w-5 h-5 flex-shrink-0" />;
            case 'BEARISH':
                return <TrendingDown className="text-red-400 w-5 h-5 flex-shrink-0" />;
            default:
                return <Minus className="text-gray-400 w-5 h-5 flex-shrink-0" />;
        }
    };

    const SentimentBadge = ({ sentiment, score }) => {
        switch (sentiment) {
            case 'BULLISH':
                return (
                    <span className="px-2 py-1 bg-green-500/10 text-green-400 rounded text-xs font-bold border border-green-500/20 flex items-center gap-1">
                        <TrendingUp className="w-3 h-3" /> BULLISH ({(score * 100).toFixed(0)}%)
                    </span>
                );
            case 'BEARISH':
                return (
                    <span className="px-2 py-1 bg-red-500/10 text-red-400 rounded text-xs font-bold border border-red-500/20 flex items-center gap-1">
                        <TrendingDown className="w-3 h-3" /> BEARISH ({Math.abs(score * 100).toFixed(0)}%)
                    </span>
                );
            default:
                return (
                    <span className="px-2 py-1 bg-gray-500/10 text-gray-400 rounded text-xs font-bold border border-gray-500/20">
                        NEUTRAL
                    </span>
                );
        }
    };

    if (isLoading) {
        return (
            <div className="flex-1 flex justify-center items-center backdrop-blur-md bg-black/40">
                <Activity className="w-12 h-12 text-blue-500 animate-spin" />
            </div>
        );
    }

    return (
        <div className="flex-1 overflow-y-auto w-full">
            <div className="p-8 max-w-7xl mx-auto space-y-8">

                {/* Header Section */}
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-4xl font-black text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-indigo-600 mb-2">
                            Crypto Intelligence Hub
                        </h1>
                        <p className="text-blue-300/60 font-medium">Aggregated real-time RSS feeds & AI sentiment.</p>
                    </div>
                    <div className="flex items-center gap-3 bg-white/5 border border-white/10 px-4 py-2 rounded-xl backdrop-blur-sm shadow-xl">
                        <div className="w-3 h-3 rounded-full bg-green-500 animate-pulse"></div>
                        <span className="text-sm font-mono text-green-400">LIVE FEED</span>
                    </div>
                </div>

                {/* Ticker Tape */}
                <div className="w-full overflow-hidden bg-black/50 border-y border-white/10 py-3 relative flex shadow-2xl">
                    <div className="absolute left-0 top-0 bottom-0 w-20 bg-gradient-to-r from-[#0b0f19] to-transparent z-10 pointers-none"></div>
                    <div className="absolute right-0 top-0 bottom-0 w-20 bg-gradient-to-l from-[#0b0f19] to-transparent z-10 pointers-none"></div>

                    <motion.div
                        className="flex whitespace-nowrap"
                        animate={{ x: ["0%", "-50%"] }}
                        transition={{ ease: "linear", duration: 40, repeat: Infinity }}
                    >
                        {[...news, ...news].map((item, idx) => (
                            <div key={`ticker-${idx}`} className="flex items-center gap-3 mx-6">
                                {getSentimentIcon(item.sentiment)}
                                <span className="text-gray-300 font-medium uppercase tracking-wider text-sm">
                                    {item.title}
                                </span>
                                <span className="text-white/20 mx-2">•</span>
                            </div>
                        ))}
                    </motion.div>
                </div>

                {/* News Grid */}
                <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
                    {news.map((item, index) => (
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: index * 0.05 }}
                            key={item.id}
                            className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:bg-white/10 transition-all duration-300 flex flex-col justify-between group shadow-lg backdrop-blur-md relative overflow-hidden"
                        >
                            {/* Top Accent based on Sentiment */}
                            <div className={`absolute top-0 left-0 right-0 h-1 
                ${item.sentiment === 'BULLISH' ? 'bg-gradient-to-r from-green-500 to-emerald-400' :
                                    item.sentiment === 'BEARISH' ? 'bg-gradient-to-r from-red-500 to-rose-400' :
                                        'bg-white/20'}`}
                            />

                            <div className="space-y-4 relative z-10">
                                <div className="flex justify-between items-start gap-4">
                                    <div className="flex items-center gap-2">
                                        <Newspaper className="w-4 h-4 text-blue-400" />
                                        <span className="text-xs font-bold text-blue-400 uppercase tracking-wider">{item.source}</span>
                                    </div>
                                    <SentimentBadge sentiment={item.sentiment} score={item.sentiment_score} />
                                </div>

                                <h3 className="text-lg font-bold text-white leading-snug group-hover:text-blue-400 transition-colors">
                                    {item.title}
                                </h3>

                                <p className="text-sm text-gray-400 line-clamp-3 leading-relaxed">
                                    {item.summary || "Click to read full story on the original source."}
                                </p>
                            </div>

                            <div className="pt-6 mt-6 border-t border-white/5 flex items-center justify-between relative z-10">
                                <span className="text-xs text-gray-500 font-medium">
                                    {new Date(item.published_at || Date.now()).toLocaleDateString(undefined, {
                                        month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
                                    })}
                                </span>
                                <a
                                    href={item.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="px-4 py-2 bg-blue-500/10 text-blue-400 hover:bg-blue-500 hover:text-white rounded-lg text-sm font-bold flex items-center gap-2 transition-all"
                                >
                                    Read Story <ExternalLink className="w-4 h-4" />
                                </a>
                            </div>
                        </motion.div>
                    ))}
                </div>

                {news.length === 0 && (
                    <div className="text-center py-24 text-gray-500 border border-dashed border-white/10 rounded-2xl">
                        <Newspaper className="w-12 h-12 mx-auto mb-4 opacity-50" />
                        <p>No recent news found. Polling RSS feeds...</p>
                    </div>
                )}

            </div>
        </div>
    );
};

export default NewsTerminal;
