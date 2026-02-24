import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
    TrendingUp, Shield, Brain, Zap, BarChart3, Globe,
    ChevronRight, Star, Lock, Cpu, Wallet, ArrowRight
} from 'lucide-react';

function LandingPage() {
    const navigate = useNavigate();

    const features = [
        {
            icon: <Brain size={28} />,
            title: 'AI-Powered Analysis',
            desc: 'Advanced machine learning models analyze market patterns, whale movements, and on-chain data in real-time.'
        },
        {
            icon: <Shield size={28} />,
            title: 'Smart Risk Management',
            desc: 'Dynamic trailing stops, portfolio exposure limits, flash crash protection, and daily loss circuit breakers.'
        },
        {
            icon: <TrendingUp size={28} />,
            title: 'Multi-Strategy Engine',
            desc: 'Smart Money Concepts, harmonic patterns, order flow analysis, and multi-timeframe trend confirmation.'
        },
        {
            icon: <Zap size={28} />,
            title: 'Lightning Execution',
            desc: 'Sub-second order placement with smart DCA entries, conviction-based position sizing, and OCO orders.'
        },
        {
            icon: <BarChart3 size={28} />,
            title: 'Real-Time Dashboard',
            desc: 'Professional-grade command center with live P&L tracking, module health, and macro monitoring.'
        },
        {
            icon: <Globe size={28} />,
            title: 'Whale Tracking',
            desc: 'Monitor large wallet movements and order book whale walls across BTC, ETH, and 100+ altcoins.'
        }
    ];

    const stats = [
        { value: '24/7', label: 'Automated Trading' },
        { value: '200+', label: 'Trading Pairs' },
        { value: '<1s', label: 'Execution Speed' },
        { value: '100+', label: 'AI Modules' }
    ];

    const steps = [
        { num: '01', title: 'Create Account', desc: 'Sign up with Google, Facebook, or email in seconds.' },
        { num: '02', title: 'Connect Exchange', desc: 'Link your Binance or KuCoin API keys securely.' },
        { num: '03', title: 'Start Trading', desc: 'The AI bot starts scanning and executing trades for you.' }
    ];

    return (
        <div className="landing">
            {/* NAV */}
            <nav className="landing-nav">
                <div className="landing-nav-inner">
                    <div className="landing-logo">
                        <img src="/wise-profit-logo.jpg" alt="Wise Profit" className="landing-logo-img" />
                        <span>WISE PROFIT</span>
                    </div>
                    <div className="landing-nav-links">
                        <a href="#features">Features</a>
                        <a href="#how-it-works">How It Works</a>
                        <a href="#pricing">Pricing</a>
                    </div>
                    <div className="landing-nav-actions">
                        <button className="btn-ghost" onClick={() => navigate('/login')}>
                            Sign In
                        </button>
                        <button className="btn-primary" onClick={() => navigate('/login?mode=register')}>
                            Get Started <ChevronRight size={16} />
                        </button>
                    </div>
                </div>
            </nav>

            {/* HERO */}
            <section className="hero">
                <div className="hero-bg-effects">
                    <div className="hero-orb hero-orb-1" />
                    <div className="hero-orb hero-orb-2" />
                    <div className="hero-orb hero-orb-3" />
                    <div className="hero-grid-overlay" />
                </div>
                <div className="hero-content">
                    <div className="hero-badge">
                        <Cpu size={14} />
                        <span>AI-Powered Crypto Trading</span>
                    </div>
                    <h1>
                        Trade Smarter with
                        <span className="gradient-text"> Artificial Intelligence</span>
                    </h1>
                    <p className="hero-subtitle">
                        Wise Profit uses 100+ AI modules to analyze markets, track whale movements,
                        and execute trades 24/7 — so you don't have to.
                    </p>
                    <div className="hero-cta">
                        <button className="btn-primary btn-lg" onClick={() => navigate('/login?mode=register')}>
                            Start 7-Day Free Trial <ArrowRight size={18} />
                        </button>
                        <button className="btn-outline btn-lg" onClick={() => navigate('/demo')}>
                            View Live Demo
                        </button>
                    </div>
                    <div className="hero-stats">
                        {stats.map((s, i) => (
                            <div key={i} className="hero-stat">
                                <div className="hero-stat-value">{s.value}</div>
                                <div className="hero-stat-label">{s.label}</div>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* FEATURES */}
            <section className="features-section" id="features">
                <div className="section-inner">
                    <div className="section-header">
                        <span className="section-tag">Features</span>
                        <h2>Everything You Need to <span className="gradient-text">Win</span></h2>
                        <p>Professional-grade tools that institutional traders use, now accessible to everyone.</p>
                    </div>
                    <div className="features-grid">
                        {features.map((f, i) => (
                            <div key={i} className="feature-card">
                                <div className="feature-icon">{f.icon}</div>
                                <h3>{f.title}</h3>
                                <p>{f.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* HOW IT WORKS */}
            <section className="steps-section" id="how-it-works">
                <div className="section-inner">
                    <div className="section-header">
                        <span className="section-tag">How It Works</span>
                        <h2>Start in <span className="gradient-text">3 Simple Steps</span></h2>
                    </div>
                    <div className="steps-grid">
                        {steps.map((s, i) => (
                            <div key={i} className="step-card">
                                <div className="step-num">{s.num}</div>
                                <h3>{s.title}</h3>
                                <p>{s.desc}</p>
                                {i < steps.length - 1 && (
                                    <div className="step-connector">
                                        <ChevronRight size={20} />
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* PRICING */}
            <section className="pricing-section" id="pricing">
                <div className="section-inner">
                    <div className="section-header">
                        <span className="section-tag">Pricing</span>
                        <h2>Choose Your <span className="gradient-text">Plan</span></h2>
                        <p>Start free and upgrade when you're ready for more power.</p>
                    </div>
                    <div className="pricing-grid">
                        <div className="pricing-card">
                            <div className="pricing-tier">Free</div>
                            <div className="pricing-price">
                                <span className="price-amount">$0</span>
                                <span className="price-period">/month</span>
                            </div>
                            <ul className="pricing-features">
                                <li><Wallet size={16} /> BTC & ETH live trading</li>
                                <li><BarChart3 size={16} /> Full dashboard (demo mode)</li>
                                <li><Shield size={16} /> Basic risk management</li>
                                <li><Brain size={16} /> Technical analysis engine</li>
                                <li><Globe size={16} /> BTC & ETH whale tracking</li>
                            </ul>
                            <button className="btn-outline btn-block" onClick={() => navigate('/login?mode=register')}>
                                Get Started
                            </button>
                        </div>

                        <div className="pricing-card pricing-card-featured">
                            <div className="pricing-badge">Most Popular</div>
                            <div className="pricing-tier">Premium</div>
                            <div className="pricing-price">
                                <span className="price-amount">$49</span>
                                <span className="price-period">/month</span>
                            </div>
                            <ul className="pricing-features">
                                <li><Star size={16} /> All 200+ trading pairs</li>
                                <li><BarChart3 size={16} /> Full live dashboard</li>
                                <li><Shield size={16} /> Advanced risk management</li>
                                <li><Brain size={16} /> All 100+ AI modules</li>
                                <li><Globe size={16} /> Full whale tracking</li>
                                <li><Zap size={16} /> Telegram alerts</li>
                                <li><Lock size={16} /> Priority support</li>
                            </ul>
                            <button className="btn-primary btn-block" onClick={() => navigate('/login?mode=register')}>
                                Start 7-Day Trial
                            </button>
                            <p className="pricing-trial-note">Card required. Auto-renews at $49/mo after trial.</p>
                        </div>
                    </div>
                </div>
            </section>

            {/* CTA */}
            <section className="cta-section">
                <div className="section-inner">
                    <div className="cta-card">
                        <h2>Ready to Trade with AI?</h2>
                        <p>Join thousands of traders using Wise Profit to automate their crypto profits.</p>
                        <button className="btn-primary btn-lg" onClick={() => navigate('/login?mode=register')}>
                            Create Free Account <ArrowRight size={18} />
                        </button>
                    </div>
                </div>
            </section>

            {/* FOOTER */}
            <footer className="landing-footer">
                <div className="landing-footer-inner">
                    <div className="footer-brand">
                        <div className="landing-logo">
                            <img src="/wise-profit-logo.jpg" alt="Wise Profit" className="landing-logo-img" />
                            <span>WISE PROFIT</span>
                        </div>
                        <p>AI-powered crypto trading bot.</p>
                    </div>
                    <div className="footer-links">
                        <div className="footer-col">
                            <h4>Product</h4>
                            <a href="#features">Features</a>
                            <a href="#pricing">Pricing</a>
                            <a href="#how-it-works">How It Works</a>
                        </div>
                        <div className="footer-col">
                            <h4>Legal</h4>
                            <a href="#">Terms of Service</a>
                            <a href="#">Privacy Policy</a>
                            <a href="#">Risk Disclaimer</a>
                        </div>
                    </div>
                </div>
                <div className="footer-bottom">
                    <p>© 2026 Wise Profit. Trading cryptocurrencies involves risk. Past performance is not indicative of future results.</p>
                </div>
            </footer>
        </div>
    );
}

export default LandingPage;
