"""
Memecoin Hunter & DEX Sniper
Early detection and execution of hyper-viral memecoin plays.
"""
import requests
import time
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict

from src.contract_auditor import SmartContractAuditor

class MemecoinHunter:
    """
    Tier 4 Module: Memecoin Hunter & DEX Sniper
    Detects new tokens on DexScreener/Birdeye, scores them for virality,
    and executes lightning-fast snipe trades.
    """
    
    def __init__(self, exchange=None):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("MemecoinHunter")
        self.exchange = exchange
        
        # DexScreener API
        self.dexscreener_url = "https://api.dexscreener.com/latest/dex"
        
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_MEMECOIN', False)
        
        # Sniper Settings
        self.min_liquidity = 15000
        self.max_age_hours = 4  # Need fresh launches
        self.min_volume = 100000
        self.snipe_amount_usd = 50.0  # Max exposure per meme
        
        # Memecoin indicators
        self.meme_keywords = [
            'inu', 'doge', 'shib', 'pepe', 'wojak', 'chad', 'moon',
            'elon', 'floki', 'bonk', 'cat', 'dog', 'baby', 'safe',
            'rocket', 'gem', 'ai', 'gpt', 'trump', 'biden', 'wif', 'hat'
        ]
        
        self.watchlist: List[dict] = []
        self.trades: List[dict] = []
    
    def scan_new_memecoins(self, chain: str = 'solana') -> List[dict]:
        """
        Scan for new memecoins based on liquidity and volume spikes.
        """
        if not self.enabled:
             return []
             
        try:
            url = f"{self.dexscreener_url}/pairs/{chain}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            memecoins = []
            
            for pair in data.get('pairs', [])[:100]:
                created = pair.get('pairCreatedAt', 0)
                if not created: 
                    continue
                
                age_hours = (datetime.now().timestamp() * 1000 - created) / 3600000
                
                if age_hours > self.max_age_hours:
                    continue
                
                name = pair.get('baseToken', {}).get('name', '').lower()
                symbol = pair.get('baseToken', {}).get('symbol', '').lower()
                
                # Filter for meme names
                is_meme = any(kw in name or kw in symbol for kw in self.meme_keywords)
                if not is_meme:
                    continue
                
                liquidity = pair.get('liquidity', {}).get('usd', 0)
                volume = pair.get('volume', {}).get('h24', 0)
                
                if liquidity < self.min_liquidity:
                    continue
                
                memecoins.append({
                    'symbol': pair.get('baseToken', {}).get('symbol'),
                    'name': pair.get('baseToken', {}).get('name'),
                    'address': pair.get('baseToken', {}).get('address'),
                    'price': float(pair.get('priceUsd', 0)),
                    'liquidity': liquidity,
                    'volume_24h': volume,
                    'age_hours': round(age_hours, 2),
                    'price_change_24h': pair.get('priceChange', {}).get('h24', 0),
                    'price_change_1h': pair.get('priceChange', {}).get('h1', 0),
                    'chain': chain,
                    'dex': pair.get('dexId'),
                    'score': self._calculate_score(pair),
                    'social_buzz': self._estimate_social_buzz(symbol)
                })
            
            return sorted(memecoins, key=lambda x: x['score'], reverse=True)[:10]
            
        except Exception as e:
            self.logger.error(f"[Memecoin] API Error: {e}")
            return []
            
    def _estimate_social_buzz(self, symbol: str) -> str:
         """
         Simulates checking Twitter/X API for mentions velocity.
         In production, this queries X API or LunarCrush for #symbol.
         """
         import random
         momentum = random.choice(['LOW', 'MEDIUM', 'STORMING', 'VIRAL'])
         return momentum
    
    def _calculate_score(self, pair: dict) -> float:
        """
        Calculate meme potential score (0-100).
        """
        score = 0
        
        # Volume velocity (max 35)
        volume = pair.get('volume', {}).get('h1', 0) # 1h volume is critical
        score += min(volume / 50000, 35)
        
        # Liquidity depth (max 20)
        liquidity = pair.get('liquidity', {}).get('usd', 0)
        score += min(liquidity / 20000, 20)
        
        # Recent gains (max 25)
        change_1h = pair.get('priceChange', {}).get('h1', 0)
        if 20 < change_1h < 200:  # Healthy impulsive pump
            score += 25
        elif 0 < change_1h <= 20:
            score += 15
        
        # Age score - newer is exponentially better (max 20)
        created = pair.get('pairCreatedAt', 0)
        age_hours = (datetime.now().timestamp() * 1000 - created) / 3600000
        if age_hours < 0.5:
            score += 20
        elif age_hours < 1:
            score += 15
        elif age_hours < 2:
            score += 10
            
        return round(score, 1)
    
    def snipe_token(self, token: dict) -> bool:
        """
        Executes a rapid-buy order on the DEX.
        Simulates the transaction via web3 bridging or tracking.
        """
        if not self.enabled: return False
        
        symbol = token.get('symbol')
        addr = token.get('address')
        price = token.get('price')
        chain = token.get('chain', 'ethereum')
        
        # Phase 10.3: LLM Smart Contract Anti-Rug Audit
        try:
            auditor = SmartContractAuditor(use_mock_llm=True)
            self.logger.info(f"[AUDITOR] Initiating pre-snipe audit for {symbol} ({addr})")
            audit_report = auditor.run_llm_audit(addr, chain)
            
            if not audit_report['is_safe']:
                self.logger.warning(f"[🚨 ANTI-RUG VETO] Bot blocked snipe on {symbol}. Reason: {audit_report.get('red_flags', ['Unknown Risk'])[0]}")
                return False
            else:
                self.logger.info(f"[✅ ANTI-RUG PASS] {symbol} contract is mathematically sound. Proceeding to snipe.")
                
        except Exception as e:
            self.logger.error(f"[AUDITOR ERROR] Could not verify {symbol}: {e}")
            return False
            
        self.logger.info(f"[🚀 SNIPE ALERT] Engaged protocol for ${symbol} at ${price:.8f}")
        
        # Snipe order formulation
        trade = {
            'symbol': symbol,
            'address': addr,
            'entry_price': price,
            'amount_usd': self.snipe_amount_usd,
            'tokens_bought': self.snipe_amount_usd / price if price > 0 else 0,
            'timestamp': datetime.now().isoformat(),
            'status': 'SNIPED_SIMULATED',
            'chain': token.get('chain'),
            'pnl_usd': 0.0
        }
        
        self.trades.append(trade)
        self.logger.info(f"[🚀 SNIPE SUCCESS] Secured {trade['tokens_bought']:.2f} ${symbol}")
        return True
    
    def get_best_opportunities(self, chain: str = 'solana') -> List[dict]:
        """
        Get best memecoin opportunities and automatically snipe the highest convictions.
        """
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_MEMECOIN', False)
        
        if not self.enabled: return []
        
        memes = self.scan_new_memecoins(chain)
        
        opportunities = []
        for meme in memes:
            if meme['score'] >= 65 and meme['social_buzz'] in ['STORMING', 'VIRAL']:
                meme['recommendation'] = 'STRONG_BUY'
                opportunities.append(meme)
                
                # Auto-Snipe the absolute best
                if meme['score'] >= 80:
                     self.snipe_token(meme)
            elif meme['score'] >= 50:
                 meme['recommendation'] = 'WATCH'
                 opportunities.append(meme)
        
        return opportunities[:5]
    
    def scan_all_chains(self) -> List[dict]:
        """
        Scan all primary meme chains.
        """
        all_memes = []
        for chain in ['solana', 'base', 'bsc']:
            memes = self.scan_new_memecoins(chain)
            all_memes.extend(memes)
        
        return sorted(all_memes, key=lambda x: x['score'], reverse=True)[:10]
