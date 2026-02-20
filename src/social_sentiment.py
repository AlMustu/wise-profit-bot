"""
Social Media Sentiment Analyzer
Scrapes Twitter/X and other platforms for real-time crypto sentiment.
"""
import requests
import re
from datetime import datetime, timedelta
from collections import Counter


class SocialSentimentAnalyzer:
    """
    Analyzes social media sentiment for crypto assets.
    """
    
    def __init__(self):
        # LunarCrush API (crypto-specific social data)
        self.lunarcrush_url = "https://lunarcrush.com/api3"
        self.lunarcrush_key = ""  # Optional API key
        
        # Reddit API
        self.reddit_url = "https://www.reddit.com"
        
        # Historical mention averages for spike detection
        self._mention_history = {}  # symbol -> list of recent mention counts
        
        # Sentiment keywords
        self.bullish_keywords = [
            'moon', 'bullish', 'pump', 'buy', 'long', 'hodl', 'breakout',
            'ath', 'rally', 'surge', 'rocket', '🚀', '📈', 'bullrun',
            'accumulate', 'undervalued', 'gem'
        ]
        
        self.bearish_keywords = [
            'dump', 'bearish', 'sell', 'short', 'crash', 'scam', 'rug',
            'dead', 'rekt', 'overvalued', 'bubble', '📉', 'capitulation',
            'ponzi', 'avoid'
        ]
    
    def get_reddit_sentiment(self, symbol: str, subreddits: list = None) -> dict:
        """
        Get sentiment from Reddit crypto subreddits.
        """
        subreddits = subreddits or ['cryptocurrency', 'bitcoin', 'ethtrader', 'altcoin']
        
        mentions = []
        
        for sub in subreddits:
            try:
                # Use Reddit's JSON API (no auth needed for public)
                url = f"{self.reddit_url}/r/{sub}/search.json"
                params = {
                    'q': symbol.split('/')[0],
                    'sort': 'new',
                    'limit': 25,
                    't': 'day'
                }
                headers = {'User-Agent': 'CryptoBot/1.0'}
                
                response = requests.get(url, params=params, headers=headers, timeout=5)
                data = response.json()
                
                if 'data' in data and 'children' in data['data']:
                    for post in data['data']['children']:
                        post_data = post['data']
                        mentions.append({
                            'title': post_data.get('title', ''),
                            'score': post_data.get('score', 0),
                            'comments': post_data.get('num_comments', 0),
                            'subreddit': sub,
                            'created': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat()
                        })
            except Exception as e:
                continue
        
        return self._analyze_mentions(mentions)
    
    def _analyze_mentions(self, mentions: list) -> dict:
        """
        Analyze sentiment from mentions.
        """
        if not mentions:
            return {'score': 0, 'sentiment': 'NEUTRAL', 'mentions': 0}
        
        bullish_count = 0
        bearish_count = 0
        total_engagement = 0
        
        for mention in mentions:
            text = mention.get('title', '').lower()
            engagement = mention.get('score', 0) + mention.get('comments', 0)
            total_engagement += engagement
            
            # Count keywords
            for kw in self.bullish_keywords:
                if kw in text:
                    bullish_count += 1 + (engagement * 0.1)
                    break
            
            for kw in self.bearish_keywords:
                if kw in text:
                    bearish_count += 1 + (engagement * 0.1)
                    break
        
        # Calculate score (-1 to 1)
        total = bullish_count + bearish_count
        if total > 0:
            score = (bullish_count - bearish_count) / total
        else:
            score = 0
        
        if score > 0.3:
            sentiment = 'BULLISH'
        elif score < -0.3:
            sentiment = 'BEARISH'
        else:
            sentiment = 'NEUTRAL'
        
        return {
            'score': round(score, 3),
            'sentiment': sentiment,
            'mentions': len(mentions),
            'bullish_signals': int(bullish_count),
            'bearish_signals': int(bearish_count),
            'total_engagement': int(total_engagement)
        }
    
    def get_trending_coins(self) -> list:
        """
        Get trending coins from social media.
        """
        try:
            # Use CoinGecko trending (free)
            url = "https://api.coingecko.com/api/v3/search/trending"
            response = requests.get(url, timeout=5)
            data = response.json()
            
            trending = []
            for item in data.get('coins', [])[:10]:
                coin = item.get('item', {})
                trending.append({
                    'name': coin.get('name'),
                    'symbol': coin.get('symbol'),
                    'market_cap_rank': coin.get('market_cap_rank'),
                    'score': coin.get('score')
                })
            
            return trending
            
        except Exception as e:
            print(f"[SOCIAL] Error getting trending: {e}")
            return []
    
    def get_fear_greed_index(self) -> dict:
        """
        Get Crypto Fear & Greed Index.
        """
        try:
            url = "https://api.alternative.me/fng/?limit=1"
            response = requests.get(url, timeout=5)
            data = response.json()
            
            if 'data' in data and len(data['data']) > 0:
                fng = data['data'][0]
                value = int(fng['value'])
                
                return {
                    'value': value,
                    'classification': fng['value_classification'],
                    'timestamp': fng['timestamp'],
                    'signal': 'BUY' if value < 25 else 'SELL' if value > 75 else 'NEUTRAL'
                }
            
            return {'value': 50, 'classification': 'Neutral', 'signal': 'NEUTRAL'}
            
        except Exception as e:
            print(f"[SOCIAL] Error getting F&G: {e}")
            return {'value': 50, 'classification': 'Neutral', 'signal': 'NEUTRAL'}
    
    def get_social_score(self, symbol: str) -> dict:
        """
        Get comprehensive social sentiment score.
        """
        # Get Reddit sentiment
        reddit = self.get_reddit_sentiment(symbol)
        
        # Get Fear & Greed
        fng = self.get_fear_greed_index()
        
        # Combined score
        combined_score = (reddit['score'] * 0.6) + ((fng['value'] - 50) / 100 * 0.4)
        
        if combined_score > 0.2:
            overall = 'BULLISH'
        elif combined_score < -0.2:
            overall = 'BEARISH'
        else:
            overall = 'NEUTRAL'
        
        return {
            'overall_sentiment': overall,
            'combined_score': round(combined_score, 3),
            'reddit': reddit,
            'fear_greed': fng,
            'timestamp': datetime.now().isoformat()
        }
    
    def detect_viral_pump(self, symbol: str) -> dict:
        """
        Detect if a coin is being pumped on social media.
        Uses spike detection: compares current activity against historical average.
        
        Warning: Viral pumps often lead to dumps!
        """
        reddit = self.get_reddit_sentiment(symbol)
        trending = self.get_trending_coins()
        
        is_viral = False
        warnings = []
        
        # Track mention history for spike detection
        symbol_base = symbol.split('/')[0].lower()
        if symbol_base not in self._mention_history:
            self._mention_history[symbol_base] = []
        history = self._mention_history[symbol_base]
        current_mentions = reddit['mentions']
        
        # Calculate historical average (keep last 20 readings)
        avg_mentions = sum(history) / len(history) if history else current_mentions
        history.append(current_mentions)
        if len(history) > 20:
            history.pop(0)
        
        # Spike ratio: how much higher is current vs average
        spike_ratio = current_mentions / avg_mentions if avg_mentions > 0 else 1.0
        
        # Check if trending on CoinGecko
        for coin in trending:
            if coin['symbol'].lower() == symbol_base:
                is_viral = True
                warnings.append(f"Coin is trending on CoinGecko (rank #{coin['score']})")
        
        # Check Reddit activity — raised thresholds + spike detection
        # Only flag if mentions > 50 AND there's a 3x spike vs historical average
        if reddit['mentions'] > 50 and reddit['sentiment'] == 'BULLISH' and spike_ratio > 3.0:
            is_viral = True
            warnings.append(f"Reddit activity spike: {reddit['mentions']} mentions ({spike_ratio:.1f}x above average)")
        
        # Only flag excessive bullish if truly extreme (>30 signals) AND spiking
        if reddit['bullish_signals'] > 30 and spike_ratio > 2.0:
            warnings.append(f"Excessive bullish sentiment: {reddit['bullish_signals']} signals ({spike_ratio:.1f}x spike)")
        
        return {
            'is_viral': is_viral,
            'warnings': warnings,
            'recommendation': 'CAUTION' if is_viral else 'NORMAL',
            'spike_ratio': round(spike_ratio, 2),
            'avg_mentions': round(avg_mentions, 1),
            'details': reddit
        }
    
    def should_trade(self, symbol: str, side: str) -> dict:
        """
        Check if social sentiment supports the trade.
        """
        social = self.get_social_score(symbol)
        viral = self.detect_viral_pump(symbol)
        
        aligned = True
        reason = ""
        
        if side == 'BUY':
            # Avoid buying viral coins (pump risk)
            if viral['is_viral']:
                aligned = False
                reason = f"Viral pump detected - high dump risk"
            # Avoid buying in extreme greed
            elif social['fear_greed']['value'] > 80:
                aligned = False
                reason = f"Extreme greed ({social['fear_greed']['value']}) - market overheated"
            elif social['overall_sentiment'] == 'BEARISH':
                aligned = False
                reason = "Bearish social sentiment"
        
        return {
            'aligned': aligned,
            'reason': reason,
            'social': social,
            'viral_check': viral
        }
