"""
Breaking News & Sentiment Aggregator
Fetches crypto news from direct RSS feeds (100% free, no API limits)
and scores them using basic keyword sentiment analysis.
"""
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime
import time
import logging
from typing import List, Dict

class NewsAggregator:
    """
    Tier 4 Module: Breaking News Aggregator
    Scrapes RSS feeds from Cointelegraph, CoinDesk, Decrypt, etc.
    """
    
    def __init__(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("NewsAggregator")
        
        # Free RSS Feeds
        self.feeds = {
            'Cointelegraph': 'https://cointelegraph.com/rss',
            'CoinDesk': 'https://www.coindesk.com/arc/outboundfeeds/rss/',
            'Bitcoin.com': 'https://news.bitcoin.com/feed/',
            'Decrypt': 'https://decrypt.co/feed',
            'Yahoo Finance': 'https://finance.yahoo.com/news/rssindex',
            'Investing Crypto': 'https://www.investing.com/rss/news_301.rss'
        }
        
        # Simple keywords for initial scoring (before NLP)
        self.bullish_keywords = ['surge', 'soar', 'bull', 'buy', 'adoption', 'approve', 'partnership', 'launch', 'integration', 'upgrade', 'breakout', 'ath', 'high']
        self.bearish_keywords = ['crash', 'plunge', 'bear', 'sell', 'ban', 'hack', 'scam', 'reject', 'delay', 'lawsuit', 'sec', 'probe', 'low']
        
        self.cached_news = []
        self.last_fetch = 0
        self.cache_ttl = 300  # 5 minutes
        
    def fetch_news(self, limit_per_feed: int = 5) -> List[Dict]:
        """
        Fetches the latest news across all feeds.
        Returns cached data if within TTL.
        """
        if time.time() - self.last_fetch < self.cache_ttl and self.cached_news:
            return self.cached_news
            
        all_articles = []
        
        for source, url in self.feeds.items():
            try:
                feed = feedparser.parse(url)
                if not feed.entries:
                    self.logger.warning(f"No entries found for {source}")
                    continue
                    
                for entry in feed.entries[:limit_per_feed]:
                    # Some feeds use 'summary', some use 'description'
                    summary_html = entry.get('summary', '') or entry.get('description', '')
                    # Clean HTML tags using BeautifulSoup
                    clean_summary = BeautifulSoup(summary_html, "html.parser").get_text(separator=' ').strip()
                    if len(clean_summary) > 300:
                        clean_summary = clean_summary[:297] + "..."
                        
                    # Extract Publish Date
                    published = entry.get('published', '') or entry.get('updated', '')
                    
                    title = entry.title
                    
                    # Sentiment Scoring
                    sentiment = self._analyze_sentiment(title + " " + clean_summary)
                    
                    all_articles.append({
                        'id': entry.get('id', entry.link),
                        'title': title,
                        'source': source,
                        'url': entry.link,
                        'published_at': published,
                        'summary': clean_summary,
                        'sentiment': sentiment['label'],
                        'sentiment_score': sentiment['score']
                    })
            except Exception as e:
                self.logger.error(f"Failed to fetch {source}: {e}")
                
        # Sort by most recent (assuming published_at is string sortable, roughly)
        # For actual production, parse the datetime object
        try:
             # Sort by feedparser's parsed struct_time if available
             all_articles.sort(key=lambda x: feedparser._parse_date(x['published_at']) or time.localtime(), reverse=True)
        except Exception:
             pass # Fallback if parsing fails
             
        self.cached_news = all_articles
        self.last_fetch = time.time()
        
        return all_articles
        
    def _analyze_sentiment(self, text: str) -> Dict:
        """
        Very fast, free keyword-based sentiment analysis.
        Returns score from -1.0 to 1.0.
        """
        text = text.lower()
        bull_score = sum(1 for word in self.bullish_keywords if word in text)
        bear_score = sum(1 for word in self.bearish_keywords if word in text)
        
        total = bull_score + bear_score
        
        if total == 0:
            return {'label': 'NEUTRAL', 'score': 0.0}
            
        score = (bull_score - bear_score) / total
        
        if score > 0.3:
            label = 'BULLISH'
        elif score < -0.3:
            label = 'BEARISH'
        else:
            label = 'NEUTRAL'
            
        return {'label': label, 'score': round(score, 2)}
        
    def get_latest_breaking(self) -> Dict:
        """
        Returns the single most important recent article.
        """
        news = self.fetch_news(limit_per_feed=3)
        if not news:
             return {}
             
        # Find the one with highest absolute sentiment magnitude
        return max(news, key=lambda x: abs(x['sentiment_score']))

if __name__ == "__main__":
    agg = NewsAggregator()
    print("Fetching live crypto news...")
    news = agg.fetch_news(limit_per_feed=2)
    for n in news:
        print(f"[{n['source']}] {n['title']} => {n['sentiment']} ({n['sentiment_score']})")
