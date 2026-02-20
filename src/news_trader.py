"""
News Trading Engine
Auto-trade on breaking news and events.
"""
import requests
import re
from datetime import datetime, timedelta
from typing import List


class NewsTrader:
    """
    Automated news-based trading.
    Features:
    - Breaking news detection
    - Keyword triggers
    - Sentiment-based execution
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # News sources
        self.sources = [
            'https://cryptopanic.com/api/v1/posts/',
            'https://min-api.cryptocompare.com/data/v2/news/'
        ]
        
        # Bullish keywords
        self.bullish_triggers = [
            'etf approved', 'etf approval', 'partnership', 'adoption',
            'bullish', 'all-time high', 'ath', 'breakout', 'institutional',
            'halving', 'upgrade', 'launch', 'integration', 'listing'
        ]
        
        # Bearish keywords
        self.bearish_triggers = [
            'hack', 'exploit', 'scam', 'rug', 'crash', 'dump',
            'sec', 'lawsuit', 'ban', 'regulation', 'delist',
            'bankruptcy', 'insolvent', 'fraud'
        ]
        
        # Settings
        self.trade_size_usd = 100
        self.cooldown_minutes = 30
        self.last_trade_time = {}
        
        # Trade history
        self.news_trades: List[dict] = []
    
    def fetch_news(self, limit: int = 20) -> List[dict]:
        """
        Fetch latest crypto news.
        """
        news = []
        
        # CryptoCompare
        try:
            response = requests.get(
                'https://min-api.cryptocompare.com/data/v2/news/',
                params={'lang': 'EN'},
                timeout=10
            )
            data = response.json()
            
            for item in data.get('Data', [])[:limit]:
                news.append({
                    'title': item.get('title'),
                    'source': item.get('source'),
                    'url': item.get('url'),
                    'time': datetime.fromtimestamp(item.get('published_on', 0)).isoformat(),
                    'categories': item.get('categories', '').split('|')
                })
        except:
            pass
        
        return news
    
    def analyze_news(self, title: str) -> dict:
        """
        Analyze news headline for trading signal.
        """
        title_lower = title.lower()
        
        # Check bullish triggers
        bullish_count = sum(1 for t in self.bullish_triggers if t in title_lower)
        bearish_count = sum(1 for t in self.bearish_triggers if t in title_lower)
        
        # Extract mentioned coins
        coins = self._extract_coins(title)
        
        if bullish_count > bearish_count:
            signal = 'BUY'
            confidence = min(bullish_count / 3, 1.0)
        elif bearish_count > bullish_count:
            signal = 'SELL'
            confidence = min(bearish_count / 3, 1.0)
        else:
            signal = 'NEUTRAL'
            confidence = 0
        
        return {
            'title': title,
            'signal': signal,
            'confidence': round(confidence, 2),
            'bullish_triggers': bullish_count,
            'bearish_triggers': bearish_count,
            'coins': coins
        }
    
    def _extract_coins(self, text: str) -> List[str]:
        """
        Extract coin symbols from text.
        """
        # Common coin patterns
        pattern = r'\b(BTC|ETH|SOL|XRP|ADA|DOT|DOGE|SHIB|AVAX|LINK|MATIC|UNI)\b'
        matches = re.findall(pattern, text.upper())
        return list(set(matches))
    
    def scan_and_trade(self) -> List[dict]:
        """
        Scan news and execute trades.
        """
        news = self.fetch_news()
        trades = []
        
        for item in news:
            # Skip old news (> 30 min)
            try:
                news_time = datetime.fromisoformat(item['time'])
                if datetime.now() - news_time > timedelta(minutes=30):
                    continue
            except:
                continue
            
            analysis = self.analyze_news(item['title'])
            
            if analysis['signal'] != 'NEUTRAL' and analysis['confidence'] >= 0.5:
                for coin in analysis['coins']:
                    symbol = f"{coin}/USDT"
                    
                    # Check cooldown
                    if self._check_cooldown(symbol):
                        continue
                    
                    trade = self._execute_trade(symbol, analysis['signal'], item['title'])
                    if trade:
                        trades.append(trade)
        
        return trades
    
    def _check_cooldown(self, symbol: str) -> bool:
        """
        Check if symbol is in cooldown.
        """
        last_time = self.last_trade_time.get(symbol)
        if last_time:
            if datetime.now() - last_time < timedelta(minutes=self.cooldown_minutes):
                return True
        return False
    
    def _execute_trade(self, symbol: str, signal: str, news_title: str) -> dict:
        """
        Execute trade based on news.
        """
        try:
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            price = ticker['last']
            amount = self.trade_size_usd / price
            
            side = 'buy' if signal == 'BUY' else 'sell'
            
            order = self.exchange.exchange.create_market_order(symbol, side, amount)
            
            trade = {
                'symbol': symbol,
                'side': signal,
                'amount': amount,
                'price': price,
                'news': news_title[:100],
                'time': datetime.now().isoformat(),
                'order_id': order.get('id')
            }
            
            self.news_trades.append(trade)
            self.last_trade_time[symbol] = datetime.now()
            
            return trade
            
        except Exception as e:
            return {'error': str(e), 'symbol': symbol}
    
    def add_custom_trigger(self, keyword: str, is_bullish: bool):
        """
        Add custom keyword trigger.
        """
        if is_bullish:
            self.bullish_triggers.append(keyword.lower())
        else:
            self.bearish_triggers.append(keyword.lower())
    
    def get_trade_history(self) -> List[dict]:
        """
        Get news trade history.
        """
        return self.news_trades[-50:]
    
    def get_stats(self) -> dict:
        """
        Get trading statistics.
        """
        if not self.news_trades:
            return {'total_trades': 0}
        
        return {
            'total_trades': len(self.news_trades),
            'buy_trades': sum(1 for t in self.news_trades if t.get('side') == 'BUY'),
            'sell_trades': sum(1 for t in self.news_trades if t.get('side') == 'SELL'),
            'last_trade': self.news_trades[-1] if self.news_trades else None
        }
