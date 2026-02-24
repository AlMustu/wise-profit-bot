"""
User Manager
Handles user accounts, API key storage (encrypted), and tier management.
"""
import os
import json
import time
import sqlite3
import hashlib
from datetime import datetime

# Try importing Fernet for encryption
try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("[USER_MGR] cryptography not installed. API keys will be stored base64-encoded (not encrypted).")

import base64


class UserManager:
    """Manages user accounts, API keys, and subscription tiers."""

    def __init__(self, db_path=None):
        self.db_path = db_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'data', 'users.db'
        )
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        # Encryption key for API keys
        self._fernet = self._init_encryption()

        # Initialize database
        self._init_db()

    def _init_encryption(self):
        """Initialize Fernet encryption for API key storage."""
        if not CRYPTO_AVAILABLE:
            return None

        key = os.environ.get('ENCRYPTION_KEY')
        if not key:
            # Generate and save key if not exists
            key_path = os.path.join(os.path.dirname(self.db_path), '.encryption_key')
            if os.path.exists(key_path):
                with open(key_path, 'r') as f:
                    key = f.read().strip()
            else:
                key = Fernet.generate_key().decode()
                with open(key_path, 'w') as f:
                    f.write(key)
                print("[USER_MGR] ⚠️ Generated new encryption key. Save ENCRYPTION_KEY env var for production!")

        try:
            return Fernet(key.encode() if isinstance(key, str) else key)
        except Exception as e:
            print(f"[USER_MGR] Encryption init error: {e}")
            return None

    def _init_db(self):
        """Create user tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute('''CREATE TABLE IF NOT EXISTS users (
            uid TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            display_name TEXT,
            photo_url TEXT,
            provider TEXT DEFAULT 'email',
            tier TEXT DEFAULT 'free',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            last_login TEXT DEFAULT CURRENT_TIMESTAMP,
            settings TEXT DEFAULT '{}'
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS user_api_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid TEXT NOT NULL,
            exchange TEXT NOT NULL,
            api_key_encrypted TEXT NOT NULL,
            api_secret_encrypted TEXT NOT NULL,
            passphrase_encrypted TEXT,
            is_testnet INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (uid) REFERENCES users(uid),
            UNIQUE(uid, exchange)
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS user_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid TEXT NOT NULL,
            symbol TEXT NOT NULL,
            side TEXT NOT NULL,
            amount REAL,
            price REAL,
            pnl REAL DEFAULT 0,
            status TEXT DEFAULT 'open',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            closed_at TEXT,
            FOREIGN KEY (uid) REFERENCES users(uid)
        )''')

        conn.commit()
        conn.close()
        print("[USER_MGR] ✅ Database initialized")

    def _encrypt(self, plaintext):
        """Encrypt a string."""
        if not plaintext:
            return ''
        if self._fernet:
            return self._fernet.encrypt(plaintext.encode()).decode()
        # Fallback: base64 (NOT secure, for dev only)
        return base64.b64encode(plaintext.encode()).decode()

    def _decrypt(self, ciphertext):
        """Decrypt a string."""
        if not ciphertext:
            return ''
        if self._fernet:
            return self._fernet.decrypt(ciphertext.encode()).decode()
        return base64.b64decode(ciphertext.encode()).decode()

    # ============ USER CRUD ============

    def create_or_update_user(self, uid, email, display_name='', photo_url='', provider='email'):
        """Create a new user or update existing user on login."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        now = datetime.utcnow().isoformat()

        c.execute('''INSERT INTO users (uid, email, display_name, photo_url, provider, last_login)
                     VALUES (?, ?, ?, ?, ?, ?)
                     ON CONFLICT(uid) DO UPDATE SET
                        display_name = COALESCE(excluded.display_name, display_name),
                        photo_url = COALESCE(excluded.photo_url, photo_url),
                        last_login = excluded.last_login
                  ''', (uid, email, display_name, photo_url, provider, now))

        conn.commit()
        conn.close()
        return self.get_user(uid)

    def get_user(self, uid):
        """Get user by UID."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        c.execute('SELECT * FROM users WHERE uid = ?', (uid,))
        row = c.fetchone()
        conn.close()

        if row:
            user = dict(row)
            user['settings'] = json.loads(user.get('settings', '{}'))
            user['has_api_keys'] = self.has_api_keys(uid)
            return user
        return None

    def update_user_tier(self, uid, tier):
        """Update user subscription tier."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('UPDATE users SET tier = ? WHERE uid = ?', (tier, uid))
        conn.commit()
        conn.close()

    def update_user_settings(self, uid, settings):
        """Update user settings."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('UPDATE users SET settings = ? WHERE uid = ?', (json.dumps(settings), uid))
        conn.commit()
        conn.close()

    # ============ API KEY MANAGEMENT ============

    def save_api_keys(self, uid, exchange, api_key, api_secret, passphrase=None, is_testnet=False):
        """Save encrypted exchange API keys."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute('''INSERT INTO user_api_keys (uid, exchange, api_key_encrypted, api_secret_encrypted, passphrase_encrypted, is_testnet)
                     VALUES (?, ?, ?, ?, ?, ?)
                     ON CONFLICT(uid, exchange) DO UPDATE SET
                        api_key_encrypted = excluded.api_key_encrypted,
                        api_secret_encrypted = excluded.api_secret_encrypted,
                        passphrase_encrypted = excluded.passphrase_encrypted,
                        is_testnet = excluded.is_testnet,
                        created_at = CURRENT_TIMESTAMP
                  ''', (
            uid, exchange,
            self._encrypt(api_key),
            self._encrypt(api_secret),
            self._encrypt(passphrase) if passphrase else None,
            1 if is_testnet else 0
        ))

        conn.commit()
        conn.close()
        return True

    def get_api_keys(self, uid, exchange='binance'):
        """Get decrypted API keys for a user."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        c.execute('SELECT * FROM user_api_keys WHERE uid = ? AND exchange = ?', (uid, exchange))
        row = c.fetchone()
        conn.close()

        if row:
            return {
                'exchange': row['exchange'],
                'api_key': self._decrypt(row['api_key_encrypted']),
                'api_secret': self._decrypt(row['api_secret_encrypted']),
                'passphrase': self._decrypt(row['passphrase_encrypted']) if row['passphrase_encrypted'] else None,
                'is_testnet': bool(row['is_testnet'])
            }
        return None

    def has_api_keys(self, uid):
        """Check if user has API keys stored."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM user_api_keys WHERE uid = ?', (uid,))
        count = c.fetchone()[0]
        conn.close()
        return count > 0

    def delete_api_keys(self, uid, exchange='binance'):
        """Delete API keys for a user."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('DELETE FROM user_api_keys WHERE uid = ? AND exchange = ?', (uid, exchange))
        conn.commit()
        conn.close()

    # ============ TIER HELPERS ============

    def get_tier_limits(self, uid):
        """Get the limits and allowed features for a user's tier."""
        user = self.get_user(uid)
        tier = user.get('tier', 'free') if user else 'free'
        
        # Premium Tier
        if tier == 'premium':
            return {
                'tier': 'premium',
                'max_bots': float('inf'),
                'allowed_pairs': None, # All pairs allowed
                'features': ['live_trading', 'manual_scan', 'backtest_engine', 'quant_models', 'api_keys']
            }
            
        # Free Tier (Default)
        return {
            'tier': 'free',
            'max_bots': 1,
            'allowed_pairs': ['BTC/USDT', 'ETH/USDT', 'BTC/BUSD', 'ETH/BUSD'],
            'features': ['demo_trading', 'macro_monitor', 'module_health']
        }

    def get_allowed_pairs(self, uid):
        """Get trading pairs allowed for user's tier."""
        limits = self.get_tier_limits(uid)
        return limits['allowed_pairs']
    def is_pair_allowed(self, uid, pair):
        """Check if a trading pair is allowed for the user."""
        allowed = self.get_allowed_pairs(uid)
        if allowed is None:
            return True  # Premium: all pairs
        return pair in allowed

    def get_user_stats(self, uid):
        """Get trading stats for a user."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute('''SELECT
            COUNT(*) as total_trades,
            SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as wins,
            SUM(pnl) as total_pnl,
            SUM(CASE WHEN side = 'BUY' AND status = 'open' THEN 1 ELSE 0 END) as open_positions
        FROM user_trades WHERE uid = ?''', (uid,))

        row = c.fetchone()
        conn.close()

        total = row[0] or 0
        wins = row[1] or 0

        return {
            'total_trades': total,
            'win_rate': round(wins / total * 100, 1) if total > 0 else 0,
            'total_pnl': round(row[2] or 0, 2),
            'open_positions': row[3] or 0
        }
