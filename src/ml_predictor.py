"""
Predictive AI Engine
Uses Machine Learning to predict short-term price movements based on 
Order Book Imbalance, Volume Profile, and Technical Indicators.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os


class MLPredictor:
    """
    Predictive Model for High-Frequency / Short-Term Edge.
    Features:
    - Order Book Imbalance (Bid/Ask pressure)
    - Momentum & Volatility
    - Random Forest Classification
    """
    
    def __init__(self, model_path='models/predictor.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        
        # Create models dir if not exists
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        # Try to load existing model
        self.load_model()
        
    def load_model(self):
        if os.path.exists(self.model_path):
            try:
                data = joblib.load(self.model_path)
                self.model = data['model']
                self.scaler = data['scaler']
                print(f"[ML Engine] Loaded predictive model from {self.model_path}")
            except Exception as e:
                print(f"[ML Engine] Failed to load model: {e}")
        else:
            print("[ML Engine] No pre-trained model found. Needs training.")
            self.model = RandomForestClassifier(
                n_estimators=100, 
                max_depth=5, 
                random_state=42,
                class_weight='balanced'
            )
            
    def save_model(self):
        if self.model is not None:
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler
            }, self.model_path)
            print(f"[ML Engine] Model saved to {self.model_path}")

    def prepare_features(self, df: pd.DataFrame, orderbook: dict = None) -> pd.DataFrame:
        """
        Engineers features from OHLCV and real-time Order Book.
        """
        features = pd.DataFrame(index=df.index)
        
        # 1. Price Momentum
        features['return_1p'] = df['close'].pct_change(1)
        features['return_3p'] = df['close'].pct_change(3)
        features['return_5p'] = df['close'].pct_change(5)
        
        # 2. Volatility
        features['volatility_5p'] = df['close'].pct_change().rolling(5).std()
        
        # 3. Volume Trends
        features['vol_change'] = df['volume'].pct_change()
        features['vol_ma_ratio'] = df['volume'] / df['volume'].rolling(20).mean()
        
        # 4. Order Book Imbalance (If available)
        if orderbook is not None and len(features) > 0:
            try:
                # Calculate depth up to 1% away from mid price
                bids = pd.DataFrame(orderbook['bids'], columns=['price', 'amount'])
                asks = pd.DataFrame(orderbook['asks'], columns=['price', 'amount'])
                
                mid_price = (bids['price'].iloc[0] + asks['price'].iloc[0]) / 2
                
                # Filter amounts within 1% of mid
                bid_vol = bids[bids['price'] >= mid_price * 0.99]['amount'].sum()
                ask_vol = asks[asks['price'] <= mid_price * 1.01]['amount'].sum()
                
                # Imbalance: +1 means all bids, -1 means all asks
                imbalance = (bid_vol - ask_vol) / (bid_vol + ask_vol)
                features.loc[features.index[-1], 'ob_imbalance'] = imbalance
            except:
                features['ob_imbalance'] = 0.0
        else:
            features['ob_imbalance'] = 0.0
            
        return features.dropna()

    def create_labels(self, df: pd.DataFrame, horizon: int = 3, threshold: float = 0.002) -> pd.Series:
        """
        Creates classification labels for training.
        1 = Price goes up > threshold in 'horizon' periods
        -1 = Price goes down > threshold
        0 = Sideways
        """
        future_returns = df['close'].shift(-horizon) / df['close'] - 1
        
        labels = pd.Series(0, index=df.index)
        labels[future_returns > threshold] = 1
        labels[future_returns < -threshold] = -1
        
        return labels

    def train(self, df: pd.DataFrame):
        """Trains the Random Forest model on historical data."""
        print("[ML Engine] Engineering features for training...")
        
        features = self.prepare_features(df)
        labels = self.create_labels(df)
        
        # Align features and labels (drop NaNs from shifting)
        valid_idx = features.index.intersection(labels.dropna().index)
        X = features.loc[valid_idx]
        y = labels.loc[valid_idx]
        
        if len(X) < 100:
            print("[ML Engine] Not enough data to train model.")
            return False
            
        print(f"[ML Engine] Training model on {len(X)} samples...")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train
        self.model.fit(X_scaled, y)
        self.save_model()
        
        # Quick eval on train set
        acc = self.model.score(X_scaled, y)
        print(f"[ML Engine] Training complete. In-sample accuracy: {acc:.2%}")
        return True

    def predict(self, df: pd.DataFrame, orderbook: dict = None) -> dict:
        """
        Generates a prediction for the current state.
        Returns: { 'signal': 'BUY'|'SELL'|'HOLD', 'confidence': 0-1 }
        """
        if self.model is None or not hasattr(self.model, 'classes_'):
            return {'signal': 'HOLD', 'confidence': 0.0, 'reason': 'Model not trained'}
            
        # Get latest features
        features = self.prepare_features(df, orderbook)
        
        if len(features) == 0:
            return {'signal': 'HOLD', 'confidence': 0.0, 'reason': 'Not enough data for features'}
            
        # We only care about the most recent row
        latest_X = features.iloc[[-1]]
        
        try:
            X_scaled = self.scaler.transform(latest_X)
            
            # Predict
            pred_class = self.model.predict(X_scaled)[0]
            probs = self.model.predict_proba(X_scaled)[0]
            confidence = max(probs)
            
            # Map class to signal
            signal_map = {1: 'BUY', -1: 'SELL', 0: 'HOLD'}
            signal = signal_map.get(pred_class, 'HOLD')
            
            # Only return signal if confidence is somewhat high (e.g. > 55%)
            if confidence < 0.55:
                 signal = 'HOLD'
            
            return {
                'signal': signal,
                'confidence': confidence,
                'imbalance': latest_X['ob_imbalance'].iloc[0] if 'ob_imbalance' in latest_X else 0
            }
            
        except Exception as e:
            print(f"[ML Engine] Prediction error: {e}")
            return {'signal': 'HOLD', 'confidence': 0.0, 'reason': str(e)}
