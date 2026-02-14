"""
Configuration for MTG Trend Scanner.
Fill in your API keys below. See README.md for instructions on getting each key.
Copy this file to config.py and fill in your values:
    cp config.example.py config.py
"""

# --- Reddit API ---
# Get these at: https://www.reddit.com/prefs/apps (create a "script" app)
REDDIT_CLIENT_ID = ""
REDDIT_CLIENT_SECRET = ""
REDDIT_USER_AGENT = "MTGTrendScanner/1.0"

# --- YouTube Data API ---
# Get this at: https://console.cloud.google.com (enable YouTube Data API v3)
YOUTUBE_API_KEY = ""

# --- Anthropic (Claude) API ---
# Get this at: https://console.anthropic.com
ANTHROPIC_API_KEY = ""

# --- Subreddits to scan ---
MTG_SUBREDDITS = [
    "magicTCG",
    "mtgfinance",
    "EDH",
    "ModernMagic",
    "PioneerMTG",
    "CompetitiveEDH",
    "MagicArena",
    "Pauper",
]

# --- MTG Formats to track ---
MTG_FORMATS = [
    "standard",
    "modern",
    "pioneer",
    "legacy",
    "commander",
    "pauper",
    "vintage",
]
