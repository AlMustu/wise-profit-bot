"""
Tax Loss Harvester
Automatically realize losses for tax efficiency.
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class Position:
    symbol: str
    entry_price: float
    current_price: float
    amount: float
    entry_date: datetime
    
    @property
    def pnl(self) -> float:
        return (self.current_price - self.entry_price) * self.amount
    
    @property
    def pnl_pct(self) -> float:
        if self.entry_price == 0:
            return 0
        return ((self.current_price / self.entry_price) - 1) * 100
    
    @property
    def holding_days(self) -> int:
        return (datetime.now() - self.entry_date).days


class TaxLossHarvester:
    """
    Tax-loss harvesting automation for crypto positions.
    Features:
    - Identify positions with unrealized losses
    - Calculate tax savings potential
    - Suggest harvest timing
    - Wash sale rule awareness
    - Year-end optimization
    """
    
    def __init__(self, db=None):
        self.db = db
        
        # Tax settings (US defaults)
        self.short_term_rate = 0.37  # Short-term capital gains rate
        self.long_term_rate = 0.20  # Long-term capital gains rate
        self.long_term_threshold_days = 365
        
        # Wash sale rule (30 days before/after)
        self.wash_sale_window = 30
        
        # Harvest thresholds
        self.min_loss_pct = 10  # Minimum loss % to consider harvesting
        self.min_loss_usd = 100  # Minimum loss $ to consider
        
        # Tracking
        self.harvested_positions: List[Dict] = []
        self.wash_sale_blacklist: Dict[str, datetime] = {}
    
    def analyze_positions(self, positions: List[Position]) -> List[Dict]:
        """
        Analyze all positions for tax loss harvesting opportunities.
        """
        opportunities = []
        
        for pos in positions:
            if pos.pnl >= 0:
                continue  # Only losses
            
            if abs(pos.pnl_pct) < self.min_loss_pct:
                continue  # Too small
            
            if abs(pos.pnl) < self.min_loss_usd:
                continue  # Dollar amount too small
            
            # Check wash sale blacklist
            if self._is_wash_sale_risk(pos.symbol):
                continue
            
            # Calculate tax savings
            is_long_term = pos.holding_days >= self.long_term_threshold_days
            tax_rate = self.long_term_rate if is_long_term else self.short_term_rate
            tax_savings = abs(pos.pnl) * tax_rate
            
            opportunities.append({
                'symbol': pos.symbol,
                'entry_price': pos.entry_price,
                'current_price': pos.current_price,
                'amount': pos.amount,
                'unrealized_loss': pos.pnl,
                'loss_pct': pos.pnl_pct,
                'holding_days': pos.holding_days,
                'is_long_term': is_long_term,
                'tax_rate': tax_rate,
                'potential_tax_savings': round(tax_savings, 2),
                'priority': self._calculate_priority(pos, tax_savings)
            })
        
        # Sort by priority (highest first)
        opportunities.sort(key=lambda x: x['priority'], reverse=True)
        
        return opportunities
    
    def _calculate_priority(self, pos: Position, tax_savings: float) -> float:
        """
        Calculate harvest priority score.
        Higher = more urgent to harvest.
        """
        score = 0
        
        # Base priority on tax savings
        score += min(tax_savings / 100, 50)  # Cap at 50 points
        
        # Bonus for larger percentage losses (might recover)
        if pos.pnl_pct < -30:
            score += 10
        elif pos.pnl_pct < -20:
            score += 5
        
        # Year-end urgency (December)
        if datetime.now().month == 12:
            score += 20
        
        # Long-term positions worth less (already penalized less)
        if pos.holding_days >= self.long_term_threshold_days:
            score -= 10
        
        return score
    
    def _is_wash_sale_risk(self, symbol: str) -> bool:
        """
        Check if symbol is in wash sale blacklist period.
        """
        if symbol not in self.wash_sale_blacklist:
            return False
        
        last_sale = self.wash_sale_blacklist[symbol]
        days_since = (datetime.now() - last_sale).days
        
        return days_since < self.wash_sale_window
    
    def execute_harvest(self, position: Position) -> Dict:
        """
        Execute a tax loss harvest (sell position).
        Returns instructions for the trade.
        """
        if self._is_wash_sale_risk(position.symbol):
            return {
                'success': False,
                'reason': 'Wash sale risk - wait 30 days'
            }
        
        # Calculate tax savings
        is_long_term = position.holding_days >= self.long_term_threshold_days
        tax_rate = self.long_term_rate if is_long_term else self.short_term_rate
        tax_savings = abs(position.pnl) * tax_rate
        
        # Record the harvest
        harvest_record = {
            'symbol': position.symbol,
            'amount': position.amount,
            'entry_price': position.entry_price,
            'exit_price': position.current_price,
            'loss_realized': position.pnl,
            'tax_savings': tax_savings,
            'holding_days': position.holding_days,
            'harvested_at': datetime.now().isoformat()
        }
        
        self.harvested_positions.append(harvest_record)
        
        # Add to wash sale blacklist
        self.wash_sale_blacklist[position.symbol] = datetime.now()
        
        return {
            'success': True,
            'action': 'SELL',
            'symbol': position.symbol,
            'amount': position.amount,
            'loss_realized': round(position.pnl, 2),
            'tax_savings': round(tax_savings, 2),
            'repurchase_after': (datetime.now() + timedelta(days=31)).strftime('%Y-%m-%d'),
            'substitute_suggestion': self._get_substitute(position.symbol)
        }
    
    def _get_substitute(self, symbol: str) -> Optional[str]:
        """
        Suggest a correlated substitute to maintain exposure while avoiding wash sale.
        """
        substitutes = {
            'BTC/USDT': 'WBTC/USDT',
            'ETH/USDT': 'STETH/USDT',
            'SOL/USDT': 'AVAX/USDT',  # Similar L1
            'DOGE/USDT': 'SHIB/USDT',  # Similar meme
            'ADA/USDT': 'DOT/USDT',    # Similar L1
            'LINK/USDT': 'BAND/USDT',  # Similar oracle
        }
        
        return substitutes.get(symbol)
    
    def get_year_summary(self) -> Dict:
        """
        Get summary of tax loss harvesting for the current year.
        """
        current_year = datetime.now().year
        
        year_harvests = [
            h for h in self.harvested_positions 
            if datetime.fromisoformat(h['harvested_at']).year == current_year
        ]
        
        total_losses = sum(h['loss_realized'] for h in year_harvests)
        total_savings = sum(h['tax_savings'] for h in year_harvests)
        
        return {
            'year': current_year,
            'harvests_count': len(year_harvests),
            'total_losses_realized': round(total_losses, 2),
            'total_tax_savings': round(total_savings, 2),
            'symbols_harvested': list(set(h['symbol'] for h in year_harvests)),
            'wash_sale_blacklist': list(self.wash_sale_blacklist.keys())
        }
    
    def get_recommendations(self, positions: List[Position]) -> Dict:
        """
        Get actionable recommendations for tax optimization.
        """
        opportunities = self.analyze_positions(positions)
        
        if not opportunities:
            return {
                'action': 'NONE',
                'reason': 'No harvesting opportunities found',
                'tips': self._get_general_tips()
            }
        
        top_opportunity = opportunities[0]
        
        return {
            'action': 'HARVEST_RECOMMENDED',
            'top_opportunity': top_opportunity,
            'total_opportunities': len(opportunities),
            'potential_savings': sum(o['potential_tax_savings'] for o in opportunities),
            'all_opportunities': opportunities[:5],  # Top 5
            'tips': self._get_general_tips()
        }
    
    def _get_general_tips(self) -> List[str]:
        """
        General tax optimization tips.
        """
        tips = [
            "Harvest losses before year-end (December 31)",
            "Wait 30+ days before repurchasing same asset (wash sale rule)",
            "Consider buying a correlated substitute during the wait period",
            "Short-term losses offset short-term gains first (more valuable)",
            "Can deduct up to $3,000 of net losses against ordinary income",
        ]
        
        # Add time-sensitive tip
        if datetime.now().month >= 11:
            tips.insert(0, "URGENT: Year-end approaching - review positions now!")
        
        return tips
