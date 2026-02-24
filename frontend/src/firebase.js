// Firebase Configuration — WISE PROFIT CRYPTO
// Project: wise-profit-crypto
import { initializeApp } from 'firebase/app';
import { getAnalytics, isSupported } from 'firebase/analytics';
import {
    getAuth,
    GoogleAuthProvider,
    FacebookAuthProvider,
    signInWithPopup,
    signInWithEmailAndPassword,
    createUserWithEmailAndPassword,
    signOut,
    onAuthStateChanged,
    updateProfile,
    sendEmailVerification
} from 'firebase/auth';

const firebaseConfig = {
    apiKey: "AIzaSyBSU9Yp932hvDR-otA-Lv3bVa01BleBogY",
    authDomain: "wise-profit-crypto.firebaseapp.com",
    projectId: "wise-profit-crypto",
    storageBucket: "wise-profit-crypto.firebasestorage.app",
    messagingSenderId: "514026072456",
    appId: "1:514026072456:web:b028179f3f31e42f93323d",
    measurementId: "G-KGEK4YD9LT"
};

const app = initializeApp(firebaseConfig);

// Analytics (only in browser, not during SSR/build)
isSupported().then(yes => yes && getAnalytics(app)).catch(() => { });

const auth = getAuth(app);

const googleProvider = new GoogleAuthProvider();
const facebookProvider = new FacebookAuthProvider();

export {
    auth,
    googleProvider,
    facebookProvider,
    signInWithPopup,
    signInWithEmailAndPassword,
    createUserWithEmailAndPassword,
    signOut,
    onAuthStateChanged,
    updateProfile,
    sendEmailVerification
};
