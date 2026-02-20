"""
Token Unlock Monitor
Track vesting schedules and avoid dumps.
"""
import requests
from datetime import datetime, timedelta
from typing import List


class TokenUnlockMonitor:
    """
    Monitor token unlock schedules and VC wallets.
    Features:
    - Vesting schedule tracking
    - Unlock alerts
    - VC wallet monitoring
    """
    
    def __init__(self):
        # Token unlock data source
        self.api_url = "https://token.unlocks.app/api"
        
        # Known unlock schedules (cached/manual)
        self.unlock_schedules = {}
        
        # VC wallets to track
        self.vc_wallets = {}
        
        # Alert thresholds
        self.large_unlock_pct = 0.02  # 2% of supply = large
        self.alert_days_before = 7
    
    def get_upcoming_unlocks(self, symbol: str = None, days: int = 30) -> List[dict]:
        """
        Get upcoming token unlocks.
        """
        try:
            # Try public API
            response = requests.get(
                f"{self.api_url}/unlocks/upcoming",
                params={'days': days},
                timeout=10
            )
            
            if response.status_code == 200:
                unlocks = response.json()
                
                if symbol:
                    unlocks = [u for u in unlocks if symbol.upper() in u.get('symbol', '').upper()]
                
                return unlocks
            
        except:
            pass
        
        # Return cached/manual data
        return self._get_cached_unlocks(symbol, days)
    
    def _get_cached_unlocks(self, symbol: str = None, days: int = 30) -> List[dict]:
        """
        Get cached/known unlock schedules.
        """
        # Common upcoming unlocks (example data - would be updated regularly)
        known_unlocks = [
            {
                'symbol': 'ARB',
                'name': 'Arbitrum',
                'date': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d'),
                'amount': 92500000,
                'value_usd': 92500000,
                'pct_of_supply': 3.24,
                'type': 'Team & Investor'
            },
            {
                'symbol': 'APT',
                'name': 'Aptos',
                'date': (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d'),
                'amount': 11310000,
                'value_usd': 113100000,
                'pct_of_supply': 2.6,
                'type': 'Foundation & Investor'
            },
            {
                'symbol': 'OP',
                'name': 'Optimism',
                'date': (datetime.now() + timedelta(days=20)).strftime('%Y-%m-%d'),
                'amount': 24160000,
                'value_usd': 48320000,
                'pct_of_supply': 2.3,
                'type': 'Core Contributors'
            }
        ]
        
        if symbol:
            known_unlocks = [u for u in known_unlocks if symbol.upper() in u['symbol'].upper()]
        
        # Filter by days
        cutoff = datetime.now() + timedelta(days=days)
        known_unlocks = [
            u for u in known_unlocks 
            if datetime.strptime(u['date'], '%Y-%m-%d') <= cutoff
        ]
        
        return known_unlocks
    
    def add_unlock_schedule(self, symbol: str, date: str, amount: float,
                           pct_of_supply: float, unlock_type: str):
        """
        Manually add unlock schedule.
        """
        if symbol not in self.unlock_schedules:
            self.unlock_schedules[symbol] = []
        
        self.unlock_schedules[symbol].append({
            'symbol': symbol,
            'date': date,
            'amount': amount,
            'pct_of_supply': pct_of_supply,
            'type': unlock_type
        })
    
    def check_unlock_risk(self, symbol: str) -> dict:
        """
        Check if a token has upcoming unlock risk.
        """
        unlocks = self.get_upcoming_unlocks(symbol, days=self.alert_days_before)
        
        if not unlocks:
            return {
                'symbol': symbol,
                'risk': 'LOW',
                'upcoming_unlocks': 0
            }
        
        total_pct = sum(u.get('pct_of_supply', 0) for u in unlocks)
        
        if total_pct >= self.large_unlock_pct * 2:
            risk = 'HIGH'
        elif total_pct >= self.large_unlock_pct:
            risk = 'MEDIUM'
        else:
            risk = 'LOW'
        
        return {
            'symbol': symbol,
            'risk': risk,
            'upcoming_unlocks': len(unlocks),
            'total_unlock_pct': round(total_pct, 2),
            'next_unlock': unlocks[0] if unlocks else None,
            'recommendation': 'AVOID' if risk == 'HIGH' else 'CAUTION' if risk == 'MEDIUM' else 'OK'
        }
    
    def should_trade(self, symbol: str) -> dict:
        """
        Check if safe to trade based on unlock schedule.
        """
        risk = self.check_unlock_risk(symbol)
        
        if risk['risk'] == 'HIGH':
            return {
                'safe': False,
                'reason': f"Large unlock ({risk['total_unlock_pct']}%) in next {self.alert_days_before} days",
                'details': risk
            }
        
        return {'safe': True, 'risk_level': risk['risk']}
    
    def add_vc_wallet(self, name: str, address: str, tokens: List[str]):
        """
        Add a VC wallet to monitor.
        """
        self.vc_wallets[name] = {
            'name': name,
            'address': address,
            'tokens': tokens,
            'added': datetime.now().isoformat()
        }
    
    def check_vc_activity(self, symbol: str) -> dict:
        """
        Check for recent VC wallet activity (selling).
        """
        # This would integrate with blockchain data
        # Simulated for demonstration
        
        return {
            'symbol': symbol,
            'vc_selling': False,
            'note': 'Integrate with blockchain explorer for real data'
        }
    
    def get_vesting_schedule(self, symbol: str) -> dict:
        """
        Get full vesting schedule for a token.
        """
        try:
            response = requests.get(
                f"{self.api_url}/token/{symbol.lower()}/schedule",
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
                
        except:
            pass
        
        return {
            'symbol': symbol,
            'schedule': 'Not available',
            'tip': 'Check tokenunlocks.app or messari.io for vesting data'
        }
    
    def get_supply_inflation(self, symbol: str) -> dict:
        """
        Calculate upcoming supply inflation.
        """
        unlocks = self.get_upcoming_unlocks(symbol, days=90)
        
        total_new_supply_pct = sum(u.get('pct_of_supply', 0) for u in unlocks)
        
        monthly = [
            sum(u.get('pct_of_supply', 0) for u in unlocks 
                if datetime.strptime(u['date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=30)),
            sum(u.get('pct_of_supply', 0) for u in unlocks 
                if datetime.now() + timedelta(days=30) < datetime.strptime(u['date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=60)),
            sum(u.get('pct_of_supply', 0) for u in unlocks 
                if datetime.now() + timedelta(days=60) < datetime.strptime(u['date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=90))
        ]
        
        return {
            'symbol': symbol,
            'total_90d_inflation': round(total_new_supply_pct, 2),
            'monthly_inflation': [round(m, 2) for m in monthly],
            'risk_assessment': 'HIGH' if total_new_supply_pct > 10 else 'MEDIUM' if total_new_supply_pct > 5 else 'LOW'
        }
    
    def get_all_risky_tokens(self, symbols: List[str]) -> List[dict]:
        """
        Check all symbols for unlock risk.
        """
        risky = []
        
        for symbol in symbols:
            risk = self.check_unlock_risk(symbol)
            if risk['risk'] in ['HIGH', 'MEDIUM']:
                risky.append(risk)
        
        return sorted(risky, key=lambda x: x['total_unlock_pct'], reverse=True)
