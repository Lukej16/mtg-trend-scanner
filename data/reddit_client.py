"""
Reddit client for fetching trending MTG posts.
Uses Reddit's public JSON endpoints - no API key needed.
Falls back to PRAW if API credentials are configured.
"""

import requests
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import config

HEADERS = {
    "User-Agent": "MTGTrendScanner/1.0 (content research tool)"
}


def _fetch_subreddit_json(subreddit, sort="hot", limit=10, time_filter=None):
    """Fetch posts from a subreddit using Reddit's public JSON endpoint."""
    url = f"https://www.reddit.com/r/{subreddit}/{sort}.json"
    params = {"limit": limit, "raw_json": 1}
    if time_filter:
        params["t"] = time_filter

    try:
        resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
        if resp.status_code != 200:
            return []
        data = resp.json()
        posts = []
        for child in data.get("data", {}).get("children", []):
            post = child.get("data", {})
            score = post.get("score", 0)
            num_comments = post.get("num_comments", 0)
            posts.append({
                "title": post.get("title", ""),
                "subreddit": subreddit,
                "score": score,
                "num_comments": num_comments,
                "url": f"https://reddit.com{post.get('permalink', '')}",
                "created": datetime.fromtimestamp(
                    post.get("created_utc", 0)
                ).strftime("%Y-%m-%d %H:%M"),
                "flair": post.get("link_flair_text") or "",
                "is_self": post.get("is_self", False),
                "upvote_ratio": post.get("upvote_ratio", 0),
                "engagement": score + num_comments * 2,
            })
        return posts
    except Exception:
        return []


def get_trending_posts(limit_per_sub=10):
    """
    Get the hottest posts across all configured MTG subreddits.
    Returns a list of dicts sorted by engagement (highest first).
    """
    all_posts = []
    for sub_name in config.MTG_SUBREDDITS:
        posts = _fetch_subreddit_json(sub_name, sort="hot", limit=limit_per_sub)
        all_posts.extend(posts)

    all_posts.sort(key=lambda x: x["engagement"], reverse=True)
    return all_posts


def get_rising_posts(limit_per_sub=5):
    """Get rising posts - these are trending NOW and could be content opportunities."""
    all_posts = []
    for sub_name in config.MTG_SUBREDDITS:
        posts = _fetch_subreddit_json(sub_name, sort="rising", limit=limit_per_sub)
        all_posts.extend(posts)

    all_posts.sort(key=lambda x: x["engagement"], reverse=True)
    return all_posts


def get_top_posts_this_week(limit_per_sub=10):
    """Get top posts from the past week - shows what content resonated."""
    all_posts = []
    for sub_name in config.MTG_SUBREDDITS:
        posts = _fetch_subreddit_json(
            sub_name, sort="top", limit=limit_per_sub, time_filter="week"
        )
        all_posts.extend(posts)

    all_posts.sort(key=lambda x: x["engagement"], reverse=True)
    return all_posts
