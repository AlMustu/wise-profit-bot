"""
Hidden Markov Models (HMM)
Detect hidden market regimes (Bull/Bear/Sideways).
"""
import numpy as np
try:
    from hmmlearn.hmm import GaussianHMM
except ImportError:
    GaussianHMM = None

class MarketRegimeHMM:
    """
    Uses HMM to uncover hidden states generating the price returns.
    """
    def __init__(self):
        self.model = None
        self.available = GaussianHMM is not None

    def train(self, returns):
        if not self.available:
            return
            
        # Reshape for sklearn
        X = np.array(returns).reshape(-1, 1)
        
        # Check for valid data
        if np.isnan(X).any() or np.isinf(X).any():
            return

        import warnings
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning)
            # Assume 3 states: Low Vol/Bull, High Vol/Bear, Transition
            self.model = GaussianHMM(n_components=3, covariance_type="full", n_iter=100)
            self.model.fit(X)

    def predict_state(self, returns) -> int:
        if not self.model:
            return -1
        X = np.array(returns).reshape(-1, 1)
        return self.model.predict(X)[-1]

    def analyze(self, close_prices: list) -> dict:
        if not self.available:
            return {'error': 'hmmlearn not installed'}
            
        if len(close_prices) < 100:
            return {'error': 'Need more data for HMM'}
            
        # Calculate returns
        prices = np.array(close_prices)
        returns = np.diff(np.log(prices))
        
        try:
            self.train(returns)
            state = self.predict_state(returns)
            
            # Identify what the state means (heuristic: look at mean/variance of that state)
            # This is complex to do dynamically perfectly, but we can return the ID
            
            return {
                'current_regime_id': int(state),
                'n_regimes': 3,
                'method': 'GaussianHMM'
            }
        except Exception as e:
            return {'error': str(e)}
