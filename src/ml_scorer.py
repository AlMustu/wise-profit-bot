"""
Machine Learning Signal Scorer
Uses ML models to predict signal quality based on historical trade outcomes.
"""
import pickle
import json
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from src.database_manager import DatabaseManager



class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NpEncoder, self).default(obj)

class MLSignalScorer:
    """
    Machine learning model to score trading signals based on historical performance.
    """
    
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()
        self.model = None
        self.feature_columns = []
        self.model_path = 'models/signal_scorer.pkl'
        
        # Try to load existing model
        self._load_model()
    
    def _load_model(self):
        """
        Load trained model from disk.
        """
        try:
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.feature_columns = data['features']
                print(f"[ML] Loaded model with {len(self.feature_columns)} features")
        except FileNotFoundError:
            print("[ML] No trained model found. Train with .train() first.")
        except Exception as e:
            print(f"[ML] Error loading model: {e}")
    
    def _save_model(self):
        """
        Save trained model to disk.
        """
        import os
        os.makedirs('models', exist_ok=True)
        
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'features': self.feature_columns
            }, f)
    
    def extract_features(self, df: pd.DataFrame) -> dict:
        """
        Extract features from a DataFrame row for model prediction.
        """
        if df.empty:
            return {}
        
        current = df.iloc[-1]
        
        features = {}
        
        # Price action features
        features['rsi'] = current.get('RSI', 50)
        features['rsi_7'] = current.get('RSI_7', 50)
        
        # EMA relationships
        features['ema_9_21_diff'] = (current.get('EMA_9', 0) - current.get('EMA_21', 0)) / current['close'] * 100 if current['close'] > 0 else 0
        features['ema_20_50_diff'] = (current.get('EMA_20', 0) - current.get('EMA_50', 0)) / current['close'] * 100 if current['close'] > 0 else 0
        features['price_vs_ema20'] = (current['close'] - current.get('EMA_20', current['close'])) / current['close'] * 100
        
        # Volatility
        features['atr_pct'] = current.get('ATR', 0) / current['close'] * 100 if current['close'] > 0 else 0
        
        # Volume
        features['vol_spike'] = 1 if current.get('VOL_SPIKE', False) else 0
        
        # Patterns
        features['engulfing'] = current.get('CDL_ENGULFING', 0)
        
        # SMC Features
        features['bos_bullish'] = 1 if current.get('BOS_Bullish', False) else 0
        features['bos_bearish'] = 1 if current.get('BOS_Bearish', False) else 0
        features['fvg_bullish'] = 1 if current.get('FVG_Bullish', False) else 0
        features['fvg_bearish'] = 1 if current.get('FVG_Bearish', False) else 0
        
        # Bollinger Bands
        if 'BB_Upper' in current and 'BB_Lower' in current:
            bb_range = current['BB_Upper'] - current['BB_Lower']
            features['bb_position'] = (current['close'] - current['BB_Lower']) / bb_range if bb_range > 0 else 0.5
            features['bb_width'] = bb_range / current['close'] * 100 if current['close'] > 0 else 0
            
        # Recent momentum
        if len(df) >= 5:
            recent = df.tail(5)
            features['momentum_5'] = (recent['close'].iloc[-1] - recent['close'].iloc[0]) / recent['close'].iloc[0] * 100
        
        # 10-bar momentum
        if len(df) >= 10:
            recent_10 = df.tail(10)
            features['momentum_10'] = (recent_10['close'].iloc[-1] - recent_10['close'].iloc[0]) / recent_10['close'].iloc[0] * 100
        
        # ============ EXPANDED FEATURES (Profitability Upgrade) ============
        
        # ATR percentile (where current ATR sits vs recent history)
        if 'ATR' in df.columns and len(df) >= 50:
            atr_values = df['ATR'].tail(50)
            features['atr_percentile'] = (atr_values < current.get('ATR', 0)).mean() * 100
        
        # MACD histogram direction
        if 'MACDh_12_26_9' in current:
            features['macd_histogram'] = float(current.get('MACDh_12_26_9', 0))
        elif 'MACD_histogram' in current:
            features['macd_histogram'] = float(current.get('MACD_histogram', 0))
        
        # Candle body ratio (measure of conviction)
        body = abs(current['close'] - current['open'])
        wick = current['high'] - current['low']
        features['body_ratio'] = body / wick if wick > 0 else 0.5
        
        # Trend strength (EMA 20 slope over last 5 bars)
        if 'EMA_20' in df.columns and len(df) >= 5:
            ema_slope = (df['EMA_20'].iloc[-1] - df['EMA_20'].iloc[-5]) / df['EMA_20'].iloc[-5] * 100
            features['ema20_slope'] = ema_slope
        
        # Support/Resistance proximity
        features['near_support'] = 1 if current.get('Near_Support', False) else 0
        features['near_resistance'] = 1 if current.get('Near_Resistance', False) else 0
        
        # Harmonic patterns
        features['harmonic_bullish'] = 1 if current.get('Harmonic_Bullish', False) else 0
        features['harmonic_bearish'] = 1 if current.get('Harmonic_Bearish', False) else 0
        
        # ADX (trend strength indicator)
        features['adx'] = float(current.get('ADX', 25))
        
        # Price vs VWAP/POC
        if 'POC' in current:
            features['price_vs_poc'] = (current['close'] - current['POC']) / current['close'] * 100 if current['close'] > 0 else 0
        
        # Regime encoding (numeric)
        if 'EMA_20' in current and 'EMA_50' in current:
            ema_gap = (current['EMA_20'] - current['EMA_50']) / current['close'] * 100 if current['close'] > 0 else 0
            features['regime_ema_gap'] = ema_gap
        
        # ============ FIX 35: QUANT FEATURES FOR ML ============
        # These are injected by bot.py via df.attrs or passed separately
        # We use safe .get() on df.attrs to avoid crashes
        quant = getattr(df, 'attrs', {}) if hasattr(df, 'attrs') else {}
        features['hurst_exponent'] = float(quant.get('hurst_exponent', 0.5))
        features['garch_vol_forecast'] = float(quant.get('garch_vol_forecast', 0.0))
        features['kalman_deviation'] = float(quant.get('kalman_deviation', 0.0))
        features['regime_numeric'] = float(quant.get('regime_numeric', 1.0))
        features['hmm_state'] = float(quant.get('hmm_state', -1.0))
        features['funding_rate'] = float(quant.get('funding_rate', 0.0))
        features['order_flow_score'] = float(quant.get('order_flow_score', 0.0))
        features['fear_greed_value'] = float(quant.get('fear_greed_value', 50.0))
        features['whale_bias_numeric'] = float(quant.get('whale_bias_numeric', 0.0))
            
        # Standard Features (Safety Fallbacks)
        last_row = df.iloc[-1]
        features.update({
            'rsi': float(last_row.get('rsi', last_row.get('RSI', 50))),
            'volume_ratio': float(last_row.get('volume', 0)) / (float(df['volume'].mean()) + 1e-5),
            'volatility': float(df['close'].pct_change().std() * 100),
            'hour': int(last_row.name.hour) if hasattr(last_row.name, 'hour') else 0,
            'day_of_week': int(last_row.name.dayofweek) if hasattr(last_row.name, 'dayofweek') else 0
        })
        return features
    
    
    def save_snapshot(self, df: pd.DataFrame, trade_id: int):
        """
        Saves current feature set to DB linked to a trade.
        """
        try:
            features = self.extract_features(df)
            if not features:
                print(f"[ML] Warning: No features extracted for trade {trade_id}")
                return
            
            features_json = json.dumps(features, cls=NpEncoder)
            self.db.log_training_snapshot(trade_id, "UNKNOWN", features_json)
            # print(f"[ML] Snapshot saved for trade #{trade_id}")
            
        except Exception as e:
            print(f"[ML] Error saving snapshot: {e}")

    def prepare_training_data(self) -> tuple:
        """
        Prepare training data from real historical snapshots in DB.
        """
        raw_data = self.db.get_training_data()
        
        if len(raw_data) < 20:
            return None, None, f"Not enough training data (Found {len(raw_data)}, Need 20+). Please let the bot trade more."
            
        X = []
        y = []
        
        for row in raw_data:
            try:
                features_json, outcome = row
                features = json.loads(features_json)
                
                # Ensure consistent feature order
                # If features are missing (from older versions), skip or fill 0
                sample = []
                # Define canonical feature list if not already
                if not self.feature_columns:
                    # Initialize from first sample if empty
                    self.feature_columns = list(features.keys())
                    
                for col in self.feature_columns:
                    sample.append(features.get(col, 0))
                    
                X.append(sample)
                y.append(outcome)
            except Exception as e:
                print(f"[ML] Error parsing training row: {e}")
                continue
                
        return np.array(X), np.array(y), None
    
    def train(self) -> dict:
        """
        Train the ML model on historical data.
        """
        X, y, error = self.prepare_training_data()
        
        if error:
            return {'success': False, 'error': error}
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Clean NaN/Inf values (GradientBoostingClassifier doesn't accept NaN)
        X_train = np.nan_to_num(X_train, nan=0.0, posinf=0.0, neginf=0.0)
        X_test = np.nan_to_num(X_test, nan=0.0, posinf=0.0, neginf=0.0)
        
        # ============ FIX 36: UPGRADED ML HYPERPARAMETERS ============
        # Was: n_estimators=100, max_depth=5, learning_rate=0.1, no regularization
        # Now: More trees, lower LR, stochastic boosting, regularization
        self.model = GradientBoostingClassifier(
            n_estimators=300,       # 3x more trees (was 100)
            max_depth=4,            # Slightly shallower to reduce overfitting (was 5)
            learning_rate=0.05,     # Lower LR + more trees = smoother (was 0.1)
            subsample=0.8,          # Stochastic boosting
            min_samples_leaf=10,    # Prevent overfitting on small samples
            max_features='sqrt',    # Feature bagging
            random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        self._last_accuracy = round(accuracy * 100, 2)
        
        # Save model
        self._save_model()
        
        # Feature importance
        importance = dict(zip(self.feature_columns, self.model.feature_importances_))
        top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'success': True,
            'accuracy': round(accuracy * 100, 2),
            'train_size': len(X_train),
            'test_size': len(X_test),
            'top_features': top_features
        }
    
    def predict(self, df: pd.DataFrame) -> dict:
        """
        Predict signal quality from current market data.
        
        Returns:
            dict: {
                'score': float (0-1, probability of winning trade),
                'confidence': str ('LOW', 'MEDIUM', 'HIGH'),
                'recommendation': str,
                'features_used': int
            }
        """
        if self.model is None:
            return {'score': 0.5, 'confidence': 'LOW', 'recommendation': 'Model not trained'}
        
        # Extract features
        features = self.extract_features(df)
        
        if not features:
            return {'score': 0.5, 'confidence': 'LOW', 'recommendation': 'Insufficient data'}
        
        # Ensure features match training columns
        X = []
        for col in self.feature_columns:
            X.append(features.get(col, 0))
        
        X = np.array(X).reshape(1, -1)
        X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
        
        # Predict probability
        try:
            proba = self.model.predict_proba(X)[0][1]  # Probability of class 1 (win)
        except Exception as e:
            return {'score': 0.5, 'confidence': 'LOW', 'recommendation': f'Prediction error: {e}'}
        
        # Determine confidence
        if proba > 0.7:
            confidence = 'HIGH'
            recommendation = 'STRONG BUY'
        elif proba > 0.55:
            confidence = 'MEDIUM'
            recommendation = 'BUY'
        elif proba > 0.45:
            confidence = 'LOW'
            recommendation = 'NEUTRAL'
        else:
            confidence = 'LOW'
            recommendation = 'AVOID'
        
        return {
            'score': round(proba, 3),
            'confidence': confidence,
            'recommendation': recommendation,
            'features_used': len(self.feature_columns)
        }
    
    def should_take_trade(self, df: pd.DataFrame, min_score: float = 0.55) -> bool:
        """
        Simple boolean check if trade should be taken.
        """
        result = self.predict(df)
        return result['score'] >= min_score
    
    def get_model_stats(self) -> dict:
        """
        Get model statistics and info.
        """
        if self.model is None:
            return {'trained': False}
        
        # Get feature importances
        top_features = []
        try:
            importance = dict(zip(self.feature_columns, self.model.feature_importances_))
            top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:8]
        except Exception:
            pass
        
        return {
            'trained': True,
            'model_type': type(self.model).__name__,
            'features': self.feature_columns,
            'feature_count': len(self.feature_columns),
            'top_features': top_features,
            'accuracy': getattr(self, '_last_accuracy', None)
        }
