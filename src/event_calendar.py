"""
News Event Calendar
Auto-pauses trading before major events that cause high volatility.
"""
import requests
from datetime import datetime, timedelta


class EventCalendar:
    """
    Tracks economic and crypto events that may cause volatility.
    """
    
    def __init__(self):
        # Major events that cause crypto volatility
        self.high_impact_events = [
            'FOMC',
            'Fed Rate Decision',
            'CPI',
            'Non-Farm Payroll',
            'NFP',
            'PPI',
            'GDP',
            'Unemployment Rate'
        ]
        
        # Crypto-specific events
        self.crypto_events = [
            'Bitcoin Halving',
            'ETH Upgrade',
            'Binance Listing',
            'Coinbase Listing',
            'Token Unlock',
            'Airdrop'
        ]
        
        # Trading pause config
        self.pause_before_hours = 2  # Pause 2 hours before event
        self.pause_after_hours = 1   # Resume 1 hour after
    
    def get_economic_calendar(self) -> list:
        """
        Get upcoming economic events.
        Uses free API from TradingEconomics or similar.
        """
        try:
            # Using free calendar API
            url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
            response = requests.get(url, timeout=5)
            data = response.json()
            
            events = []
            for event in data:
                impact = event.get('impact', '').lower()
                if impact in ['high', 'medium']:
                    events.append({
                        'title': event.get('title', ''),
                        'country': event.get('country', ''),
                        'date': event.get('date', ''),
                        'time': event.get('time', ''),
                        'impact': impact,
                        'forecast': event.get('forecast', ''),
                        'previous': event.get('previous', '')
                    })
            
            return events
            
        except Exception as e:
            print(f"[CALENDAR] Error: {e}")
            return []
    
    def get_crypto_events(self) -> list:
        """
        Get upcoming crypto-specific events.
        """
        try:
            # CoinMarketCal API (free tier)
            url = "https://developers.coinmarketcal.com/v1/events"
            
            # For now, return known major events
            # In production, integrate with actual API
            return [
                {
                    'title': 'BTC Halving',
                    'date': '2028-04-01',
                    'impact': 'high',
                    'coins': ['BTC']
                }
            ]
            
        except Exception as e:
            return []
    
    def get_upcoming_events(self, hours: int = 24) -> list:
        """
        Get all events in the next N hours.
        """
        economic = self.get_economic_calendar()
        crypto = self.get_crypto_events()
        
        upcoming = []
        now = datetime.now()
        cutoff = now + timedelta(hours=hours)
        
        for event in economic:
            try:
                event_date = event.get('date', '')
                event_time = event.get('time', '12:00')
                
                if event_date and 'All Day' not in event_time:
                    dt = datetime.strptime(f"{event_date} {event_time}", "%Y-%m-%d %H:%M")
                    if now <= dt <= cutoff:
                        event['datetime'] = dt.isoformat()
                        event['hours_until'] = (dt - now).total_seconds() / 3600
                        upcoming.append(event)
            except:
                continue
        
        # Sort by time
        upcoming.sort(key=lambda x: x.get('hours_until', 999))
        
        return upcoming
    
    def should_pause_trading(self) -> dict:
        """
        Check if trading should be paused due to upcoming event.
        """
        upcoming = self.get_upcoming_events(hours=self.pause_before_hours)
        
        if not upcoming:
            return {
                'pause': False,
                'reason': None,
                'resume_in_hours': 0
            }
        
        # Check for high-impact events
        for event in upcoming:
            if event.get('impact') == 'high':
                # Check if any high-impact keyword matches
                title = event.get('title', '').upper()
                for keyword in self.high_impact_events:
                    if keyword.upper() in title:
                        return {
                            'pause': True,
                            'reason': f"High-impact event: {event['title']}",
                            'event': event,
                            'hours_until': event.get('hours_until', 0),
                            'resume_in_hours': event.get('hours_until', 0) + self.pause_after_hours
                        }
        
        return {
            'pause': False,
            'reason': None,
            'upcoming_events': upcoming
        }
    
    def get_trading_windows(self) -> dict:
        """
        Get safe trading windows for the next 24 hours.
        """
        events = self.get_upcoming_events(24)
        
        if not events:
            return {
                'safe_to_trade': True,
                'next_event': None,
                'blackout_periods': []
            }
        
        blackouts = []
        for event in events:
            if event.get('impact') == 'high':
                hours_until = event.get('hours_until', 0)
                blackouts.append({
                    'event': event['title'],
                    'start_in_hours': max(0, hours_until - self.pause_before_hours),
                    'end_in_hours': hours_until + self.pause_after_hours
                })
        
        return {
            'safe_to_trade': len(blackouts) == 0,
            'next_event': events[0] if events else None,
            'blackout_periods': blackouts
        }
    
    def get_volatility_forecast(self) -> dict:
        """
        Forecast expected volatility based on events.
        """
        events = self.get_upcoming_events(48)
        
        high_impact_count = sum(1 for e in events if e.get('impact') == 'high')
        medium_impact_count = sum(1 for e in events if e.get('impact') == 'medium')
        
        if high_impact_count >= 2:
            level = 'EXTREME'
            recommendation = 'Reduce position sizes'
        elif high_impact_count == 1:
            level = 'HIGH'
            recommendation = 'Trade with caution'
        elif medium_impact_count >= 3:
            level = 'MODERATE'
            recommendation = 'Normal trading'
        else:
            level = 'LOW'
            recommendation = 'Safe to trade'
        
        return {
            'volatility_level': level,
            'high_impact_events': high_impact_count,
            'medium_impact_events': medium_impact_count,
            'recommendation': recommendation,
            'events': events
        }
