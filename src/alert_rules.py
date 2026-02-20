"""
Custom Alert Rules Engine
Create if-then rules for automated trading actions.
"""
import json
from datetime import datetime, timedelta
from typing import Callable, Dict, List


class AlertRule:
    """
    Represents a single alert rule.
    """
    
    def __init__(self, rule_id: str, name: str, condition: dict, action: dict):
        self.id = rule_id
        self.name = name
        self.condition = condition
        self.action = action
        self.enabled = True
        self.triggered_count = 0
        self.last_triggered = None
        self.cooldown_minutes = 5
    
    def can_trigger(self) -> bool:
        """
        Check if rule can trigger (respecting cooldown).
        """
        if not self.enabled:
            return False
        
        if self.last_triggered:
            elapsed = (datetime.now() - self.last_triggered).total_seconds() / 60
            if elapsed < self.cooldown_minutes:
                return False
        
        return True
    
    def mark_triggered(self):
        """
        Mark rule as triggered.
        """
        self.triggered_count += 1
        self.last_triggered = datetime.now()


class AlertRulesEngine:
    """
    Engine for custom if-then trading rules.
    Features:
    - Price-based triggers
    - Time-based triggers
    - Compound conditions
    - Custom actions
    """
    
    def __init__(self, exchange=None, telegram=None):
        self.exchange = exchange
        self.telegram = telegram
        
        self.rules: Dict[str, AlertRule] = {}
        
        # Price cache for condition evaluation
        self.prices = {}
        
        # Action handlers
        self.action_handlers = {
            'BUY': self._action_buy,
            'SELL': self._action_sell,
            'CLOSE': self._action_close,
            'ALERT': self._action_alert,
            'PAUSE': self._action_pause,
            'RESUME': self._action_resume
        }
    
    def add_rule(self, name: str, condition: dict, action: dict, 
                 cooldown_minutes: int = 5) -> str:
        """
        Add a new alert rule.
        
        Condition format:
        {
            'type': 'PRICE_DROP' | 'PRICE_SPIKE' | 'TIME' | 'COMPOUND',
            'symbol': 'BTC/USDT',
            'threshold': 0.05,  # 5%
            'time': '18:00'  # For TIME type
        }
        
        Action format:
        {
            'type': 'BUY' | 'SELL' | 'CLOSE' | 'ALERT' | 'PAUSE' | 'RESUME',
            'symbol': 'ETH/USDT',
            'amount_pct': 0.1,  # 10% of balance
            'message': 'Custom alert message'
        }
        """
        rule_id = f"rule_{len(self.rules) + 1}_{datetime.now().strftime('%H%M%S')}"
        
        rule = AlertRule(rule_id, name, condition, action)
        rule.cooldown_minutes = cooldown_minutes
        
        self.rules[rule_id] = rule
        return rule_id
    
    def remove_rule(self, rule_id: str):
        """
        Remove a rule.
        """
        if rule_id in self.rules:
            del self.rules[rule_id]
    
    def enable_rule(self, rule_id: str, enabled: bool = True):
        """
        Enable or disable a rule.
        """
        if rule_id in self.rules:
            self.rules[rule_id].enabled = enabled
    
    def update_price(self, symbol: str, price: float):
        """
        Update price cache.
        """
        if symbol not in self.prices:
            self.prices[symbol] = {'current': price, 'history': []}
        
        self.prices[symbol]['history'].append({
            'price': price,
            'time': datetime.now()
        })
        
        # Keep only last hour
        cutoff = datetime.now() - timedelta(hours=1)
        self.prices[symbol]['history'] = [
            p for p in self.prices[symbol]['history'] if p['time'] > cutoff
        ]
        self.prices[symbol]['current'] = price
    
    def evaluate_condition(self, condition: dict) -> bool:
        """
        Evaluate a condition.
        """
        cond_type = condition.get('type')
        
        if cond_type == 'PRICE_DROP':
            return self._eval_price_change(condition, is_drop=True)
        
        elif cond_type == 'PRICE_SPIKE':
            return self._eval_price_change(condition, is_drop=False)
        
        elif cond_type == 'PRICE_ABOVE':
            symbol = condition.get('symbol')
            threshold = condition.get('threshold')
            current = self.prices.get(symbol, {}).get('current', 0)
            return current > threshold
        
        elif cond_type == 'PRICE_BELOW':
            symbol = condition.get('symbol')
            threshold = condition.get('threshold')
            current = self.prices.get(symbol, {}).get('current', 0)
            return current < threshold
        
        elif cond_type == 'TIME':
            target_time = condition.get('time')  # "HH:MM" format
            now = datetime.now().strftime('%H:%M')
            return now == target_time
        
        elif cond_type == 'COMPOUND':
            sub_conditions = condition.get('conditions', [])
            operator = condition.get('operator', 'AND')
            
            results = [self.evaluate_condition(c) for c in sub_conditions]
            
            if operator == 'AND':
                return all(results)
            elif operator == 'OR':
                return any(results)
        
        return False
    
    def _eval_price_change(self, condition: dict, is_drop: bool) -> bool:
        """
        Evaluate price change condition.
        """
        symbol = condition.get('symbol')
        threshold = condition.get('threshold', 0.05)
        minutes = condition.get('minutes', 60)
        
        if symbol not in self.prices:
            return False
        
        history = self.prices[symbol]['history']
        current = self.prices[symbol]['current']
        
        cutoff = datetime.now() - timedelta(minutes=minutes)
        relevant = [p for p in history if p['time'] > cutoff]
        
        if not relevant:
            return False
        
        reference = relevant[0]['price']
        change = (current - reference) / reference
        
        if is_drop:
            return change <= -threshold
        else:
            return change >= threshold
    
    def execute_action(self, action: dict) -> dict:
        """
        Execute an action.
        """
        action_type = action.get('type')
        
        if action_type in self.action_handlers:
            return self.action_handlers[action_type](action)
        
        return {'error': f'Unknown action type: {action_type}'}
    
    def _action_buy(self, action: dict) -> dict:
        """
        Execute buy action.
        """
        symbol = action.get('symbol')
        amount_pct = action.get('amount_pct', 0.1)
        
        return {
            'action': 'BUY',
            'symbol': symbol,
            'amount_pct': amount_pct,
            'status': 'QUEUED'
        }
    
    def _action_sell(self, action: dict) -> dict:
        """
        Execute sell action.
        """
        symbol = action.get('symbol')
        
        return {
            'action': 'SELL',
            'symbol': symbol,
            'status': 'QUEUED'
        }
    
    def _action_close(self, action: dict) -> dict:
        """
        Close all positions.
        """
        symbol = action.get('symbol', 'ALL')
        
        return {
            'action': 'CLOSE',
            'symbol': symbol,
            'status': 'QUEUED'
        }
    
    def _action_alert(self, action: dict) -> dict:
        """
        Send alert notification.
        """
        message = action.get('message', 'Rule triggered!')
        
        if self.telegram:
            self.telegram.send(message)
        
        return {
            'action': 'ALERT',
            'message': message,
            'status': 'SENT'
        }
    
    def _action_pause(self, action: dict) -> dict:
        """
        Pause trading.
        """
        return {
            'action': 'PAUSE',
            'status': 'EXECUTED'
        }
    
    def _action_resume(self, action: dict) -> dict:
        """
        Resume trading.
        """
        return {
            'action': 'RESUME',
            'status': 'EXECUTED'
        }
    
    def check_all_rules(self) -> List[dict]:
        """
        Check all rules and execute triggered actions.
        """
        triggered = []
        
        for rule_id, rule in self.rules.items():
            if not rule.can_trigger():
                continue
            
            if self.evaluate_condition(rule.condition):
                result = self.execute_action(rule.action)
                rule.mark_triggered()
                
                triggered.append({
                    'rule_id': rule_id,
                    'rule_name': rule.name,
                    'result': result
                })
        
        return triggered
    
    def get_all_rules(self) -> List[dict]:
        """
        Get all rules with status.
        """
        return [{
            'id': r.id,
            'name': r.name,
            'condition': r.condition,
            'action': r.action,
            'enabled': r.enabled,
            'triggered_count': r.triggered_count,
            'last_triggered': r.last_triggered.isoformat() if r.last_triggered else None
        } for r in self.rules.values()]
    
    def create_preset_rules(self):
        """
        Create common preset rules.
        """
        # BTC drops 5% -> Send alert
        self.add_rule(
            name="BTC Flash Drop Alert",
            condition={
                'type': 'PRICE_DROP',
                'symbol': 'BTC/USDT',
                'threshold': 0.05,
                'minutes': 60
            },
            action={
                'type': 'ALERT',
                'message': '⚠️ BTC dropped 5% in the last hour!'
            }
        )
        
        # End of day -> Close all
        self.add_rule(
            name="End of Day Close",
            condition={
                'type': 'TIME',
                'time': '23:55'
            },
            action={
                'type': 'CLOSE',
                'symbol': 'ALL'
            }
        )
