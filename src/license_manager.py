import hashlib
import os
from src.config import get_env

class LicenseManager:
    """
    Manages commercial tiers and feature gating for the bot.
    Tiers: 'FREE', 'PRO', 'ENTERPRISE'
    """
    
    TIERS = {
        'FREE': {
            'level': 2,
            'max_pairs': 9999,
            'allowed_pairs': 'ALL',
            'features': ['SMC', 'MTF_FILTER', 'SENTIMENT', 'HARMONICS', 'LINREG', 'VOL_PROFILE', 'PATTERNS', 'VOLUME', 'SNR', 'ASTRO', 'TELEGRAM'],
            'restricted_features': []
        },
        'PRO': {
            'level': 1,
            'max_pairs': 999,
            'allowed_pairs': 'ALL',
            'features': ['SMC', 'MTF_FILTER', 'SENTIMENT', 'HARMONICS', 'LINREG', 'VOL_PROFILE', 'TELEGRAM'],
            'restricted_features': ['ASTRO']
        },
        'ENTERPRISE': {
            'level': 2,
            'max_pairs': 999,
            'allowed_pairs': 'ALL',
            'features': ['SMC', 'MTF_FILTER', 'SENTIMENT', 'HARMONICS', 'LINREG', 'VOL_PROFILE', 'TELEGRAM', 'ASTRO'],
            'restricted_features': []
        }
    }

    def __init__(self):
        self.license_key = get_env('LICENSE_KEY', 'FREE-TRIAL-KEY')
        self.tier_name = self._validate_license()
        self.config = self.TIERS[self.tier_name]

    def _validate_license(self):
        """
        Simple validation logic. 
        In production, this would call a remote server or check an encrypted hash.
        """
        if self.license_key.startswith('PRO-'):
            return 'PRO'
        elif self.license_key.startswith('ENT-'):
            return 'ENTERPRISE'
        else:
            return 'FREE'

    def is_feature_enabled(self, feature_name):
        """Checks if a specific feature is enabled for the current tier."""
        return feature_name.upper() in self.config['features']

    def get_tier(self):
        return self.tier_name

    def get_max_pairs(self):
        return self.config['max_pairs']

    def is_pair_allowed(self, symbol):
        if self.config['allowed_pairs'] == 'ALL':
            return True
        return symbol.upper() in self.config['allowed_pairs']
