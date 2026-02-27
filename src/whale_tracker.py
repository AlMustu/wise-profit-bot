"""
Whale Tracker — Real Data Sources (Free)
Combines 3 data layers:
  1. Order Book Whale Detection (any pair, via exchange — free)
  2. Blockchain.com API (BTC on-chain — free, no key)
  3. Etherscan API (ETH/ERC20 on-chain — free tier, optional key)
"""
import os
import time
import requests
from datetime import datetime, timedelta

from src.sybil_clustering import SybilClusterer

class WhaleTracker:
    """
    Tracks whale activity using real, free data sources.
    """

    def __init__(self, exchange=None):
        self.exchange = exchange  # ExchangeManager instance (for order book)

        # Etherscan (free: 5 calls/sec, optional key for higher rate)
        self.etherscan_key = os.getenv('ETHERSCAN_API_KEY', '')
        self.etherscan_url = "https://api.etherscan.io/api"

        # Blockchain.com (free, no key needed)
        self.blockchain_url = "https://blockchain.info"

        # Cache to avoid hammering APIs
        self._cache = {}
        self._cache_ttl = 120  # 2 minutes

        # Whale thresholds
        self.min_order_book_usd = 50000  # $50K+ orders = whale
        self.min_btc_tx_value = 10  # 10+ BTC
        self.min_eth_tx_value = 100  # 100+ ETH (in wei threshold set below)

    # ================================================================
    # LAYER 1: ORDER BOOK WHALE DETECTION (Works for ALL pairs)
    # ================================================================

    def detect_order_book_whales(self, symbol: str, depth: int = 50) -> dict:
        """
        Scan the live order book for large orders (whale walls).
        
        Returns:
            dict with whale_bids (large buy orders), whale_asks (large sell orders),
            bid_wall_usd, ask_wall_usd, and derived signal.
        """
        cache_key = f"ob_{symbol}"
        cached = self._get_cache(cache_key)
        if cached:
            return cached

        result = {
            'whale_bids': [], 'whale_asks': [],
            'bid_wall_usd': 0, 'ask_wall_usd': 0,
            'signal': 'NEUTRAL', 'reason': 'No order book data'
        }

        try:
            if not self.exchange or not hasattr(self.exchange, 'exchange'):
                return result

            order_book = self.exchange.exchange.fetch_order_book(symbol, limit=depth)
            if not order_book:
                return result

            # Scan bids (buy side)
            bid_wall = 0
            for price, amount in order_book.get('bids', []):
                usd_value = price * amount
                if usd_value >= self.min_order_book_usd:
                    result['whale_bids'].append({
                        'price': price, 'amount': amount, 'usd': usd_value
                    })
                    bid_wall += usd_value

            # Scan asks (sell side)
            ask_wall = 0
            for price, amount in order_book.get('asks', []):
                usd_value = price * amount
                if usd_value >= self.min_order_book_usd:
                    result['whale_asks'].append({
                        'price': price, 'amount': amount, 'usd': usd_value
                    })
                    ask_wall += usd_value

            result['bid_wall_usd'] = round(bid_wall, 2)
            result['ask_wall_usd'] = round(ask_wall, 2)

            # Signal logic: large bid walls = whales buying = bullish
            ratio = bid_wall / max(ask_wall, 1)
            if ratio > 2.0 and bid_wall > 100000:
                result['signal'] = 'BUY'
                result['reason'] = f"Whale bid wall ${bid_wall:,.0f} vs ask ${ask_wall:,.0f} ({ratio:.1f}x)"
            elif ratio < 0.5 and ask_wall > 100000:
                result['signal'] = 'SELL'
                result['reason'] = f"Whale ask wall ${ask_wall:,.0f} vs bid ${bid_wall:,.0f} ({1/ratio:.1f}x)"
            else:
                result['reason'] = f"Balanced: bid ${bid_wall:,.0f} / ask ${ask_wall:,.0f}"

        except Exception as e:
            result['reason'] = f"Order book error: {e}"

        self._set_cache(cache_key, result)
        return result

    # ================================================================
    # LAYER 2: BLOCKCHAIN.COM — BTC ON-CHAIN (Free, no key)
    # ================================================================

    def get_btc_whale_txs(self, hours: int = 24) -> list:
        """
        Get recent large BTC transactions from Blockchain.com.
        Free API, no key required.
        """
        cache_key = f"btc_chain_{hours}"
        cached = self._get_cache(cache_key)
        if cached:
            return cached

        transactions = []
        try:
            # Latest unconfirmed large transactions
            url = f"{self.blockchain_url}/unconfirmed-transactions?format=json"
            resp = requests.get(url, timeout=10)
            if resp.status_code != 200:
                return transactions

            data = resp.json()
            txs = data.get('txs', [])

            for tx in txs[:100]:  # Check first 100
                total_output = sum(o.get('value', 0) for o in tx.get('out', []))
                btc_value = total_output / 1e8

                if btc_value >= self.min_btc_tx_value:
                    # Determine if going to/from known exchange
                    tx_type = self._classify_btc_tx(tx)
                    transactions.append({
                        'hash': tx.get('hash', ''),
                        'btc': round(btc_value, 4),
                        'value_usd': round(btc_value * self._get_btc_price(), 2),
                        'type': tx_type,
                        'time': datetime.fromtimestamp(
                            tx.get('time', int(time.time()))
                        ).isoformat()
                    })

        except Exception as e:
            print(f"[WHALE/BTC] Blockchain.com error: {e}")

        self._set_cache(cache_key, transactions)
        return transactions

    def _classify_btc_tx(self, tx: dict) -> str:
        """Classify BTC tx as exchange inflow/outflow based on address patterns."""
        # Known exchange address prefixes (simplified heuristic)
        exchange_prefixes = [
            'bc1qm34lsc', 'bc1qa5wk', '3Kz', '1Ndc',  # Binance
            'bc1qxy', '3Jx', '35hK',  # Coinbase
            'bc1qv', '3FHN',  # Kraken
            '3M219', '3BME',  # Bitfinex
        ]

        inputs_exchange = False
        outputs_exchange = False

        for inp in tx.get('inputs', []):
            prev_out = inp.get('prev_out', {})
            addr = prev_out.get('addr', '')
            if any(addr.startswith(p) for p in exchange_prefixes):
                inputs_exchange = True
                break

        for out in tx.get('out', []):
            addr = out.get('addr', '')
            if addr and any(addr.startswith(p) for p in exchange_prefixes):
                outputs_exchange = True
                break

        if inputs_exchange and not outputs_exchange:
            return 'exchange_outflow'  # Withdrawal = bullish
        elif not inputs_exchange and outputs_exchange:
            return 'exchange_inflow'   # Deposit to sell = bearish
        else:
            return 'transfer'

    # ================================================================
    # LAYER 3: ETHERSCAN — ETH ON-CHAIN (Free tier)
    # ================================================================

    def get_eth_whale_txs(self, hours: int = 24) -> list:
        """
        Get recent large ETH transactions from Etherscan.
        Free: 5 calls/sec (with key), 1 call/5sec (without key).
        """
        cache_key = f"eth_chain_{hours}"
        cached = self._get_cache(cache_key)
        if cached:
            return cached

        transactions = []
        try:
            # Get the latest block number
            params = {
                'module': 'proxy',
                'action': 'eth_blockNumber',
            }
            if self.etherscan_key:
                params['apikey'] = self.etherscan_key

            resp = requests.get(self.etherscan_url, params=params, timeout=10)
            if resp.status_code != 200:
                return transactions

            block_hex = resp.json().get('result', '0x0')
            latest_block = int(block_hex, 16)

            # Approximate blocks in time range (~12 sec/block)
            blocks_in_range = min(int(hours * 300), 5000)  # Cap at 5000 blocks
            start_block = latest_block - blocks_in_range

            # Get large internal transactions (value transfers)
            params = {
                'module': 'account',
                'action': 'txlistinternal',
                'startblock': start_block,
                'endblock': latest_block,
                'page': 1,
                'offset': 50,
                'sort': 'desc',
            }
            if self.etherscan_key:
                params['apikey'] = self.etherscan_key

            resp = requests.get(self.etherscan_url, params=params, timeout=10)
            data = resp.json()

            if data.get('status') != '1':
                return transactions

            known_exchange_addrs = self._get_known_eth_exchanges()

            for tx in data.get('result', []):
                value_wei = int(tx.get('value', '0'))
                eth_value = value_wei / 1e18

                if eth_value >= self.min_eth_tx_value:
                    from_addr = tx.get('from', '').lower()
                    to_addr = tx.get('to', '').lower()

                    # Classify
                    from_exchange = from_addr in known_exchange_addrs
                    to_exchange = to_addr in known_exchange_addrs

                    if from_exchange and not to_exchange:
                        tx_type = 'exchange_outflow'
                    elif not from_exchange and to_exchange:
                        tx_type = 'exchange_inflow'
                    else:
                        tx_type = 'transfer'

                    transactions.append({
                        'hash': tx.get('hash', ''),
                        'eth': round(eth_value, 4),
                        'value_usd': round(eth_value * self._get_eth_price(), 2),
                        'type': tx_type,
                        'from': from_addr[:10] + '...',
                        'to': to_addr[:10] + '...',
                        'time': datetime.fromtimestamp(
                            int(tx.get('timeStamp', 0))
                        ).isoformat()
                    })

        except Exception as e:
            print(f"[WHALE/ETH] Etherscan error: {e}")

        self._set_cache(cache_key, transactions)
        return transactions

    def _get_known_eth_exchanges(self) -> set:
        """Known Ethereum exchange hot wallet addresses."""
        return {
            '0x28c6c06298d514db089934071355e5743bf21d60',  # Binance 14
            '0x21a31ee1afc51d94c2efccaa2092ad1028285549',  # Binance 7
            '0xdfd5293d8e347dfe59e90efd55b2956a1343963d',  # Binance 8
            '0x56eddb7aa87536c09ccc2793473599fd21a8b17f',  # Binance 16
            '0xa9d1e08c7793af67e9d92fe308d5697fb81d3e43',  # Coinbase 10
            '0x71660c4005ba85c37ccec55d0c4493e66fe775d3',  # Coinbase 1
            '0x503828976d22510aad0201ac7ec88293211d23da',  # Coinbase 2
            '0x2910543af39aba0cd09dbb2d50200b3e800a63d2',  # Kraken 13
            '0x53d284357ec70ce289d6d64134dfac8e511c8a3d',  # Kraken 4
            '0x1151314c646ce4e0efd76d1af4760ae66a9fe30f',  # Bitfinex
            '0x742d35cc6634c0532925a3b844bc9e7595f2bd28',  # Bitfinex 2
            '0xdc76cd25977e0a5ae17155770273ad58648900d3',  # OKX
            '0x6cc5f688a315f3dc28a7781717a9a798a59fda7b',  # OKX 2
        }

    # ================================================================
    # PUBLIC API (same interface as before)
    # ================================================================

    def analyze_flow(self, symbol: str = 'btc', hours: int = 24) -> dict:
        """
        Analyze net flow using ALL available data layers.
        
        Returns:
            dict with signal, net_flow, inflows, outflows, whale_count
        """
        # Extract base symbol from pair (e.g., 'BTC/USDT' → 'BTC')
        base = symbol.split('/')[0].upper() if '/' in symbol else symbol.upper()

        inflows = 0
        outflows = 0
        whale_count = 0
        sources_used = []

        # Layer 1: Order book (works for any pair)
        if self.exchange:
            pair = symbol if '/' in symbol else f"{base}/USDT"
            ob_data = self.detect_order_book_whales(pair)
            # Translate order book walls into flow-like metrics
            # Bid walls = potential buying pressure (like outflow/accumulation)
            # Ask walls = potential selling pressure (like inflow/distribution)
            outflows += ob_data.get('bid_wall_usd', 0)
            inflows += ob_data.get('ask_wall_usd', 0)
            whale_count += len(ob_data.get('whale_bids', [])) + len(ob_data.get('whale_asks', []))
            sources_used.append('OrderBook')

        # Layer 2: BTC on-chain
        if base == 'BTC':
            btc_txs = self.get_btc_whale_txs(hours)
            for tx in btc_txs:
                if tx['type'] == 'exchange_inflow':
                    inflows += tx.get('value_usd', 0)
                elif tx['type'] == 'exchange_outflow':
                    outflows += tx.get('value_usd', 0)
            whale_count += len(btc_txs)
            if btc_txs:
                sources_used.append('Blockchain.com')

        # Layer 3: ETH on-chain
        if base in ('ETH', 'WETH', 'STETH'):
            eth_txs = self.get_eth_whale_txs(hours)
            for tx in eth_txs:
                if tx['type'] == 'exchange_inflow':
                    inflows += tx.get('value_usd', 0)
                elif tx['type'] == 'exchange_outflow':
                    outflows += tx.get('value_usd', 0)
            whale_count += len(eth_txs)
            if eth_txs:
                sources_used.append('Etherscan')

        # Layer 4: Phase 10.2 Sybil Wallet Clustering
        try:
            sybil = SybilClusterer()
            clusters = sybil.detect_sybil_clusters(symbol)
            sybil_analysis = sybil.analyze_cluster_accumulation(clusters, symbol)
            
            if sybil_analysis['net_flow'] > 0:
                outflows += sybil_analysis['net_flow'] # Outflow from exchange to wallets = Accumulation
                sources_used.append('Sybil Graphtheory')
            elif sybil_analysis['net_flow'] < 0:
                inflows += abs(sybil_analysis['net_flow']) # Inflow to exchange = Dumping
                sources_used.append('Sybil Graphtheory')
        except Exception as e:
            pass

        net_flow = inflows - outflows

        # Signal logic (same thresholds as before)
        if net_flow < -10000:  # Adjusted for order book data scale
            signal = 'BUY'
            reason = f"Whale accumulation: ${abs(net_flow):,.0f} net buy pressure"
        elif net_flow > 10000:
            signal = 'SELL'
            reason = f"Whale distribution: ${net_flow:,.0f} net sell pressure"
        else:
            signal = 'NEUTRAL'
            reason = "Balanced whale activity"

        src_str = '+'.join(sources_used) if sources_used else 'None'
        reason += f" [{src_str}]"

        return {
            'net_flow_usd': round(net_flow, 2),
            'inflows_usd': round(inflows, 2),
            'outflows_usd': round(outflows, 2),
            'signal': signal,
            'reason': reason,
            'whale_count': whale_count,
            'sources': sources_used,
            'period_hours': hours
        }

    def get_accumulation_score(self, symbol: str = 'btc') -> dict:
        """
        Calculate accumulation/distribution score.
        Score: -100 (heavy distribution) to +100 (heavy accumulation)
        """
        flow = self.analyze_flow(symbol, 24)

        net = flow['net_flow_usd']
        total = abs(flow['inflows_usd']) + abs(flow['outflows_usd'])

        # Normalize to -100..+100
        if total > 0:
            score = (flow['outflows_usd'] - flow['inflows_usd']) / total * 100
        else:
            score = 0

        if score > 20:
            phase = 'ACCUMULATION'
        elif score < -20:
            phase = 'DISTRIBUTION'
        else:
            phase = 'NEUTRAL'

        return {
            'score': round(score, 1),
            'phase': phase,
            'flow_24h': flow,
            'sources': flow.get('sources', [])
        }

    def should_trade(self, symbol: str, side: str) -> dict:
        """
        Check if whale activity supports the trade.
        """
        base = symbol.split('/')[0].lower()
        accumulation = self.get_accumulation_score(base)

        aligned = True
        reason = ""

        if side == 'BUY':
            if accumulation['phase'] == 'DISTRIBUTION':
                aligned = False
                reason = f"Whale distribution active (score: {accumulation['score']})"
            elif accumulation['phase'] == 'ACCUMULATION':
                reason = f"Whale accumulation supports buy (score: {accumulation['score']})"
            else:
                reason = f"Neutral whale activity (score: {accumulation['score']})"
        elif side == 'SELL':
            if accumulation['phase'] == 'ACCUMULATION':
                aligned = False
                reason = f"Whale accumulation opposes sell (score: {accumulation['score']})"

        return {
            'aligned': aligned,
            'reason': reason,
            'accumulation': accumulation
        }

    # ================================================================
    # UTILITY
    # ================================================================

    def _get_btc_price(self) -> float:
        """Get current BTC price (cached)."""
        cached = self._get_cache('btc_price')
        if cached:
            return cached
        try:
            resp = requests.get(
                f"{self.blockchain_url}/ticker", timeout=5
            )
            price = resp.json().get('USD', {}).get('last', 60000)
            self._set_cache('btc_price', price)
            return price
        except Exception:
            return 60000  # Fallback

    def _get_eth_price(self) -> float:
        """Get current ETH price (cached)."""
        cached = self._get_cache('eth_price')
        if cached:
            return cached
        try:
            resp = requests.get(
                "https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd",
                timeout=5
            )
            price = resp.json().get('ethereum', {}).get('usd', 3000)
            self._set_cache('eth_price', price)
            return price
        except Exception:
            return 3000  # Fallback

    def _get_cache(self, key: str):
        """Get cached value if not expired."""
        entry = self._cache.get(key)
        if entry and (time.time() - entry['ts']) < self._cache_ttl:
            return entry['data']
        return None

    def _set_cache(self, key: str, data):
        """Store value in cache."""
        self._cache[key] = {'data': data, 'ts': time.time()}
