import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { TrendingUp, Mail, Lock, User, Eye, EyeOff, ArrowLeft } from 'lucide-react';

function LoginPage() {
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();
    const { loginWithGoogle, loginWithFacebook, loginWithEmail, registerWithEmail, error, isAuthenticated } = useAuth();

    const [isRegister, setIsRegister] = useState(searchParams.get('mode') === 'register');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [name, setName] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);
    const [localError, setLocalError] = useState('');

    useEffect(() => {
        if (isAuthenticated) navigate('/dashboard');
    }, [isAuthenticated, navigate]);

    const handleEmailSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setLocalError('');
        try {
            if (isRegister) {
                await registerWithEmail(email, password, name);
            } else {
                await loginWithEmail(email, password);
            }
            navigate('/dashboard');
        } catch (err) {
            setLocalError(formatError(err.code || err.message));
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
            'auth/email-already-in-use': 'This email is already registered. Try signing in.',
            'auth/invalid-email': 'Invalid email address.',
            'auth/weak-password': 'Password must be at least 6 characters.',
            'auth/user-not-found': 'No account found with this email.',
            'auth/wrong-password': 'Incorrect password.',
            'auth/popup-closed-by-user': 'Sign-in was cancelled.',
            'auth/invalid-credential': 'Invalid email or password.',
        };
        return map[code] || code || 'An error occurred. Please try again.';
    };

    const displayError = localError || error;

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
                            <span>ALADDIN</span>
                        </div>
                        <h2>{isRegister ? 'Create Account' : 'Welcome Back'}</h2>
                        <p>{isRegister ? 'Start trading with AI in seconds' : 'Sign in to your trading dashboard'}</p>
                    </div>

                    {/* Social Login Buttons */}
                    <div className="social-buttons">
                        <button
                            className="btn-social btn-google"
                            onClick={handleGoogle}
                            disabled={loading}
                        >
                            <svg viewBox="0 0 24 24" width="20" height="20">
                                <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 01-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z" />
                                <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
                                <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
                                <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
                            </svg>
                            Continue with Google
                        </button>
                        <button
                            className="btn-social btn-facebook"
                            onClick={handleFacebook}
                            disabled={loading}
                        >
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
                                required
                                minLength={6}
                            />
                            <button
                                type="button"
                                className="input-toggle"
                                onClick={() => setShowPassword(!showPassword)}
                            >
                                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                            </button>
                        </div>

                        {displayError && (
                            <div className="form-error">{displayError}</div>
                        )}

                        <button
                            type="submit"
                            className="btn-primary btn-block"
                            disabled={loading}
                        >
                            {loading ? 'Please wait...' : isRegister ? 'Create Account' : 'Sign In'}
                        </button>
                    </form>

                    <div className="login-footer">
                        <p>
                            {isRegister ? 'Already have an account?' : "Don't have an account?"}
                            <button
                                className="btn-link"
                                onClick={() => { setIsRegister(!isRegister); setLocalError(''); }}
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
