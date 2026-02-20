"""
Exchange Health Monitor
Track exchange status and auto-failover.
"""
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List
import threading


class ExchangeHealthMonitor:
    """
    Monitor exchange health and reliability.
    Features:
    - Latency tracking
    - API health monitoring
    - Auto-failover on issues
    """
    
    def __init__(self, exchanges: List = None):
        self.exchanges = exchanges or []
        
        # Health data
        self.health_data: Dict[str, dict] = {}
        
        # Settings
        self.latency_threshold_ms = 2000
        self.error_threshold = 5
        self.check_interval = 60  # seconds
        
        # Running state
        self.monitoring = False
        self.monitor_thread = None
    
    def add_exchange(self, exchange, name: str = None):
        """
        Add exchange to monitor.
        """
        name = name or exchange.id
        
        self.exchanges.append({
            'name': name,
            'exchange': exchange
        })
        
        self.health_data[name] = {
            'status': 'UNKNOWN',
            'latency_ms': 0,
            'error_count': 0,
            'last_check': None,
            'history': []
        }
    
    def check_health(self, exchange_name: str) -> dict:
        """
        Check health of a single exchange.
        """
        exchange_data = next((e for e in self.exchanges if e['name'] == exchange_name), None)
        
        if not exchange_data:
            return {'error': 'Exchange not found'}
        
        exchange = exchange_data['exchange']
        
        try:
            # Time the request
            start = time.time()
            
            # Simple API call
            exchange.fetch_ticker('BTC/USDT')
            
            latency = (time.time() - start) * 1000  # ms
            
            # Update health data
            health = self.health_data[exchange_name]
            health['latency_ms'] = round(latency, 2)
            health['last_check'] = datetime.now().isoformat()
            
            # Determine status
            if latency > self.latency_threshold_ms:
                health['status'] = 'SLOW'
            else:
                health['status'] = 'HEALTHY'
                health['error_count'] = 0
            
            # Add to history
            health['history'].append({
                'time': datetime.now().isoformat(),
                'latency': latency,
                'status': 'OK'
            })
            health['history'] = health['history'][-100:]  # Keep last 100
            
            return {
                'exchange': exchange_name,
                'status': health['status'],
                'latency_ms': health['latency_ms']
            }
            
        except Exception as e:
            health = self.health_data[exchange_name]
            health['error_count'] += 1
            health['last_check'] = datetime.now().isoformat()
            
            if health['error_count'] >= self.error_threshold:
                health['status'] = 'DOWN'
            else:
                health['status'] = 'DEGRADED'
            
            health['history'].append({
                'time': datetime.now().isoformat(),
                'error': str(e),
                'status': 'ERROR'
            })
            
            return {
                'exchange': exchange_name,
                'status': health['status'],
                'error': str(e),
                'error_count': health['error_count']
            }
    
    def check_all(self) -> List[dict]:
        """
        Check health of all exchanges.
        """
        results = []
        
        for exchange_data in self.exchanges:
            result = self.check_health(exchange_data['name'])
            results.append(result)
        
        return results
    
    def get_best_exchange(self) -> str:
        """
        Get the healthiest exchange.
        """
        healthy = []
        
        for name, health in self.health_data.items():
            if health['status'] == 'HEALTHY':
                healthy.append((name, health['latency_ms']))
        
        if not healthy:
            # Return any that's not DOWN
            for name, health in self.health_data.items():
                if health['status'] != 'DOWN':
                    return name
            return None
        
        # Return lowest latency
        return min(healthy, key=lambda x: x[1])[0]
    
    def should_failover(self, current_exchange: str) -> dict:
        """
        Check if should failover to different exchange.
        """
        if current_exchange not in self.health_data:
            return {'failover': False}
        
        current_health = self.health_data[current_exchange]
        
        if current_health['status'] in ['DOWN', 'DEGRADED']:
            best = self.get_best_exchange()
            
            if best and best != current_exchange:
                return {
                    'failover': True,
                    'from': current_exchange,
                    'to': best,
                    'reason': f"Current exchange status: {current_health['status']}"
                }
        
        return {'failover': False, 'current_status': current_health['status']}
    
    def start_monitoring(self):
        """
        Start continuous monitoring.
        """
        if self.monitoring:
            return
        
        self.monitoring = True
        
        def monitor():
            while self.monitoring:
                self.check_all()
                time.sleep(self.check_interval)
        
        self.monitor_thread = threading.Thread(target=monitor, daemon=True)
        self.monitor_thread.start()
        print("[HEALTH] Exchange monitoring started")
    
    def stop_monitoring(self):
        """
        Stop monitoring.
        """
        self.monitoring = False
    
    def get_health_summary(self) -> dict:
        """
        Get health summary of all exchanges.
        """
        summary = {
            'checked_at': datetime.now().isoformat(),
            'exchanges': []
        }
        
        for name, health in self.health_data.items():
            summary['exchanges'].append({
                'name': name,
                'status': health['status'],
                'latency_ms': health['latency_ms'],
                'error_count': health['error_count'],
                'last_check': health['last_check']
            })
        
        # Overall status
        statuses = [h['status'] for h in self.health_data.values()]
        
        if all(s == 'HEALTHY' for s in statuses):
            summary['overall'] = 'ALL_HEALTHY'
        elif any(s == 'DOWN' for s in statuses):
            summary['overall'] = 'PARTIAL_OUTAGE'
        else:
            summary['overall'] = 'DEGRADED'
        
        return summary
    
    def get_latency_history(self, exchange_name: str) -> List[dict]:
        """
        Get latency history for an exchange.
        """
        if exchange_name not in self.health_data:
            return []
        
        return self.health_data[exchange_name]['history'][-50:]
