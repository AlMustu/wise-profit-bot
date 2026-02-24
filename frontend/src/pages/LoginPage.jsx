import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
    TrendingUp, Mail, Lock, User, Eye, EyeOff, ArrowLeft,
    CheckCircle, XCircle, Send, ShieldCheck, AlertCircle
} from 'lucide-react';

// Password validation rules
const PASSWORD_RULES = [
    { id: 'length', label: 'At least 8 characters', test: (p) => p.length >= 8 },
    { id: 'upper', label: 'One uppercase letter (A-Z)', test: (p) => /[A-Z]/.test(p) },
    { id: 'lower', label: 'One lowercase letter (a-z)', test: (p) => /[a-z]/.test(p) },
    { id: 'number', label: 'One number (0-9)', test: (p) => /\d/.test(p) },
    { id: 'special', label: 'One special character (!@#$...)', test: (p) => /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(p) },
];

function LoginPage() {
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();
    const {
        loginWithGoogle, loginWithFacebook, loginWithEmail,
        registerWithEmail, resendVerification, refreshUser,
        error, isAuthenticated, user
    } = useAuth();

    const [isRegister, setIsRegister] = useState(searchParams.get('mode') === 'register');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [name, setName] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);
    const [localError, setLocalError] = useState('');
    const [resendCooldown, setResendCooldown] = useState(0);
    const [passwordFocused, setPasswordFocused] = useState(false);

    // Redirect to dashboard only if fully authenticated (verified)
    useEffect(() => {
        if (isAuthenticated) navigate('/dashboard');
    }, [isAuthenticated, navigate]);

    // Resend cooldown timer
    useEffect(() => {
        if (resendCooldown > 0) {
            const timer = setTimeout(() => setResendCooldown(resendCooldown - 1), 1000);
            return () => clearTimeout(timer);
        }
    }, [resendCooldown]);

    // Password strength
    const passwordChecks = useMemo(() =>
        PASSWORD_RULES.map(r => ({ ...r, passed: r.test(password) })),
        [password]);

    const passedCount = passwordChecks.filter(c => c.passed).length;
    const allPassed = passedCount === PASSWORD_RULES.length;
    const strengthPct = (passedCount / PASSWORD_RULES.length) * 100;
    const strengthColor = strengthPct <= 20 ? '#ff4757' : strengthPct <= 40 ? '#ff6b6b' : strengthPct <= 60 ? '#ffa726' : strengthPct <= 80 ? '#66bb6a' : '#00ff88';
    const strengthLabel = strengthPct <= 20 ? 'Very Weak' : strengthPct <= 40 ? 'Weak' : strengthPct <= 60 ? 'Fair' : strengthPct <= 80 ? 'Good' : 'Strong';

    const handleEmailSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setLocalError('');

        if (isRegister && !allPassed) {
            setLocalError('Please meet all password requirements.');
            setLoading(false);
            return;
        }

        try {
            if (isRegister) {
                await registerWithEmail(email, password, name);
                // After registration, user.needsVerification = true
                // isAuthenticated stays false, so we stay on this page
                // AuthContext will set user with needsVerification: true
            } else {
                const result = await loginWithEmail(email, password);
                // If email not verified, we'll stay on this page (isAuthenticated stays false)
                // If verified, useEffect will redirect to dashboard
            }
        } catch (err) {
            setLocalError(formatError(err.code || err.message));
        }
        setLoading(false);
    };

    const handleResend = async () => {
        if (resendCooldown > 0) return;
        setLoading(true);
        setLocalError('');
        try {
            await resendVerification();
            setResendCooldown(60);
        } catch (err) {
            setLocalError('Failed to resend. Please wait and try again.');
        }
        setLoading(false);
    };

    const handleCheckVerified = async () => {
        setLoading(true);
        setLocalError('');
        const verified = await refreshUser();
        if (verified) {
            navigate('/dashboard');
        } else {
            setLocalError('Email not verified yet. Please check your inbox and click the verification link.');
        }
        setLoading(false);
    };

    const handleGoogle = async () => {
        setLoading(true);
        setLocalError('');
        try {
            await loginWithGoogle();
            navigate('/dashboard');
        } catch (err) {
            setLocalError(formatError(err.code || err.message));
        }
        setLoading(false);
    };

    const handleFacebook = async () => {
        setLoading(true);
        setLocalError('');
        try {
            await loginWithFacebook();
            navigate('/dashboard');
        } catch (err) {
            setLocalError(formatError(err.code || err.message));
        }
        setLoading(false);
    };

    const formatError = (code) => {
        const map = {
            'auth/email-already-in-use': 'This email is already registered. Try signing in instead.',
            'auth/invalid-email': 'Please enter a valid email address.',
            'auth/weak-password': 'Password is too weak. Follow the requirements below.',
            'auth/user-not-found': 'No account found with this email.',
            'auth/wrong-password': 'Incorrect password. Please try again.',
            'auth/popup-closed-by-user': 'Sign-in popup was closed. Please try again.',
            'auth/invalid-credential': 'Invalid email or password.',
            'auth/unauthorized-domain': 'This domain is not authorized for sign-in. Add your domain in Firebase Console → Authentication → Settings → Authorized domains.',
            'auth/too-many-requests': 'Too many attempts. Please wait a few minutes before trying again.',
            'auth/network-request-failed': 'Network error. Please check your internet connection.',
            'auth/account-exists-with-different-credential': 'An account already exists with this email using a different sign-in method.',
        };
        return map[code] || code || 'An error occurred. Please try again.';
    };

    const displayError = localError || error;

    // ─── EMAIL VERIFICATION SCREEN ───
    // Show when user exists but needs verification
    if (user && user.needsVerification) {
        return (
            <div className="login-page">
                <div className="login-bg-effects">
                    <div className="hero-orb hero-orb-1" />
                    <div className="hero-orb hero-orb-2" />
                </div>
                <div className="login-container">
                    <div className="login-card verify-card">
                        <div className="login-header">
                            <div className="verify-icon-wrapper">
                                <div className="verify-icon-ring" />
                                <div className="verify-icon">
                                    <Mail size={32} />
                                </div>
                            </div>
                            <h2>Verify Your Email</h2>
                            <p>We sent a verification link to</p>
                            <div className="verify-email-badge">
                                <Mail size={14} />
                                <span>{user.email}</span>
                            </div>
                        </div>

                        <div className="verify-steps">
                            <div className="verify-step">
                                <div className="verify-step-num">1</div>
                                <div className="verify-step-text">
                                    <strong>Check your inbox</strong>
                                    <span>Open your email app</span>
                                </div>
                            </div>
                            <div className="verify-step-divider" />
                            <div className="verify-step">
                                <div className="verify-step-num">2</div>
                                <div className="verify-step-text">
                                    <strong>Click the link</strong>
                                    <span>From noreply@wise-profit-crypto</span>
                                </div>
                            </div>
                            <div className="verify-step-divider" />
                            <div className="verify-step">
                                <div className="verify-step-num">3</div>
                                <div className="verify-step-text">
                                    <strong>Come back here</strong>
                                    <span>Click the button below</span>
                                </div>
                            </div>
                        </div>

                        {displayError && (
                            <div className="form-error">
                                <AlertCircle size={16} />
                                <span>{displayError}</span>
                            </div>
                        )}

                        <button
                            className="btn-primary btn-block btn-verify"
                            onClick={handleCheckVerified}
                            disabled={loading}
                        >
                            <ShieldCheck size={18} />
                            {loading ? 'Checking...' : "I've Verified My Email"}
                        </button>

                        <button
                            className="btn-outline btn-block"
                            onClick={handleResend}
                            disabled={loading || resendCooldown > 0}
                            style={{ marginTop: '12px' }}
                        >
                            <Send size={16} />
                            {resendCooldown > 0 ? `Resend in ${resendCooldown}s` : 'Resend Verification Email'}
                        </button>

                        <div className="verify-footer">
                            <p>Check your spam folder if you don't see the email.</p>
                            <button
                                className="btn-link"
                                onClick={() => {
                                    setLocalError('');
                                    // Sign out so they can try a different email
                                    import('../firebase').then(({ auth, signOut }) => signOut(auth));
                                }}
                            >
                                Use a different email
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    // ─── LOGIN / REGISTER SCREEN ───
    return (
        <div className="login-page">
            <div className="login-bg-effects">
                <div className="hero-orb hero-orb-1" />
                <div className="hero-orb hero-orb-2" />
            </div>

            <div className="login-container">
                <button className="btn-back" onClick={() => navigate('/')}>
                    <ArrowLeft size={18} /> Back
                </button>

                <div className="login-card">
                    <div className="login-header">
                        <div className="landing-logo">
                            <div className="landing-logo-icon">
                                <TrendingUp size={22} />
                            </div>
                            <span>WISE PROFIT</span>
                        </div>
                        <h2>{isRegister ? 'Create Account' : 'Welcome Back'}</h2>
                        <p>{isRegister ? 'Start trading with AI in seconds' : 'Sign in to your trading dashboard'}</p>
                    </div>

                    {/* Social Login Buttons */}
                    <div className="social-buttons">
                        <button className="btn-social btn-google" onClick={handleGoogle} disabled={loading}>
                            <svg viewBox="0 0 24 24" width="20" height="20">
                                <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 01-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z" />
                                <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
                                <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
                                <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
                            </svg>
                            Continue with Google
                        </button>
                        <button className="btn-social btn-facebook" onClick={handleFacebook} disabled={loading}>
                            <svg viewBox="0 0 24 24" width="20" height="20" fill="#1877F2">
                                <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z" />
                            </svg>
                            Continue with Facebook
                        </button>
                    </div>

                    <div className="divider">
                        <span>or continue with email</span>
                    </div>

                    {/* Email Form */}
                    <form onSubmit={handleEmailSubmit} className="login-form">
                        {isRegister && (
                            <div className="form-group">
                                <div className="input-icon"><User size={18} /></div>
                                <input
                                    type="text"
                                    placeholder="Full Name"
                                    value={name}
                                    onChange={e => setName(e.target.value)}
                                    required={isRegister}
                                />
                            </div>
                        )}
                        <div className="form-group">
                            <div className="input-icon"><Mail size={18} /></div>
                            <input
                                type="email"
                                placeholder="Email Address"
                                value={email}
                                onChange={e => setEmail(e.target.value)}
                                required
                            />
                        </div>
                        <div className="form-group">
                            <div className="input-icon"><Lock size={18} /></div>
                            <input
                                type={showPassword ? 'text' : 'password'}
                                placeholder="Password"
                                value={password}
                                onChange={e => setPassword(e.target.value)}
                                onFocus={() => setPasswordFocused(true)}
                                required
                            />
                            <button type="button" className="input-toggle" onClick={() => setShowPassword(!showPassword)}>
                                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                            </button>
                        </div>

                        {/* Password Strength — only during registration */}
                        {isRegister && (passwordFocused || password.length > 0) && (
                            <div className="password-validation">
                                {/* Strength bar */}
                                <div className="pw-strength-header">
                                    <span className="pw-strength-text">Password Strength</span>
                                    <span className="pw-strength-badge" style={{ color: strengthColor, borderColor: strengthColor }}>
                                        {strengthLabel}
                                    </span>
                                </div>
                                <div className="pw-strength-track">
                                    <div className="pw-strength-fill" style={{ width: `${strengthPct}%`, background: strengthColor }} />
                                </div>

                                {/* Rules checklist */}
                                <div className="pw-rules-grid">
                                    {passwordChecks.map(rule => (
                                        <div key={rule.id} className={`pw-rule ${rule.passed ? 'pw-rule-pass' : 'pw-rule-fail'}`}>
                                            <div className={`pw-rule-dot ${rule.passed ? 'pw-dot-pass' : 'pw-dot-fail'}`}>
                                                {rule.passed ? <CheckCircle size={14} /> : <XCircle size={14} />}
                                            </div>
                                            <span>{rule.label}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {displayError && (
                            <div className="form-error">
                                <AlertCircle size={16} style={{ flexShrink: 0 }} />
                                <span>{displayError}</span>
                            </div>
                        )}

                        <button
                            type="submit"
                            className="btn-primary btn-block"
                            disabled={loading || (isRegister && !allPassed)}
                        >
                            {loading ? 'Please wait...' : isRegister ? 'Create Account' : 'Sign In'}
                        </button>
                    </form>

                    <div className="login-footer">
                        <p>
                            {isRegister ? 'Already have an account?' : "Don't have an account?"}
                            <button
                                className="btn-link"
                                onClick={() => { setIsRegister(!isRegister); setLocalError(''); setPassword(''); setPasswordFocused(false); }}
                            >
                                {isRegister ? 'Sign In' : 'Create Account'}
                            </button>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default LoginPage;
