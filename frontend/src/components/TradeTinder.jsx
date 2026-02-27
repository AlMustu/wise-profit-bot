import React, { useState, useEffect } from 'react';

/**
 * Phase 10.4: "Tinder for Trades"
 * A sleek, swipeable UI for users to approve/reject the Swarm's daily trade proposals,
 * training the backend RLHF engine to mirror their specific risk profile.
 */
function TradeTinder() {
    const [proposals, setProposals] = useState([]);
    const [currentIndex, setCurrentIndex] = useState(0);
    const [animating, setAnimating] = useState(false);
    const [direction, setDirection] = useState(null); // 'left' or 'right'

    const [loading, setLoading] = useState(true);

    // Fetch from backend RLHF Engine API
    useEffect(() => {
        const fetchProposals = async () => {
            try {
                const token = localStorage.getItem('token');
                const response = await fetch('http://localhost:5000/api/rlhf/proposals', {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                if (response.ok) {
                    const data = await response.json();
                    const formatted = data.map(p => ({
                        id: p.id,
                        symbol: p.symbol,
                        direction: p.direction,
                        conf: p.confidence,
                        reason: p.reasoning,
                        lev: p.leverage,
                        traits: p.traits
                    }));
                    setProposals(formatted);
                }
            } catch (error) {
                console.error("Failed to fetch RLHF proposals:", error);
            } finally {
                setLoading(false);
            }
        };
        fetchProposals();
    }, []);

    const handleSwipe = (isApproved) => {
        if (animating || currentIndex >= proposals.length) return;

        setDirection(isApproved ? 'right' : 'left');
        setAnimating(true);

        const currentCard = proposals[currentIndex];
        console.log(`[RLHF] Swipe ${isApproved ? 'Right (Approve)' : 'Left (Reject)'} for ${currentCard.symbol}`);

        try {
            const token = localStorage.getItem('token');
            // Send swipe API asynchronously so UI doesn't block
            fetch('http://localhost:5000/api/rlhf/swipe', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    id: currentCard.id,
                    approved: isApproved,
                    traits: currentCard.traits
                })
            });
        } catch (error) {
            console.error("Failed to send swipe:", error);
        }

        setTimeout(() => {
            setCurrentIndex(prev => prev + 1);
            setAnimating(false);
            setDirection(null);
        }, 300); // match css transition
    };

    if (currentIndex >= proposals.length && proposals.length > 0) {
        return (
            <div className="glass-card" style={{ padding: '40px', textAlign: 'center' }}>
                <h3 style={{ color: '#00ff88', marginBottom: '10px' }}>✅ Daily Swipes Complete</h3>
                <p style={{ color: '#888' }}>The Neural Swarm has updated its weights based on your psychological profile.</p>
            </div>
        );
    }

    if (loading) return <div style={{ textAlign: 'center', padding: '40px', color: '#888' }}>Loading Swarm Proposals...</div>;
    if (proposals.length === 0) return <div style={{ textAlign: 'center', padding: '40px', color: '#888' }}>No new trade proposals today.</div>;

    const currentCard = proposals[currentIndex];

    return (
        <div style={{ position: 'relative', width: '100%', maxWidth: '350px', margin: '0 auto', height: '400px' }}>
            <div
                style={{
                    position: 'absolute',
                    width: '100%',
                    height: '100%',
                    background: '#0a0a0f',
                    border: '1px solid #333',
                    borderRadius: '20px',
                    padding: '20px',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    boxShadow: '0 10px 30px rgba(0,0,0,0.5)',
                    transition: 'transform 0.3s ease, opacity 0.3s ease',
                    transform: animating
                        ? (direction === 'right' ? 'translateX(100px) rotate(15deg)' : 'translateX(-100px) rotate(-15deg)')
                        : 'translateX(0) rotate(0)',
                    opacity: animating ? 0 : 1,
                    zIndex: 10
                }}
            >
                <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                        <h2 style={{ margin: 0, fontSize: '1.5rem', color: '#fff' }}>{currentCard.symbol}</h2>
                        <span style={{
                            padding: '5px 10px',
                            borderRadius: '20px',
                            background: currentCard.direction === 'LONG' ? 'rgba(0,255,136,0.1)' : 'rgba(255,71,87,0.1)',
                            color: currentCard.direction === 'LONG' ? '#00ff88' : '#ff4757',
                            fontWeight: 'bold',
                            fontSize: '0.9rem'
                        }}>
                            {currentCard.direction} {currentCard.lev}x
                        </span>
                    </div>

                    <div style={{ padding: '15px', background: 'rgba(255,255,255,0.02)', borderRadius: '12px', marginBottom: '20px' }}>
                        <div style={{ color: '#888', fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '5px' }}>AI Conviction</div>
                        <div style={{ fontSize: '2rem', fontWeight: 'bold', color: '#00d4ff', fontFamily: 'JetBrains Mono' }}>{currentCard.conf}%</div>
                    </div>

                    <div style={{ color: '#aaa', fontSize: '0.95rem', lineHeight: '1.5' }}>
                        "{currentCard.reason}"
                    </div>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '20px' }}>
                    <button
                        onClick={() => handleSwipe(false)}
                        style={{
                            width: '60px', height: '60px', borderRadius: '50%',
                            background: 'transparent',
                            border: '2px solid #ff4757',
                            color: '#ff4757',
                            fontSize: '1.5rem',
                            cursor: 'pointer',
                            display: 'flex', alignItems: 'center', justifyContent: 'center'
                        }}
                    >
                        ❌
                    </button>
                    <button
                        onClick={() => handleSwipe(true)}
                        style={{
                            width: '60px', height: '60px', borderRadius: '50%',
                            background: 'transparent',
                            border: '2px solid #00ff88',
                            color: '#00ff88',
                            fontSize: '1.5rem',
                            cursor: 'pointer',
                            display: 'flex', alignItems: 'center', justifyContent: 'center'
                        }}
                    >
                        🔥
                    </button>
                </div>
            </div>

            {/* Background Card purely for visual stacking effect */}
            {currentIndex + 1 < proposals.length && (
                <div style={{
                    position: 'absolute', width: '100%', height: '100%',
                    background: '#0a0a0f', border: '1px solid #222', borderRadius: '20px',
                    transform: 'scale(0.95) translateY(20px)', opacity: 0.5, zIndex: 5
                }}></div>
            )}
        </div>
    );
}

export default TradeTinder;
