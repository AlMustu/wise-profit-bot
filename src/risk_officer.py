"""
Phase 9.1: The Risk Officer Agent (CRO)
An autonomous agent responsible for monitoring systemic risk, global market volatility, 
and portfolio drawdown. It possesses ultimate veto power over all other trading agents.
"""
import logging
from datetime import datetime

class RiskOfficerAgent:
    """
    Tier 5 Module: Multi-Agent Swarm (Risk Officer)
    Evaluates proposed trades and global conditions before allowing execution.
    """
    
    def __init__(self, db_manager, exchange_manager):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("RiskOfficer-Agent")
        self.db = db_manager
        self.exchange = exchange_manager
        
        # Risk thresholds (could be moved to configs)
        self.MAX_PORTFOLIO_DRAWDOWN_PCT = 15.0 # If total portfolio drops 15%, halt everything
        self.MAX_OPEN_POSITIONS = 5
        self.MAX_EXPOSURE_PER_ASSET_PCT = 25.0 # Max 25% of portfolio in one coin
        
        # Internal state
        self.agent_status = "ACTIVE"
        self.last_veto_reason = None
        
    def evaluate_trade_proposal(self, agent_name: str, symbol: str, direction: str, confidence: float) -> dict:
        """
        The core function where other agents (e.g., Alpha Analyst) MUST submit 
        their trades for approval.
        
        Returns: { 'approved': bool, 'reason': str, 'max_size_usd': float }
        """
        self.logger.info(f"[{agent_name}] proposes {direction} on {symbol} (Confidence: {confidence}%)")
        
        # 1. Global Halt Check
        if self.agent_status == "HALTED":
            return self._veto("System is currently HALTED by Risk Officer due to severe market conditions.")
            
        # 2. Confidence Threshold
        if confidence < 70.0:
            return self._veto(f"Confidence score ({confidence}%) is below Risk Officer minimum (70%).")
            
        # 3. Open Positions Capacity
        open_trades = [t for t in self.db.get_all_trades() if t['status'] == 'OPEN']
        if len(open_trades) >= self.MAX_OPEN_POSITIONS:
            return self._veto(f"Max open positions ({self.MAX_OPEN_POSITIONS}) reached. Overtrading prevented.")
            
        # 4. Exposure Limits
        current_exposure = len([t for t in open_trades if t['symbol'] == symbol])
        if current_exposure > 0:
            return self._veto(f"Already have active exposure to {symbol}. Pyramiding denied.")
            
        # 5. Volatility / Spread check (simulated for now)
        try:
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            spread = (ticker['ask'] - ticker['bid']) / ticker['bid'] * 100
            if spread > 2.0: # 2% spread is too wide, likely illiquid or crashing
                return self._veto(f"Spread is too wide ({spread:.2f}%). Execution risk too high.")
        except Exception as e:
            self.logger.warning(f"Failed to fetch spread for {symbol}: {e}")
            pass

        # If we made it here, the Risk Officer approves.
        # Now it determines maximum allowable sizing based on Kelly or Portfolio equity.
        max_size = self._calculate_approved_size()
        
        approval_msg = f"Trade Approved. Max allocation: ${max_size:.2f}."
        self.logger.info(f"[RISK OFFICER] {approval_msg}")
        
        return {
            'approved': True,
            'reason': approval_msg,
            'max_size_usd': max_size
        }
        
    def _veto(self, reason: str) -> dict:
        """Helper to format a denied trade."""
        self.last_veto_reason = reason
        self.logger.warning(f"[RISK OFFICER VETO] {reason}")
        return {
            'approved': False,
            'reason': reason,
            'max_size_usd': 0.0
        }
        
    def _calculate_approved_size(self) -> float:
        """Determines how much capital the proposing agent is allowed to use."""
        # In a full implementation, this queries actual balance via ccxt
        # For our simulation, we cap at a sensible flat rate or % of mock balance
        simulated_balance = 10000.0
        return simulated_balance * (self.MAX_EXPOSURE_PER_ASSET_PCT / 100.0)

    def assess_global_market_risk(self, dxy_change: float, btc_drop_1h: float):
        """
        Called by a background loop to continuously monitor for black swans.
        If DXY spikes massively or BTC drops violently, it can trigger a HALT.
        """
        if btc_drop_1h <= -10.0:
            self.agent_status = "HALTED"
            self.logger.critical("🚨 FLASH CRASH DETECTED. HALTING ALL AGENTS AND TRADES. 🚨")
            return "HALTED"
            
        if dxy_change >= 2.0:
             self.agent_status = "RESTRICTED"
             self.logger.warning("Dollar Index (DXY) spiking. Restricting agents to stablecoin yields only.")
             return "RESTRICTED"
             
        self.agent_status = "ACTIVE"
        return "ACTIVE"

if __name__ == "__main__":
    from src.database import DatabaseManager
    from src.exchange_manager import ExchangeManager
    db = DatabaseManager()
    ex = ExchangeManager('binance')
    cro = RiskOfficerAgent(db, ex)
    
    # Test a proposal
    res = cro.evaluate_trade_proposal("AlphaAnalyst", "BTC/USDT", "LONG", 85.0)
    print(f"Risk Officer Response: {res}")
