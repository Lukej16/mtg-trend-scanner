"""
Scryfall API client for MTG card data and prices.
Scryfall is free and requires no API key.
Docs: https://scryfall.com/docs/api
"""

import time
import json
import os
import requests
import pandas as pd
from datetime import datetime, timedelta

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".cache")
SCRYFALL_BASE = "https://api.scryfall.com"
REQUEST_DELAY = 0.1  # 100ms between requests per Scryfall guidelines


def _ensure_cache_dir():
    os.makedirs(CACHE_DIR, exist_ok=True)


def _cache_path(name):
    _ensure_cache_dir()
    return os.path.join(CACHE_DIR, f"{name}.json")


def _read_cache(name, max_age_hours=6):
    """Read cached data if it exists and is fresh enough."""
    path = _cache_path(name)
    if not os.path.exists(path):
        return None
    modified = datetime.fromtimestamp(os.path.getmtime(path))
    if datetime.now() - modified > timedelta(hours=max_age_hours):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_cache(name, data):
    """Write data to cache."""
    path = _cache_path(name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)


def search_cards(query, limit=20):
    """Search for cards by name or text."""
    time.sleep(REQUEST_DELAY)
    resp = requests.get(
        f"{SCRYFALL_BASE}/cards/search",
        params={"q": query, "order": "released", "dir": "desc"},
        timeout=15,
    )
    if resp.status_code != 200:
        return []
    data = resp.json()
    cards = data.get("data", [])[:limit]
    return [_parse_card(c) for c in cards]


def get_format_staples(format_name, limit=30):
    """Get popular/staple cards for a given format."""
    cache_key = f"staples_{format_name}"
    cached = _read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    time.sleep(REQUEST_DELAY)
    query = f"f:{format_name} usd>1"
    resp = requests.get(
        f"{SCRYFALL_BASE}/cards/search",
        params={"q": query, "order": "edhrec", "dir": "desc"},
        timeout=15,
    )
    if resp.status_code != 200:
        return []
    data = resp.json()
    cards = [_parse_card(c) for c in data.get("data", [])[:limit]]
    _write_cache(cache_key, cards)
    return cards


def get_new_releases(days=14, limit=30):
    """Get recently released/spoiled cards."""
    cache_key = "new_releases"
    cached = _read_cache(cache_key, max_age_hours=6)
    if cached:
        return cached

    date_str = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    time.sleep(REQUEST_DELAY)
    resp = requests.get(
        f"{SCRYFALL_BASE}/cards/search",
        params={
            "q": f"date>={date_str}",
            "order": "released",
            "dir": "desc",
            "unique": "cards",
        },
        timeout=15,
    )
    if resp.status_code != 200:
        return []
    data = resp.json()
    cards = [_parse_card(c) for c in data.get("data", [])[:limit]]
    _write_cache(cache_key, cards)
    return cards


def get_expensive_cards(format_name=None, limit=30):
    """Get the most expensive cards, optionally filtered by format."""
    cache_key = f"expensive_{format_name or 'all'}"
    cached = _read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    query = "usd>5"
    if format_name:
        query = f"f:{format_name} {query}"

    time.sleep(REQUEST_DELAY)
    resp = requests.get(
        f"{SCRYFALL_BASE}/cards/search",
        params={"q": query, "order": "usd", "dir": "desc"},
        timeout=15,
    )
    if resp.status_code != 200:
        return []
    data = resp.json()
    cards = [_parse_card(c) for c in data.get("data", [])[:limit]]
    _write_cache(cache_key, cards)
    return cards


def get_random_commander():
    """Get a random legendary creature for content ideas."""
    time.sleep(REQUEST_DELAY)
    resp = requests.get(
        f"{SCRYFALL_BASE}/cards/random",
        params={"q": "is:commander"},
        timeout=15,
    )
    if resp.status_code != 200:
        return None
    return _parse_card(resp.json())


def _parse_card(card_data):
    """Extract useful fields from a Scryfall card object."""
    prices = card_data.get("prices", {})
    image_uris = card_data.get("image_uris", {})
    # Handle double-faced cards
    if not image_uris and card_data.get("card_faces"):
        image_uris = card_data["card_faces"][0].get("image_uris", {})

    return {
        "name": card_data.get("name", "Unknown"),
        "set_name": card_data.get("set_name", ""),
        "set_code": card_data.get("set", ""),
        "type_line": card_data.get("type_line", ""),
        "oracle_text": card_data.get("oracle_text", ""),
        "mana_cost": card_data.get("mana_cost", ""),
        "rarity": card_data.get("rarity", ""),
        "price_usd": prices.get("usd"),
        "price_usd_foil": prices.get("usd_foil"),
        "edhrec_rank": card_data.get("edhrec_rank"),
        "image_url": image_uris.get("normal", ""),
        "image_small": image_uris.get("small", ""),
        "scryfall_url": card_data.get("scryfall_uri", ""),
        "released_at": card_data.get("released_at", ""),
        "legalities": card_data.get("legalities", {}),
    }
