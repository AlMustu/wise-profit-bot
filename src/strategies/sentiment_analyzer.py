import requests
import logging
import feedparser
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from src.config import CRYPTOPANIC_API_KEY

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """
    Fetches news sentiment from CryptoPanic API.
    """
    def __init__(self, api_key=CRYPTOPANIC_API_KEY, plan=None):
        from src.config import CRYPTOPANIC_PLAN
        self.api_key = api_key
        self.plan = plan or CRYPTOPANIC_PLAN
        self.base_url = f"https://cryptopanic.com/api/{self.plan}/v2/posts/"
        self.cache = {} # {symbol: {'score': 0.5, 'time': timestamp}}
        self.cache_duration = 900 # 15 minutes
        self.vader = SentimentIntensityAnalyzer()
        self.rss_feeds = [
            "https://cointelegraph.com/rss",
            "https://www.newsbtc.com/feed/",
            "https://cryptoslate.com/feed/"
        ]

    def get_sentiment(self, symbol):
        """
        Fetches sentiment for a specific symbol (e.g., BTC).
        Returns a score from -1 (Extremely Bearish) to 1 (Extremely Bullish).
        """
        if not self.api_key:
            logger.warning("CryptoPanic API Key missing. Sentiment analysis disabled.")
            return 0 # Neutral

        # Strip /USDT from symbol for news search
        currency = symbol.split('/')[0]
        
        # Check Cache
        import time
        now = time.time()
        if symbol in self.cache:
            time_diff = now - self.cache[symbol]['time']
            if time_diff < self.cache_duration:
                # logger.debug(f"Returning cached sentiment for {symbol}")
                return self.cache[symbol]['score']

        params = {
            'auth_token': self.api_key,
            'currencies': currency,
            'filter': 'hot', # Fetch trending news
            'kind': 'news',
            'public': 'true'
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            
            # Special handling for 429 or 403 (Limit reached)
            if response.status_code in [429, 403]:
                logger.warning(f"CryptoPanic Limit hit for {symbol}. Falling back to RSS + Local AI.")
                return self.get_rss_sentiment(currency, symbol)

            response.raise_for_status()
            data = response.json()
            
            results = data.get('results', [])
            if not results:
                return 0

            # Calculate Aggregate Sentiment
            # CryptoPanic news items have 'votes' which indicate sentiment
            total_score = 0
            count = 0
            
            for item in results:
                votes = item.get('votes', {})
                bullish = votes.get('bullish', 0)
                bearish = votes.get('bearish', 0)
                panic = votes.get('panic', 0)
                toxic = votes.get('toxic', 0)
                
                # Weighting: Panic and Toxic are strongly bearish
                item_score = bullish - (bearish + (panic * 2) + (toxic * 1.5))
                total_score += item_score
                count += 1
                
                if count >= 10: # Look at top 10 recent hot news
                    break
            
            # Normalize to -1 to 1 range (roughly)
            # This is a heuristic, real sentiment engines are more complex
            normalized_score = total_score / (count * 5) # Assuming max votes per item is 5
            final_score = max(-1, min(1, normalized_score))
            
            # Save to Cache
            self.cache[symbol] = {'score': final_score, 'time': now}
            
            return final_score

        except Exception as e:
            logger.error(f"Error fetching sentiment for {symbol}: {e}. Trying RSS fallback.")
            return self.get_rss_sentiment(currency, symbol)

    def get_rss_sentiment(self, currency, symbol):
        """
        Fallback: Fetches news from RSS feeds and scores them locally.
        No limits, no cost.
        """
        import time
        now = time.time()
        
        all_titles = []
        for url in self.rss_feeds:
            try:
                feed = feedparser.parse(url)
                # Filter titles containing our currency
                titles = [e.title for e in feed.entries if currency.lower() in e.title.lower()]
                all_titles.extend(titles[:5]) # Top 5 relevant per feed
            except: continue
        
        if not all_titles:
            # If no coin-specific news, get general market sentiment from top headlines
            for url in self.rss_feeds:
                try:
                    feed = feedparser.parse(url)
                    all_titles.extend([e.title for e in feed.entries[:5]])
                except: continue

        if not all_titles:
            return 0

        # Score local sentiment using VADER
        scores = []
        for title in all_titles:
            vs = self.vader.polarity_scores(title)
            scores.append(vs['compound'])
        
        avg_score = sum(scores) / len(scores) if scores else 0
        
        # Cache the result
        self.cache[symbol] = {'score': avg_score, 'time': now}
        return avg_score

