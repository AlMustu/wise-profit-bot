"""
Advanced AI News Sentiment Analyzer
Uses transformer-based models for crypto-specific sentiment analysis.
"""
import requests
from datetime import datetime, timedelta
try:
    from transformers import pipeline
except ImportError:
    pipeline = None
from src.config import CRYPTOPANIC_API_KEY


class AdvancedSentimentAnalyzer:
    """
    Advanced sentiment analysis using transformer models.
    Combines news from multiple sources with AI classification.
    """
    
    def __init__(self):
        self.cryptopanic_url = "https://cryptopanic.com/api/v1/posts/"
        self.api_key = CRYPTOPANIC_API_KEY
        
        # Initialize transformer pipeline
        # Using FinBERT for financial sentiment
        try:
            if pipeline is None:
                raise ImportError("transformers not installed")
            self.sentiment_model = pipeline(
                "sentiment-analysis",
                model="ProsusAI/finbert",
                device=-1  # CPU
            )
            self.model_available = True
        except Exception as e:
            print(f"[SENTIMENT] Could not load FinBERT, falling back to basic: {e}")
            self.model_available = False
            self.sentiment_model = None
        
        self.cache = {}
        self.cache_ttl = 180  # 3 minutes
    
    def get_news_headlines(self, symbol: str, limit: int = 10) -> list:
        """
        Fetch recent news headlines for a symbol.
        """
        try:
            # Extract base currency
            base = symbol.split('/')[0].upper()
            
            # Map common symbols
            currency_map = {
                'BTC': 'BTC',
                'ETH': 'ETH', 
                'SOL': 'SOL',
                'DOGE': 'DOGE',
                'XRP': 'XRP',
                'BNB': 'BNB'
            }
            
            currency = currency_map.get(base, base)
            
            params = {
                'auth_token': self.api_key,
                'currencies': currency,
                'filter': 'hot',
                'public': 'true'
            }
            
            response = requests.get(self.cryptopanic_url, params=params, timeout=5)
            data = response.json()
            
            if 'results' not in data:
                return []
            
            headlines = []
            for item in data['results'][:limit]:
                headlines.append({
                    'title': item.get('title', ''),
                    'source': item.get('source', {}).get('title', ''),
                    'published': item.get('published_at', ''),
                    'votes': item.get('votes', {}),
                    'kind': item.get('kind', 'news')
                })
            
            return headlines
            
        except Exception as e:
            print(f"[SENTIMENT] Error fetching news: {e}")
            return []
    
    def analyze_headline(self, headline: str) -> dict:
        """
        Analyze a single headline using transformer model.
        """
        if not self.model_available or not headline:
            return {'label': 'neutral', 'score': 0.5}
        
        try:
            result = self.sentiment_model(headline[:512])[0]  # Truncate to model limit
            
            # FinBERT returns: positive, negative, neutral
            label = result['label'].lower()
            score = result['score']
            
            return {
                'label': label,
                'score': score,
                'raw': result
            }
        except Exception as e:
            return {'label': 'neutral', 'score': 0.5}
    
    def get_crypto_sentiment(self, symbol: str) -> dict:
        """
        Get comprehensive sentiment analysis for a crypto symbol.
        
        Returns:
            dict: {
                'score': float (-1 to 1),
                'label': 'BULLISH' | 'BEARISH' | 'NEUTRAL',
                'confidence': float (0-1),
                'headline_count': int,
                'details': list
            }
        """
        # Check cache
        cache_key = f"{symbol}_{datetime.now().strftime('%Y%m%d%H%M')}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        headlines = self.get_news_headlines(symbol)
        
        if not headlines:
            return {
                'score': 0,
                'label': 'NEUTRAL',
                'confidence': 0,
                'headline_count': 0,
                'details': []
            }
        
        details = []
        scores = []
        
        for h in headlines:
            analysis = self.analyze_headline(h['title'])
            
            # Convert label to score
            if analysis['label'] == 'positive':
                s = analysis['score']
            elif analysis['label'] == 'negative':
                s = -analysis['score']
            else:
                s = 0
            
            # Weight by vote count
            votes = h.get('votes', {})
            positive_votes = votes.get('positive', 0)
            negative_votes = votes.get('negative', 0)
            vote_weight = 1 + (positive_votes - negative_votes) * 0.1
            vote_weight = max(0.5, min(vote_weight, 2.0))
            
            weighted_score = s * vote_weight
            scores.append(weighted_score)
            
            details.append({
                'headline': h['title'][:100],
                'sentiment': analysis['label'],
                'score': round(weighted_score, 3)
            })
        
        # Calculate aggregate score
        avg_score = sum(scores) / len(scores) if scores else 0
        
        # Confidence based on agreement
        positive_count = sum(1 for s in scores if s > 0.2)
        negative_count = sum(1 for s in scores if s < -0.2)
        total = len(scores)
        
        if total > 0:
            agreement = max(positive_count, negative_count) / total
        else:
            agreement = 0
        
        # Determine label
        if avg_score > 0.2:
            label = 'BULLISH'
        elif avg_score < -0.2:
            label = 'BEARISH'
        else:
            label = 'NEUTRAL'
        
        result = {
            'score': round(avg_score, 3),
            'label': label,
            'confidence': round(agreement, 2),
            'headline_count': len(headlines),
            'details': details[:5]  # Top 5 for display
        }
        
        self.cache[cache_key] = result
        return result
    
    def should_trade(self, symbol: str, signal_type: str) -> dict:
        """
        Check if sentiment aligns with proposed trade.
        
        Args:
            symbol: Trading pair
            signal_type: 'BUY' or 'SELL'
        
        Returns:
            dict: {
                'aligned': bool,
                'reason': str,
                'sentiment': dict
            }
        """
        sentiment = self.get_crypto_sentiment(symbol)
        
        if signal_type == 'BUY':
            # Allow BUY if sentiment is not BEARISH
            aligned = sentiment['label'] != 'BEARISH' or sentiment['confidence'] < 0.5
            reason = f"Sentiment: {sentiment['label']} ({sentiment['score']:.2f})"
        else:
            # Allow SELL if sentiment is not BULLISH (for spot, we're only closing)
            aligned = True
            reason = "Sell (closing position)"
        
        return {
            'aligned': aligned,
            'reason': reason,
            'sentiment': sentiment
        }
