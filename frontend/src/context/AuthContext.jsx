import React, { createContext, useContext, useState, useEffect } from 'react';
import {
    auth,
    googleProvider,
    facebookProvider,
    signInWithPopup,
    signInWithEmailAndPassword,
    createUserWithEmailAndPassword,
    signOut as firebaseSignOut,
    onAuthStateChanged,
    updateProfile,
    sendEmailVerification
} from '../firebase';

const AuthContext = createContext(null);

export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const unsubscribe = onAuthStateChanged(auth, async (firebaseUser) => {
            if (firebaseUser) {
                const token = await firebaseUser.getIdToken();
                const providerIsEmail = firebaseUser.providerData[0]?.providerId === 'password';
                const needsVerification = providerIsEmail && !firebaseUser.emailVerified;

                setUser({
                    uid: firebaseUser.uid,
                    email: firebaseUser.email,
                    displayName: firebaseUser.displayName,
                    photoURL: firebaseUser.photoURL,
                    emailVerified: firebaseUser.emailVerified,
                    needsVerification,
                    token
                });
            } else {
                setUser(null);
            }
            setLoading(false);
        });

        return () => unsubscribe();
    }, []);

    const loginWithGoogle = async () => {
        try {
            setError('');
            const result = await signInWithPopup(auth, googleProvider);
            return result.user;
        } catch (err) {
            setError(err.message);
            throw err;
        }
    };

    const loginWithFacebook = async () => {
        try {
            setError('');
            const result = await signInWithPopup(auth, facebookProvider);
            return result.user;
        } catch (err) {
            setError(err.message);
            throw err;
        }
    };

    const loginWithEmail = async (email, password) => {
        try {
            setError('');
            const result = await signInWithEmailAndPassword(auth, email, password);
            return result.user;
        } catch (err) {
            setError(err.message);
            throw err;
        }
    };

    const registerWithEmail = async (email, password, displayName) => {
        try {
            setError('');
            const result = await createUserWithEmailAndPassword(auth, email, password);
            if (displayName) {
                await updateProfile(result.user, { displayName });
            }
            // Send verification email
            await sendEmailVerification(result.user);
            return result.user;
        } catch (err) {
            setError(err.message);
            throw err;
        }
    };

    const resendVerification = async () => {
        try {
            if (auth.currentUser && !auth.currentUser.emailVerified) {
                await sendEmailVerification(auth.currentUser);
                return true;
            }
            return false;
        } catch (err) {
            setError(err.message);
            throw err;
        }
    };

    const refreshUser = async () => {
        if (auth.currentUser) {
            await auth.currentUser.reload();
            const token = await auth.currentUser.getIdToken(true);
            const verified = auth.currentUser.emailVerified;
            setUser({
                uid: auth.currentUser.uid,
                email: auth.currentUser.email,
                displayName: auth.currentUser.displayName,
                photoURL: auth.currentUser.photoURL,
                emailVerified: verified,
                needsVerification: !verified,
                token
            });
            return verified;
        }
        return false;
    };

    const logout = async () => {
        try {
            await firebaseSignOut(auth);
            setUser(null);
        } catch (err) {
            setError(err.message);
        }
    };

    const getToken = async () => {
        if (auth.currentUser) {
            return await auth.currentUser.getIdToken(true);
        }
        return null;
    };

    const value = {
        user,
        loading,
        error,
        loginWithGoogle,
        loginWithFacebook,
        loginWithEmail,
        registerWithEmail,
        resendVerification,
        refreshUser,
        logout,
        getToken,
        // Only fully authenticated if user exists AND doesn't need email verification
        isAuthenticated: !!user && !user.needsVerification
    };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
}
