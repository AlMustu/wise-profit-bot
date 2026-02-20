"""
Stablecoin Health Monitor
Track stablecoin pegs and trigger emergency actions on de-peg events.
"""
import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class Stablecoin:
    symbol: str
    name: str
    peg_target: float
    backing_type: str  # 'fiat', 'crypto', 'algorithmic'
    market_cap: float
    is_major: bool


class StablecoinHealth:
    """
    Monitors stablecoin health and de-peg risks.
    Features:
    - Real-time peg monitoring
    - Historical de-peg detection
    - Risk scoring per stablecoin
    - Emergency exit triggers
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Tracked stablecoins
        self.stablecoins = {
            'USDT': Stablecoin('USDT', 'Tether', 1.0, 'fiat', 90_000_000_000, True),
            'USDC': Stablecoin('USDC', 'Circle', 1.0, 'fiat', 30_000_000_000, True),
            'DAI': Stablecoin('DAI', 'MakerDAO', 1.0, 'crypto', 5_000_000_000, True),
            'BUSD': Stablecoin('BUSD', 'Binance USD', 1.0, 'fiat', 3_000_000_000, False),
            'TUSD': Stablecoin('TUSD', 'TrueUSD', 1.0, 'fiat', 2_000_000_000, False),
            'FRAX': Stablecoin('FRAX', 'Frax', 1.0, 'algorithmic', 1_000_000_000, False),
            'LUSD': Stablecoin('LUSD', 'Liquity', 1.0, 'crypto', 500_000_000, False),
        }
        
        # De-peg thresholds
        self.warning_threshold = 0.005   # 0.5% from peg
        self.critical_threshold = 0.02   # 2% from peg
        self.emergency_threshold = 0.05  # 5% from peg
        
        # Historical de-peg events
        self.depeg_history: List[Dict] = []
        
        # Current prices cache
        self.prices: Dict[str, float] = {}
        self.last_update: Optional[datetime] = None
    
    def fetch_prices(self) -> Dict[str, float]:
        """
        Fetch current stablecoin prices.
        """
        prices = {}
        
        try:
            # CoinGecko API for stablecoin prices
            response = requests.get(
                'https://api.coingecko.com/api/v3/simple/price',
                params={
                    'ids': 'tether,usd-coin,dai,binance-usd,true-usd,frax,liquity-usd',
                    'vs_currencies': 'usd'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                mapping = {
                    'tether': 'USDT',
                    'usd-coin': 'USDC',
                    'dai': 'DAI',
                    'binance-usd': 'BUSD',
                    'true-usd': 'TUSD',
                    'frax': 'FRAX',
                    'liquity-usd': 'LUSD'
                }
                
                for gecko_id, symbol in mapping.items():
                    if gecko_id in data:
                        prices[symbol] = data[gecko_id].get('usd', 1.0)
            
            self.prices = prices
            self.last_update = datetime.now()
            
        except Exception as e:
            print(f"[STABLECOIN] Error fetching prices: {e}")
            # Return fallback (assume all at peg)
            prices = {s: 1.0 for s in self.stablecoins.keys()}
        
        return prices
    
    def check_peg(self, symbol: str) -> Dict:
        """
        Check peg status for a specific stablecoin.
        """
        if symbol not in self.stablecoins:
            return {'error': f'Unknown stablecoin: {symbol}'}
        
        stablecoin = self.stablecoins[symbol]
        
        # Ensure we have recent prices
        if not self.prices or not self.last_update or \
           datetime.now() - self.last_update > timedelta(minutes=5):
            self.fetch_prices()
        
        price = self.prices.get(symbol, 1.0)
        deviation = abs(price - stablecoin.peg_target)
        deviation_pct = (deviation / stablecoin.peg_target) * 100
        
        # Classify status
        if deviation >= self.emergency_threshold:
            status = 'EMERGENCY'
            action = 'EXIT_IMMEDIATELY'
        elif deviation >= self.critical_threshold:
            status = 'CRITICAL'
            action = 'EXIT_TO_SAFER_STABLE'
        elif deviation >= self.warning_threshold:
            status = 'WARNING'
            action = 'MONITOR_CLOSELY'
        else:
            status = 'HEALTHY'
            action = 'NORMAL'
        
        # Log significant de-pegs
        if status in ['CRITICAL', 'EMERGENCY']:
            self._log_depeg(symbol, price, deviation_pct)
        
        return {
            'symbol': symbol,
            'name': stablecoin.name,
            'current_price': price,
            'peg_target': stablecoin.peg_target,
            'deviation': round(deviation, 4),
            'deviation_pct': round(deviation_pct, 2),
            'status': status,
            'action': action,
            'backing_type': stablecoin.backing_type,
            'is_major': stablecoin.is_major,
            'timestamp': datetime.now().isoformat()
        }
    
    def _log_depeg(self, symbol: str, price: float, deviation_pct: float):
        """
        Log a de-peg event.
        """
        event = {
            'symbol': symbol,
            'price': price,
            'deviation_pct': deviation_pct,
            'timestamp': datetime.now().isoformat()
        }
        
        self.depeg_history.append(event)
        print(f"[STABLECOIN] DE-PEG ALERT: {symbol} at ${price:.4f} ({deviation_pct:.2f}% off)")
    
    def check_all(self) -> Dict:
        """
        Check peg status for all tracked stablecoins.
        """
        self.fetch_prices()
        
        results = {}
        warnings = []
        emergencies = []
        
        for symbol in self.stablecoins.keys():
            check = self.check_peg(symbol)
            results[symbol] = check
            
            if check.get('status') == 'EMERGENCY':
                emergencies.append(symbol)
            elif check.get('status') in ['WARNING', 'CRITICAL']:
                warnings.append(symbol)
        
        overall_status = 'HEALTHY'
        if emergencies:
            overall_status = 'EMERGENCY'
        elif warnings:
            overall_status = 'WARNING'
        
        return {
            'overall_status': overall_status,
            'emergencies': emergencies,
            'warnings': warnings,
            'stablecoins': results,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_safest_stable(self) -> Dict:
        """
        Recommend the safest stablecoin to hold.
        """
        all_status = self.check_all()
        
        # Priority: Major fiat-backed stables with healthy peg
        priority = ['USDC', 'USDT', 'DAI', 'TUSD']
        
        for symbol in priority:
            if symbol in all_status['stablecoins']:
                check = all_status['stablecoins'][symbol]
                if check.get('status') == 'HEALTHY':
                    return {
                        'recommended': symbol,
                        'reason': f'{symbol} is healthy and fiat-backed',
                        'current_price': check.get('current_price'),
                        'alternatives': [s for s in priority if s != symbol]
                    }
        
        # If none are healthy, recommend the least bad
        return {
            'recommended': 'USDC',
            'reason': 'Default recommendation - all stables showing issues',
            'warning': 'Market stressed - consider fiat exit'
        }
    
    def calculate_risk_score(self, symbol: str) -> Dict:
        """
        Calculate risk score for a stablecoin.
        """
        if symbol not in self.stablecoins:
            return {'error': 'Unknown stablecoin'}
        
        stablecoin = self.stablecoins[symbol]
        check = self.check_peg(symbol)
        
        risk_score = 0
        factors = []
        
        # Backing type risk
        backing_risks = {
            'fiat': 10,
            'crypto': 30,
            'algorithmic': 50
        }
        backing_risk = backing_risks.get(stablecoin.backing_type, 50)
        risk_score += backing_risk
        factors.append(f"Backing type ({stablecoin.backing_type}): +{backing_risk}")
        
        # Market cap risk (smaller = riskier)
        if stablecoin.market_cap < 1_000_000_000:
            risk_score += 20
            factors.append("Low market cap: +20")
        elif stablecoin.market_cap < 10_000_000_000:
            risk_score += 10
            factors.append("Medium market cap: +10")
        
        # Current peg status
        if check.get('status') == 'WARNING':
            risk_score += 15
            factors.append("Peg warning: +15")
        elif check.get('status') == 'CRITICAL':
            risk_score += 40
            factors.append("Peg critical: +40")
        elif check.get('status') == 'EMERGENCY':
            risk_score += 80
            factors.append("Peg emergency: +80")
        
        # Historical de-pegs
        recent_depegs = sum(1 for e in self.depeg_history 
                          if e['symbol'] == symbol and 
                          datetime.fromisoformat(e['timestamp']) > 
                          datetime.now() - timedelta(days=30))
        if recent_depegs > 0:
            depeg_penalty = min(recent_depegs * 10, 30)
            risk_score += depeg_penalty
            factors.append(f"Recent de-pegs ({recent_depegs}): +{depeg_penalty}")
        
        # Classify
        if risk_score >= 70:
            risk_level = 'HIGH'
        elif risk_score >= 40:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        return {
            'symbol': symbol,
            'risk_score': risk_score,
            'risk_level': risk_level,
            'factors': factors,
            'recommendation': 'AVOID' if risk_level == 'HIGH' else 'ACCEPTABLE'
        }
    
    def should_exit_to_fiat(self) -> Dict:
        """
        Determine if market conditions warrant exiting to fiat entirely.
        """
        all_status = self.check_all()
        
        emergency_count = len(all_status.get('emergencies', []))
        warning_count = len(all_status.get('warnings', []))
        
        if emergency_count >= 2:
            return {
                'exit_to_fiat': True,
                'urgency': 'IMMEDIATE',
                'reason': 'Multiple stablecoins in emergency de-peg'
            }
        elif emergency_count == 1 and warning_count >= 2:
            return {
                'exit_to_fiat': True,
                'urgency': 'HIGH',
                'reason': 'systemic stress detected in stablecoin market'
            }
        elif warning_count >= 3:
            return {
                'exit_to_fiat': False,
                'caution': True,
                'reason': 'Multiple warnings - monitor closely'
            }
        else:
            return {
                'exit_to_fiat': False,
                'reason': 'Stablecoin market healthy'
            }
