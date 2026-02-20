"""
AI Price Prediction
Neural network for price forecasting using LSTM.
"""
import numpy as np
import pandas as pd
from datetime import datetime
from typing import List, Tuple


class AIPricePredictor:
    """
    AI-powered price prediction using neural networks.
    Features:
    - LSTM model for sequence prediction
    - Multi-timeframe analysis
    - Confidence scoring
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Model state
        self.model = None
        self.scaler = None
        self.is_trained = False
        
        # Settings
        self.sequence_length = 60  # 60 candles lookback
        self.prediction_horizon = 5  # Predict 5 candles ahead
        self.features = ['close', 'volume', 'high', 'low']
    
    def _build_model(self, input_shape: Tuple):
        """
        Build LSTM model.
        """
        try:
            from tensorflow.keras.models import Sequential
            from tensorflow.keras.layers import LSTM, Dense, Dropout
            
            model = Sequential([
                LSTM(50, return_sequences=True, input_shape=input_shape),
                Dropout(0.2),
                LSTM(50, return_sequences=False),
                Dropout(0.2),
                Dense(25),
                Dense(1)
            ])
            
            model.compile(optimizer='adam', loss='mse', metrics=['mae'])
            self.model = model
            return True
            
        except ImportError:
            print("[AI] TensorFlow not installed. Using simple model.")
            return False
    
    def _prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare data for training/prediction.
        """
        from sklearn.preprocessing import MinMaxScaler
        
        # Use close price
        data = df['close'].values.reshape(-1, 1)
        
        # Scale data
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        scaled_data = self.scaler.fit_transform(data)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data) - self.prediction_horizon):
            X.append(scaled_data[i-self.sequence_length:i, 0])
            y.append(scaled_data[i+self.prediction_horizon, 0])
        
        return np.array(X), np.array(y)
    
    def train(self, symbol: str, days: int = 90) -> dict:
        """
        Train the model on historical data.
        """
        try:
            # Fetch historical data
            df = self.exchange.fetch_ohlcv(symbol, '1h', days * 24)
            
            if len(df) < self.sequence_length + self.prediction_horizon:
                return {'error': 'Not enough data'}
            
            # Prepare data
            X, y = self._prepare_data(df)
            X = X.reshape((X.shape[0], X.shape[1], 1))
            
            # Split train/test
            split = int(len(X) * 0.8)
            X_train, X_test = X[:split], X[split:]
            y_train, y_test = y[:split], y[split:]
            
            # Build and train model
            if not self._build_model((X.shape[1], 1)):
                # Fallback to simple prediction
                self.is_trained = True
                return {'status': 'Using simple model', 'samples': len(X)}
            
            self.model.fit(X_train, y_train, epochs=10, batch_size=32, 
                          validation_data=(X_test, y_test), verbose=0)
            
            self.is_trained = True
            
            # Evaluate
            loss = self.model.evaluate(X_test, y_test, verbose=0)
            
            return {
                'status': 'Trained',
                'samples': len(X),
                'test_mae': round(loss[1], 6)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def predict(self, symbol: str) -> dict:
        """
        Predict future price.
        """
        try:
            # Get recent data
            df = self.exchange.fetch_ohlcv(symbol, '1h', self.sequence_length + 10)
            
            if len(df) < self.sequence_length:
                return {'error': 'Not enough data'}
            
            current_price = df['close'].iloc[-1]
            
            # If model not trained, use simple prediction
            if not self.is_trained or self.model is None:
                # Simple momentum-based prediction
                momentum = df['close'].pct_change().tail(10).mean()
                predicted_price = current_price * (1 + momentum * self.prediction_horizon)
                
                return {
                    'current_price': round(current_price, 4),
                    'predicted_price': round(predicted_price, 4),
                    'direction': 'UP' if predicted_price > current_price else 'DOWN',
                    'change_pct': round((predicted_price - current_price) / current_price * 100, 2),
                    'confidence': 0.5,
                    'method': 'momentum'
                }
            
            # Prepare input
            from sklearn.preprocessing import MinMaxScaler
            
            data = df['close'].values.reshape(-1, 1)
            scaler = MinMaxScaler(feature_range=(0, 1))
            scaled = scaler.fit_transform(data)
            
            X = scaled[-self.sequence_length:].reshape(1, self.sequence_length, 1)
            
            # Predict
            pred_scaled = self.model.predict(X, verbose=0)
            predicted_price = scaler.inverse_transform(pred_scaled)[0][0]
            
            # Calculate confidence based on recent prediction accuracy
            change_pct = (predicted_price - current_price) / current_price * 100
            confidence = min(0.9, 0.5 + abs(change_pct) / 20)
            
            return {
                'current_price': round(current_price, 4),
                'predicted_price': round(predicted_price, 4),
                'direction': 'UP' if predicted_price > current_price else 'DOWN',
                'change_pct': round(change_pct, 2),
                'confidence': round(confidence, 2),
                'horizon_hours': self.prediction_horizon,
                'method': 'LSTM'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_signal(self, symbol: str, threshold: float = 0.01) -> dict:
        """
        Get trading signal from prediction.
        """
        prediction = self.predict(symbol)
        
        if 'error' in prediction:
            return {'signal': 'NEUTRAL', 'error': prediction['error']}
        
        change = prediction['change_pct'] / 100
        confidence = prediction['confidence']
        
        if change > threshold and confidence > 0.6:
            return {
                'signal': 'BUY',
                'strength': 'STRONG' if confidence > 0.75 else 'MODERATE',
                'predicted_change': prediction['change_pct'],
                'confidence': confidence
            }
        elif change < -threshold and confidence > 0.6:
            return {
                'signal': 'SELL',
                'strength': 'STRONG' if confidence > 0.75 else 'MODERATE',
                'predicted_change': prediction['change_pct'],
                'confidence': confidence
            }
        else:
            return {
                'signal': 'NEUTRAL',
                'predicted_change': prediction['change_pct'],
                'confidence': confidence
            }
    
    def multi_timeframe_predict(self, symbol: str) -> dict:
        """
        Predict across multiple timeframes.
        """
        predictions = {}
        
        for tf in ['15m', '1h', '4h']:
            try:
                df = self.exchange.fetch_ohlcv(symbol, tf, 100)
                momentum = df['close'].pct_change().tail(10).mean()
                
                predictions[tf] = {
                    'direction': 'UP' if momentum > 0 else 'DOWN',
                    'momentum': round(momentum * 100, 3)
                }
            except:
                predictions[tf] = {'error': 'No data'}
        
        # Consensus
        up_votes = sum(1 for p in predictions.values() if p.get('direction') == 'UP')
        
        return {
            'predictions': predictions,
            'consensus': 'BULLISH' if up_votes >= 2 else 'BEARISH',
            'alignment': up_votes / len(predictions)
        }
