import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Check, X, CreditCard, Bitcoin, ArrowRight } from 'lucide-react';

function PricingPage() {
    const { user, getToken, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const [billingCycle, setBillingCycle] = useState('monthly');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleSubscribe = async (method) => {
        if (!isAuthenticated) {
            navigate('/login');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const token = await getToken();
            const endpoint = method === 'card'
                ? '/api/payments/checkout/lemonsqueezy'
                : '/api/payments/checkout/nowpayments';

            const res = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                // Pass cycle if your backend supports different variants based on cycle
                body: JSON.stringify({ cycle: billingCycle })
            });

            const data = await res.json();

            if (res.ok) {
                // Redirect to the checkout URL provided by the payment handler
                if (data.checkout_url) window.location.href = data.checkout_url;
                else if (data.invoice_url) window.location.href = data.invoice_url;
                else throw new Error("No checkout URL returned");
            } else {
                throw new Error(data.error || 'Failed to create checkout session');
            }
        } catch (err) {
            console.error(err);
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const premiumPrice = billingCycle === 'monthly' ? 49 : 529;
    const premiumDiscount = billingCycle === 'yearly' ? 'Save 10%' : null;

    return (
        <div className="command-center" style={{ minHeight: '100vh', padding: '40px 20px', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <div style={{ textAlign: 'center', marginBottom: '40px', maxWidth: '600px' }}>
                <h1 style={{ fontSize: '2.5rem', marginBottom: '15px' }}>
                    <span style={{ color: '#00d4ff' }}>Unleash</span> Your Trading
                </h1>
                <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem' }}>
                    Choose the plan that fits your trading style. Upgrade to Premium for full autonomous access.
                </p>

                {/* Billing Toggle */}
                <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '15px',
                    marginTop: '30px'
                }}>
                    <span style={{ color: billingCycle === 'monthly' ? '#fff' : '#888' }}>Monthly</span>
                    <button
                        onClick={() => setBillingCycle(prev => prev === 'monthly' ? 'yearly' : 'monthly')}
                        style={{
                            width: '60px',
                            height: '32px',
                            background: 'var(--surface)',
                            border: '1px solid var(--border)',
                            borderRadius: '30px',
                            position: 'relative',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            padding: '4px'
                        }}
                    >
                        <div style={{
                            width: '24px',
                            height: '24px',
                            background: 'var(--gradient-primary)',
                            borderRadius: '50%',
                            position: 'absolute',
                            left: billingCycle === 'monthly' ? '4px' : '30px',
                            transition: 'left 0.3s ease'
                        }} />
                    </button>
                    <span style={{ color: billingCycle === 'yearly' ? '#fff' : '#888', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        Yearly
                        <span style={{
                            background: 'rgba(0, 255, 136, 0.15)',
                            color: '#00ff88',
                            padding: '2px 8px',
                            borderRadius: '10px',
                            fontSize: '0.75rem',
                            fontWeight: 'bold'
                        }}>Save 10%</span>
                    </span>
                </div>
            </div>

            {error && (
                <div style={{ background: 'rgba(255, 59, 48, 0.1)', color: '#ff3b30', padding: '15px', borderRadius: '10px', marginBottom: '20px', width: '100%', maxWidth: '800px', textAlign: 'center' }}>
                    {error}
                </div>
            )}

            <div style={{ display: 'flex', gap: '30px', flexWrap: 'wrap', justifyContent: 'center', width: '100%', maxWidth: '1000px' }}>

                {/* ─── FREE TIER ─── */}
                <div className="stat-card" style={{ flex: '1', minWidth: '300px', padding: '40px 30px', display: 'flex', flexDirection: 'column' }}>
                    <h2 style={{ fontSize: '1.5rem', marginBottom: '10px' }}>Basic</h2>
                    <div style={{ fontSize: '3rem', fontWeight: '800', marginBottom: '5px' }}>$0<span style={{ fontSize: '1rem', color: '#888' }}>/mo</span></div>
                    <p style={{ color: 'var(--text-muted)', marginBottom: '30px' }}>Perfect for tracking macros and testing the waters.</p>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '15px', marginBottom: '40px', flex: 1 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00ff88" /> <span>1 Active Bot</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00ff88" /> <span>BTC & ETH Only</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00ff88" /> <span>Macro Monitor Access</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00ff88" /> <span>Module Health Dashboard</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#666' }}>
                            <X size={18} /> <span>100+ Advanced AI Modules</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#666' }}>
                            <X size={18} /> <span>Backtest Engine</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#666' }}>
                            <X size={18} /> <span>Live Auto-Trading</span>
                        </div>
                    </div>

                    <button
                        className="btn btn-secondary"
                        style={{ width: '100%', padding: '15px' }}
                        onClick={() => navigate('/dashboard')}
                    >
                        Current Plan
                    </button>
                </div>

                {/* ─── PREMIUM TIER ─── */}
                <div className="stat-card" style={{ flex: '1', minWidth: '300px', padding: '40px 30px', position: 'relative', border: '1px solid #00d4ff', display: 'flex', flexDirection: 'column' }}>
                    <div style={{
                        position: 'absolute',
                        top: '-15px',
                        left: '50%',
                        transform: 'translateX(-50%)',
                        background: 'var(--gradient-primary)',
                        padding: '4px 20px',
                        borderRadius: '20px',
                        fontSize: '0.8rem',
                        fontWeight: 'bold',
                        color: 'white'
                    }}>MOST POPULAR</div>

                    <h2 style={{ fontSize: '1.5rem', marginBottom: '10px', color: '#00d4ff' }}>Premium</h2>
                    <div style={{ display: 'flex', alignItems: 'flex-end', gap: '10px', marginBottom: '5px' }}>
                        <div style={{ fontSize: '3rem', fontWeight: '800' }}>${premiumPrice}</div>
                        <div style={{ fontSize: '1rem', color: '#888', marginBottom: '10px' }}>/{billingCycle === 'monthly' ? 'mo' : 'yr'}</div>
                    </div>
                    <p style={{ color: 'var(--text-muted)', marginBottom: '30px' }}>Full autonomous quantitative trading stack.</p>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '15px', marginBottom: '40px', flex: 1 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00d4ff" /> <span>Unlimited Bots</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00d4ff" /> <span>All 200+ Trading Pairs</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00d4ff" /> <span>100+ Advanced AI Modules</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00d4ff" /> <span>Quant Models & AI Brain</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00d4ff" /> <span>Backtest VIP Engine</span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Check size={18} color="#00d4ff" /> <span>Live Auto & Manual Trading</span>
                        </div>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                        <button
                            className="btn btn-primary"
                            style={{ width: '100%', padding: '15px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '10px' }}
                            onClick={() => handleSubscribe('card')}
                            disabled={loading}
                        >
                            {loading ? <div className="loading-spinner" style={{ width: '20px', height: '20px' }}></div> : (
                                <>
                                    <CreditCard size={18} /> Pay with Card (7-Day Trial) <ArrowRight size={18} />
                                </>
                            )}
                        </button>

                        <button
                            className="btn"
                            style={{ width: '100%', padding: '15px', backgroundColor: '#F7931A', color: 'white', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '10px', border: 'none', borderRadius: '10px', fontWeight: 'bold', cursor: 'pointer' }}
                            onClick={() => handleSubscribe('crypto')}
                            disabled={loading}
                        >
                            <Bitcoin size={18} /> Pay with Crypto (No Trial)
                        </button>

                        <div className="pricing-trial-note">
                            Card required for 7-day trial. Auto-renews at ${premiumPrice}/{billingCycle === 'monthly' ? 'mo' : 'yr'}.
                        </div>
                    </div>
                </div>

            </div>
        </div>
    );
}

export default PricingPage;
