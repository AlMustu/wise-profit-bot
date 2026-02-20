"""
Discord/Telegram Alpha Scanner
Monitor crypto channels for alpha signals.
"""
import re
import requests
from datetime import datetime, timedelta
from typing import List
from collections import defaultdict


class AlphaScanner:
    """
    Scan Discord/Telegram for alpha signals.
    Features:
    - Keyword detection
    - Ticker extraction
    - Sentiment analysis
    - Alert generation
    """
    
    def __init__(self):
        # Channel configurations
        self.discord_webhooks = []
        self.telegram_channels = []
        
        # Keywords to monitor
        self.bullish_keywords = [
            'moon', 'pump', 'breakout', 'bullish', 'buy', 'long',
            'accumulating', 'undervalued', '100x', '10x', 'gem',
            'alpha', 'insider', 'launch', 'listing', 'partnership'
        ]
        
        self.bearish_keywords = [
            'dump', 'crash', 'bearish', 'sell', 'short', 'scam',
            'rug', 'overvalued', 'dead', 'avoid', 'warning'
        ]
        
        # Detected signals
        self.signals: List[dict] = []
        
        # Ticker mention counts
        self.ticker_mentions = defaultdict(int)
        
        # Alert callbacks
        self.on_signal_callbacks = []
    
    def add_discord_webhook(self, webhook_url: str, name: str = None):
        """
        Add Discord webhook for reading messages.
        """
        self.discord_webhooks.append({
            'url': webhook_url,
            'name': name or webhook_url[:20]
        })
    
    def add_telegram_channel(self, channel_id: str, name: str = None):
        """
        Add Telegram channel to monitor.
        """
        self.telegram_channels.append({
            'id': channel_id,
            'name': name or channel_id
        })
    
    def analyze_message(self, message: str, source: str = 'unknown') -> dict:
        """
        Analyze a message for trading signals.
        """
        message_lower = message.lower()
        
        # Extract tickers (e.g., $BTC, BTC/USDT, #ETH)
        ticker_pattern = r'\$([A-Z]{2,10})|#([A-Z]{2,10})|([A-Z]{2,10})/USDT'
        tickers = re.findall(ticker_pattern, message.upper())
        tickers = [t[0] or t[1] or t[2] for t in tickers if any(t)]
        
        # Count keyword matches
        bullish_count = sum(1 for kw in self.bullish_keywords if kw in message_lower)
        bearish_count = sum(1 for kw in self.bearish_keywords if kw in message_lower)
        
        # Determine sentiment
        if bullish_count > bearish_count:
            sentiment = 'BULLISH'
            confidence = min(bullish_count / 3, 1.0)
        elif bearish_count > bullish_count:
            sentiment = 'BEARISH'
            confidence = min(bearish_count / 3, 1.0)
        else:
            sentiment = 'NEUTRAL'
            confidence = 0
        
        # Update ticker mentions
        for ticker in tickers:
            self.ticker_mentions[ticker] += 1
        
        result = {
            'tickers': tickers,
            'sentiment': sentiment,
            'confidence': round(confidence, 2),
            'bullish_keywords': bullish_count,
            'bearish_keywords': bearish_count,
            'source': source,
            'timestamp': datetime.now().isoformat()
        }
        
        # Generate alert if high confidence
        if confidence > 0.5 and tickers:
            self.signals.append(result)
            self._trigger_callbacks(result)
        
        return result
    
    def _trigger_callbacks(self, signal: dict):
        """
        Trigger alert callbacks.
        """
        for callback in self.on_signal_callbacks:
            try:
                callback(signal)
            except:
                pass
    
    def add_callback(self, callback):
        """
        Add signal callback.
        """
        self.on_signal_callbacks.append(callback)
    
    def get_trending_tickers(self, hours: int = 24, min_mentions: int = 3) -> List[dict]:
        """
        Get tickers trending in social channels.
        """
        # Filter recent signals
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = [s for s in self.signals 
                  if datetime.fromisoformat(s['timestamp']) > cutoff]
        
        # Count mentions
        mentions = defaultdict(lambda: {'bullish': 0, 'bearish': 0, 'total': 0})
        
        for signal in recent:
            for ticker in signal['tickers']:
                mentions[ticker]['total'] += 1
                if signal['sentiment'] == 'BULLISH':
                    mentions[ticker]['bullish'] += 1
                elif signal['sentiment'] == 'BEARISH':
                    mentions[ticker]['bearish'] += 1
        
        # Filter and sort
        trending = []
        for ticker, data in mentions.items():
            if data['total'] >= min_mentions:
                sentiment_ratio = data['bullish'] / (data['bullish'] + data['bearish']) if (data['bullish'] + data['bearish']) > 0 else 0.5
                trending.append({
                    'ticker': ticker,
                    'mentions': data['total'],
                    'bullish': data['bullish'],
                    'bearish': data['bearish'],
                    'sentiment_ratio': round(sentiment_ratio, 2),
                    'signal': 'BUY' if sentiment_ratio > 0.7 else 'SELL' if sentiment_ratio < 0.3 else 'WATCH'
                })
        
        return sorted(trending, key=lambda x: x['mentions'], reverse=True)
    
    def scan_reddit(self, subreddits: List[str] = None) -> List[dict]:
        """
        Scan Reddit for crypto mentions.
        """
        subreddits = subreddits or ['cryptocurrency', 'CryptoMoonShots', 'altcoin']
        
        results = []
        
        for sub in subreddits:
            try:
                url = f"https://www.reddit.com/r/{sub}/hot.json?limit=25"
                headers = {'User-Agent': 'CryptoBot/1.0'}
                
                response = requests.get(url, headers=headers, timeout=10)
                data = response.json()
                
                for post in data.get('data', {}).get('children', []):
                    post_data = post.get('data', {})
                    title = post_data.get('title', '')
                    selftext = post_data.get('selftext', '')
                    
                    analysis = self.analyze_message(f"{title} {selftext}", f"reddit/{sub}")
                    
                    if analysis['tickers']:
                        results.append({
                            'source': f"r/{sub}",
                            'title': title[:100],
                            'tickers': analysis['tickers'],
                            'sentiment': analysis['sentiment'],
                            'upvotes': post_data.get('ups', 0)
                        })
                        
            except Exception as e:
                results.append({'source': sub, 'error': str(e)})
        
        return results
    
    def scan_twitter_mentions(self, keyword: str = 'crypto') -> dict:
        """
        Placeholder for Twitter/X scanning.
        Would require Twitter API credentials.
        """
        return {
            'note': 'Twitter API required',
            'setup': 'Add TWITTER_API_KEY to .env'
        }
    
    def get_signal_summary(self) -> dict:
        """
        Get summary of detected signals.
        """
        if not self.signals:
            return {'total_signals': 0}
        
        bullish = sum(1 for s in self.signals if s['sentiment'] == 'BULLISH')
        bearish = sum(1 for s in self.signals if s['sentiment'] == 'BEARISH')
        
        return {
            'total_signals': len(self.signals),
            'bullish': bullish,
            'bearish': bearish,
            'market_sentiment': 'BULLISH' if bullish > bearish else 'BEARISH',
            'top_tickers': self.get_trending_tickers()[:5]
        }
    
    def should_trade(self, symbol: str) -> dict:
        """
        Check if social sentiment supports trading.
        """
        base = symbol.split('/')[0]
        
        mentions = self.ticker_mentions.get(base, 0)
        
        # Check recent signals
        recent_bullish = sum(1 for s in self.signals[-20:] 
                           if base in s['tickers'] and s['sentiment'] == 'BULLISH')
        recent_bearish = sum(1 for s in self.signals[-20:] 
                           if base in s['tickers'] and s['sentiment'] == 'BEARISH')
        
        if mentions == 0:
            return {'signal': 'NEUTRAL', 'reason': 'No social data'}
        
        if recent_bullish > recent_bearish * 2:
            return {'signal': 'BUY', 'confidence': min(recent_bullish / 5, 1)}
        elif recent_bearish > recent_bullish * 2:
            return {'signal': 'SELL', 'confidence': min(recent_bearish / 5, 1)}
        
        return {'signal': 'NEUTRAL', 'mentions': mentions}
