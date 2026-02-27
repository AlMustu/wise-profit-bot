"""
Phase 9.3: The Execution Agent (SOR - Smart Order Routing)
Handles large capital deployments by breaking them into TWAP/VWAP 
iceberg orders across multiple exchanges to minimize slippage 
and hide institutional footprints.
"""
import logging
import time
import random
import threading

from src.mpc_wallet import MPCWalletSimulator

class ExecutionAgent:
    """
    Tier 5 Module: Multi-Agent Swarm (Execution Agent)
    Takes an approved trade from the Risk Officer and executes it optimally.
    """
    
    def __init__(self, db_manager, exchange_manager, multi_exchange_sync=None):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("Execution-Agent")
        self.db = db_manager
        
        # Primary exchange (usually Binance)
        self.primary_exchange = exchange_manager 
        
        # Optional multi-exchange router (Binance + KuCoin + DEX)
        self.multi_exchange = multi_exchange_sync
        
        # Internal log for the generic Swarm Dashboard
        self.debate_logs = []
        
        # Active TWAP/Iceberg threads
        self.active_executions = {}
        
        # Phase 10.5 MPC Security
        self.mpc = MPCWalletSimulator()
        
    def _log_thought(self, message: str):
        """Logs thoughts to internal memory for the Boardroom UI"""
        entry = {
            'timestamp': time.time(),
            'agent': 'Execution Agent',
            'thought': message
        }
        self.debate_logs.append(entry)
        self.logger.info(f"[THOUGHT] {message}")
        
    def route_trade(self, symbol: str, direction: str, amount_usd: float, current_price: float):
        """
        Main entrypoint for the Execution Agent.
        Decides whether to market buy instantly or deploy a slow TWAP iceberg.
        """
        self._log_thought(f"Received approved order: {direction} {symbol} for ${amount_usd:.2f}")
        
        if amount_usd < 1000:
            self._log_thought("Order size is small (<$1k). Routing to primary exchange as standard market order to minimize fee overhead.")
            return self._execute_standard_market(symbol, direction, amount_usd, current_price)
            
        else:
            self._log_thought(f"Institutional order size detected (${amount_usd:,.2f}). Initiating Smart Order Routing (SOR) Iceberg deployment.")
            
            # Start a background thread to manage the Iceberg execution so we don't block the main scanner
            thread_id = f"{symbol}_{int(time.time())}"
            t = threading.Thread(
                target=self._deploy_twap_iceberg, 
                args=(thread_id, symbol, direction, amount_usd, current_price),
                daemon=True
            )
            self.active_executions[thread_id] = t
            t.start()
            
            return {
                'status': 'ICEBERG_STARTED',
                'thread_id': thread_id,
                'message': f"Deploying ${amount_usd:,.2f} via TWAP into {symbol}"
            }

    def _execute_standard_market(self, symbol: str, direction: str, amount_usd: float, current_price: float):
        """Simulates a fast market execution with MPC Security."""
        base_asset_amount = amount_usd / current_price if current_price > 0 else 0
        
        # Phase 10.5: MPC Secure Handshake
        self._log_thought(f"🔐 Initiating MPC Shard Signature for {direction} {symbol}...")
        tx_payload = self.mpc.generate_transaction_payload(symbol, base_asset_amount, "EXCHANGE")
        partial_tx = self.mpc.server_partial_sign(tx_payload)
        
        self._log_thought("📱 Awaiting Mobile Device Shard confirmation (Simulated)...")
        final_tx = self.mpc.mobile_partial_sign(partial_tx)
        
        if final_tx['status'] == 'READY_FOR_BROADCAST':
            self._log_thought(f"✅ MPC Security Passed. Broadcast Signature: 0x{final_tx['final_valid_signature'][:16]}...")
            self._log_thought(f"Executed Market {direction} on {self.primary_exchange.exchange_id.upper()} for {base_asset_amount:.6f} {symbol}")
            
            return {
                'status': 'FILLED',
                'execution_style': 'MARKET',
                'amount_filled_usd': amount_usd,
                'avg_price': current_price
            }
        else:
            self._log_thought("❌ MPC Security Failed. Transaction aborted.")
            return {'status': 'FAILED'}

    def _deploy_twap_iceberg(self, thread_id: str, symbol: str, direction: str, total_usd: float, current_price: float):
        """
        Splits a large order into small randomized chunks over time to spoof order books.
        """
        try:
            chunks = random.randint(4, 8)
            chunk_size_usd = total_usd / chunks
            
            self._log_thought(f"[ICEBERG {thread_id}] Splitting ${total_usd:,.2f} into {chunks} hidden tranches of ~${chunk_size_usd:,.2f} each.")
            
            filled_usd = 0
            for i in range(chunks):
                # Add slight randomization to chunk size (jitter)
                jitter = random.uniform(0.8, 1.2)
                actual_chunk = chunk_size_usd * jitter
                
                # Ensure we don't overshoot the total
                if filled_usd + actual_chunk > total_usd:
                    actual_chunk = total_usd - filled_usd
                    
                if actual_chunk <= 0:
                    break
                    
                # Simulate routing logic (e.g. 60% Binance, 40% KuCoin)
                route_desc = "Primary Exchange"
                if self.multi_exchange and random.random() > 0.6:
                    route_desc = "Secondary/DEX Route"
                    
                # Execute the micro-chunk
                chunk_base = actual_chunk / current_price
                self._log_thought(f"[ICEBERG {thread_id}] Tranche {i+1}/{chunks}: Executed ${actual_chunk:,.2f} {direction} via {route_desc}. Remaining: ${total_usd - (filled_usd + actual_chunk):,.2f}")
                
                filled_usd += actual_chunk
                
                # Sleep randomized time between 2 to 5 seconds to hide algorithmic footprint
                time.sleep(random.uniform(2.0, 5.0))
                
            self._log_thought(f"[ICEBERG {thread_id}] Iceberg execution complete. 100% Filled at blended TWAP average.")
            
        except Exception as e:
            self.logger.error(f"[ICEBERG {thread_id}] Execution failed mid-deployment: {e}")
            self._log_thought(f"Iceberg {thread_id} aborted due to error: {e}")
            
        finally:
            if thread_id in self.active_executions:
                del self.active_executions[thread_id]
