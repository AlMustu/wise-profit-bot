"""
YouTube/TikTok Sentiment Analysis
Trade based on crypto influencer content.
"""
import requests
import re
from datetime import datetime, timedelta
from typing import List


class InfluencerSentiment:
    """
    Analyze crypto influencer sentiment from social media.
    Features:
    - YouTube video analysis
    - TikTok trend detection
    - Influencer tracking
    """
    
    def __init__(self, youtube_api_key: str = None):
        self.youtube_api_key = youtube_api_key
        self.youtube_url = "https://www.googleapis.com/youtube/v3"
        
        # Tracked influencers
        self.influencers = [
            {'name': 'Coin Bureau', 'channel_id': 'UCqK_GSMbpiV8spgD3ZGloSw'},
            {'name': 'Benjamin Cowen', 'channel_id': 'UCRvqjQPSeaWn-uEx-w0XOIg'},
            {'name': 'Altcoin Daily', 'channel_id': 'UCbLhGKVY-bJPcawebgtNfbw'}
        ]
        
        # Bullish/bearish keywords
        self.bullish_words = [
            'bullish', 'moon', 'pump', 'breakout', 'buy', 'accumulate',
            'undervalued', '100x', 'gem', 'rocket', 'all time high'
        ]
        
        self.bearish_words = [
            'bearish', 'crash', 'dump', 'sell', 'avoid', 'scam',
            'overvalued', 'dead', 'rug', 'warning', 'collapse'
        ]
        
        # Detected signals
        self.signals: List[dict] = []
    
    def search_youtube(self, query: str, max_results: int = 10) -> List[dict]:
        """
        Search YouTube for crypto content.
        """
        if not self.youtube_api_key:
            return [{'error': 'YouTube API key required'}]
        
        try:
            params = {
                'part': 'snippet',
                'q': f"{query} crypto",
                'type': 'video',
                'order': 'date',
                'maxResults': max_results,
                'key': self.youtube_api_key
            }
            
            response = requests.get(f"{self.youtube_url}/search", params=params, timeout=10)
            data = response.json()
            
            videos = []
            for item in data.get('items', []):
                snippet = item.get('snippet', {})
                videos.append({
                    'title': snippet.get('title'),
                    'channel': snippet.get('channelTitle'),
                    'published': snippet.get('publishedAt'),
                    'video_id': item.get('id', {}).get('videoId'),
                    'sentiment': self._analyze_title(snippet.get('title', ''))
                })
            
            return videos
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def _analyze_title(self, title: str) -> dict:
        """
        Analyze video title for sentiment.
        """
        title_lower = title.lower()
        
        bullish = sum(1 for w in self.bullish_words if w in title_lower)
        bearish = sum(1 for w in self.bearish_words if w in title_lower)
        
        # Extract mentioned coins
        coins = self._extract_coins(title)
        
        if bullish > bearish:
            sentiment = 'BULLISH'
            score = min(bullish / 3, 1.0)
        elif bearish > bullish:
            sentiment = 'BEARISH'
            score = min(bearish / 3, 1.0)
        else:
            sentiment = 'NEUTRAL'
            score = 0
        
        return {
            'sentiment': sentiment,
            'score': round(score, 2),
            'coins': coins
        }
    
    def _extract_coins(self, text: str) -> List[str]:
        """
        Extract coin symbols from text.
        """
        pattern = r'\b(BTC|ETH|SOL|XRP|ADA|DOT|DOGE|SHIB|AVAX|LINK|MATIC|BNB)\b'
        return list(set(re.findall(pattern, text.upper())))
    
    def get_influencer_videos(self, channel_id: str, max_results: int = 5) -> List[dict]:
        """
        Get recent videos from an influencer.
        """
        if not self.youtube_api_key:
            return []
        
        try:
            params = {
                'part': 'snippet',
                'channelId': channel_id,
                'order': 'date',
                'type': 'video',
                'maxResults': max_results,
                'key': self.youtube_api_key
            }
            
            response = requests.get(f"{self.youtube_url}/search", params=params, timeout=10)
            data = response.json()
            
            videos = []
            for item in data.get('items', []):
                snippet = item.get('snippet', {})
                videos.append({
                    'title': snippet.get('title'),
                    'published': snippet.get('publishedAt'),
                    'sentiment': self._analyze_title(snippet.get('title', ''))
                })
            
            return videos
            
        except:
            return []
    
    def scan_all_influencers(self) -> dict:
        """
        Scan all tracked influencers for signals.
        """
        results = {
            'bullish_count': 0,
            'bearish_count': 0,
            'coins_mentioned': {},
            'influencers': []
        }
        
        for influencer in self.influencers:
            videos = self.get_influencer_videos(influencer['channel_id'])
            
            for video in videos:
                sentiment = video.get('sentiment', {})
                
                if sentiment.get('sentiment') == 'BULLISH':
                    results['bullish_count'] += 1
                elif sentiment.get('sentiment') == 'BEARISH':
                    results['bearish_count'] += 1
                
                for coin in sentiment.get('coins', []):
                    results['coins_mentioned'][coin] = results['coins_mentioned'].get(coin, 0) + 1
            
            results['influencers'].append({
                'name': influencer['name'],
                'videos_analyzed': len(videos)
            })
        
        # Overall sentiment
        if results['bullish_count'] > results['bearish_count'] * 1.5:
            results['overall'] = 'BULLISH'
        elif results['bearish_count'] > results['bullish_count'] * 1.5:
            results['overall'] = 'BEARISH'
        else:
            results['overall'] = 'MIXED'
        
        return results
    
    def add_influencer(self, name: str, channel_id: str):
        """
        Add influencer to track.
        """
        self.influencers.append({'name': name, 'channel_id': channel_id})
    
    def get_trending_coins(self) -> List[dict]:
        """
        Get coins trending in influencer content.
        """
        scan = self.scan_all_influencers()
        
        trending = []
        for coin, count in scan.get('coins_mentioned', {}).items():
            trending.append({
                'coin': coin,
                'mentions': count,
                'signal': 'HOT' if count >= 3 else 'WARM' if count >= 2 else 'MENTIONED'
            })
        
        return sorted(trending, key=lambda x: x['mentions'], reverse=True)
    
    def should_trade(self, symbol: str) -> dict:
        """
        Check if influencer sentiment supports trading.
        """
        base = symbol.split('/')[0]
        
        # Search for recent content
        videos = self.search_youtube(base, 5)
        
        if not videos or 'error' in videos[0]:
            return {'signal': 'NEUTRAL', 'reason': 'No data'}
        
        bullish = sum(1 for v in videos if v.get('sentiment', {}).get('sentiment') == 'BULLISH')
        bearish = sum(1 for v in videos if v.get('sentiment', {}).get('sentiment') == 'BEARISH')
        
        if bullish > bearish:
            return {'signal': 'BUY', 'confidence': bullish / len(videos)}
        elif bearish > bullish:
            return {'signal': 'SELL', 'confidence': bearish / len(videos)}
        
        return {'signal': 'NEUTRAL'}
