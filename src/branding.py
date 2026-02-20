"""
Centralized Branding & UI Configuration for the Commercial Suite
Supports dynamic theming and white-label customization.
"""
import os
from datetime import datetime

# ============================================================================
# BRANDING CONSTANTS
# ============================================================================

BOT_NAME = "Wise Profit"
BOT_SYMBOL = "🌌"
BOT_TAGLINE = "Institutional Grade Intelligence in your Pocket"
BOT_VERSION = "2.0.0"
BOT_BUILD = "CENTURY"  # 100+ modules

APP_TITLE = f"{BOT_SYMBOL} {BOT_NAME} Terminal"
COMPANY_NAME = "Wise Profit Quant Labs"
COPYRIGHT_YEAR = datetime.now().year

# ============================================================================
# THEME CONFIGURATION
# ============================================================================

THEMES = {
    "dark": {
        "name": "Dark Mode",
        "primary": "#00d4ff",      # Cyan accent
        "secondary": "#8a2be2",    # Purple accent
        "background": "#0a0a1a",   # Deep dark
        "surface": "#1a1a2e",      # Card background
        "success": "#00ff88",      # Green
        "warning": "#ffa502",      # Orange
        "danger": "#ff006e",       # Red
        "text_primary": "#ffffff",
        "text_secondary": "#b0b0b0",
        "border": "#333366"
    },
    "bloomberg": {
        "name": "Bloomberg Terminal",
        "primary": "#FF9900",      # Bloomberg Orange
        "secondary": "#00AAFF",    # Bloomberg Blue
        "background": "#000000",
        "surface": "#1a1a1a",
        "success": "#00FF00",
        "warning": "#FFFF00",
        "danger": "#FF0000",
        "text_primary": "#FF9900",
        "text_secondary": "#888888",
        "border": "#333333"
    },
    "institutional": {
        "name": "Institutional Gold",
        "primary": "#C5A059",      # Gold
        "secondary": "#2C3E50",    # Dark blue
        "background": "#1a1a2e",
        "surface": "#2d2d44",
        "success": "#27ae60",
        "warning": "#f39c12",
        "danger": "#e74c3c",
        "text_primary": "#ecf0f1",
        "text_secondary": "#95a5a6",
        "border": "#34495e"
    },
    "light": {
        "name": "Light Mode",
        "primary": "#3498db",
        "secondary": "#9b59b6",
        "background": "#f5f5f5",
        "surface": "#ffffff",
        "success": "#2ecc71",
        "warning": "#e67e22",
        "danger": "#e74c3c",
        "text_primary": "#2c3e50",
        "text_secondary": "#7f8c8d",
        "border": "#bdc3c7"
    }
}

# Default theme
ACTIVE_THEME = os.getenv('UI_THEME', 'dark')

def get_theme(theme_name=None):
    """Get theme configuration by name."""
    name = theme_name or ACTIVE_THEME
    return THEMES.get(name, THEMES['dark'])

def get_css_variables(theme_name=None):
    """Generate CSS variables from theme."""
    theme = get_theme(theme_name)
    return "\n".join([
        f"  --{key.replace('_', '-')}: {value};"
        for key, value in theme.items()
        if key != 'name'
    ])

# ============================================================================
# LOGO ASCII ART
# ============================================================================

LOGO_ASCII = """
╦ ╦╦╔═╗╔═╗  ╔═╗╦═╗╔═╗╔═╗╦╔╦╗
║║║║╚═╗║╣   ╠═╝╠╦╝║ ║╠╣ ║ ║ 
╚╩╝╩╚═╝╚═╝  ╩  ╩╚═╚═╝╚  ╩ ╩ 
"""

LOGO_COMPACT = "🌌 WISE PROFIT"

# ============================================================================
# WHITE LABEL SUPPORT
# ============================================================================

class WhiteLabelConfig:
    """
    White-label configuration for resellers/partners.
    Load custom branding from environment or config file.
    """
    def __init__(self):
        self.bot_name = os.getenv('WHITELABEL_NAME', BOT_NAME)
        self.company = os.getenv('WHITELABEL_COMPANY', COMPANY_NAME)
        self.logo_url = os.getenv('WHITELABEL_LOGO', None)
        self.theme = os.getenv('WHITELABEL_THEME', 'dark')
        self.support_email = os.getenv('WHITELABEL_SUPPORT', 'support@wiseprofit.ai')
        self.website = os.getenv('WHITELABEL_WEBSITE', 'https://wiseprofit.ai')
    
    def get_branding(self):
        return {
            'name': self.bot_name,
            'company': self.company,
            'logo_url': self.logo_url,
            'theme': get_theme(self.theme),
            'support_email': self.support_email,
            'website': self.website,
            'version': BOT_VERSION,
            'build': BOT_BUILD,
            'copyright': f"© {COPYRIGHT_YEAR} {self.company}"
        }

# Singleton instance
white_label = WhiteLabelConfig()

def get_branding():
    """Get current branding configuration."""
    return white_label.get_branding()

# ============================================================================
# STARTUP BANNER
# ============================================================================

def print_banner():
    """Print startup banner to console."""
    theme = get_theme()
    print("\n" + "="*60)
    print(LOGO_ASCII)
    print(f"  {BOT_TAGLINE}")
    print(f"  Version: {BOT_VERSION} | Build: {BOT_BUILD}")
    print(f"  © {COPYRIGHT_YEAR} {COMPANY_NAME}")
    print("="*60 + "\n")
