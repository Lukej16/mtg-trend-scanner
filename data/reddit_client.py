"""
Reddit client for fetching trending MTG posts.
Uses PRAW (Python Reddit API Wrapper).
Requires Reddit API credentials in config.py.
"""

import praw
import pandas as pd
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import config


def _get_reddit():
    """Create Reddit API client."""
    if not config.REDDIT_CLIENT_ID or not config.REDDIT_CLIENT_SECRET:
        return None
    return praw.Reddit(
        client_id=config.REDDIT_CLIENT_ID,
        client_secret=config.REDDIT_CLIENT_SECRET,
        user_agent=config.REDDIT_USER_AGENT,
    )


def get_trending_posts(limit_per_sub=10):
    """
    Get the hottest posts across all configured MTG subreddits.
    Returns a list of dicts sorted by score (highest first).
    """
    reddit = _get_reddit()
    if reddit is None:
        return _get_demo_data()

    all_posts = []
    for sub_name in config.MTG_SUBREDDITS:
        try:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.hot(limit=limit_per_sub):
                all_posts.append({
                    "title": post.title,
                    "subreddit": sub_name,
                    "score": post.score,
                    "num_comments": post.num_comments,
                    "url": f"https://reddit.com{post.permalink}",
                    "created": datetime.fromtimestamp(post.created_utc).strftime(
                        "%Y-%m-%d %H:%M"
                    ),
                    "flair": post.link_flair_text or "",
                    "is_self": post.is_self,
                    "upvote_ratio": post.upvote_ratio,
                    "engagement": post.score + post.num_comments * 2,
                })
        except Exception:
            continue

    all_posts.sort(key=lambda x: x["engagement"], reverse=True)
    return all_posts


def get_rising_posts(limit_per_sub=5):
    """Get rising posts - these are trending NOW and could be content opportunities."""
    reddit = _get_reddit()
    if reddit is None:
        return []

    all_posts = []
    for sub_name in config.MTG_SUBREDDITS:
        try:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.rising(limit=limit_per_sub):
                all_posts.append({
                    "title": post.title,
                    "subreddit": sub_name,
                    "score": post.score,
                    "num_comments": post.num_comments,
                    "url": f"https://reddit.com{post.permalink}",
                    "created": datetime.fromtimestamp(post.created_utc).strftime(
                        "%Y-%m-%d %H:%M"
                    ),
                    "flair": post.link_flair_text or "",
                    "engagement": post.score + post.num_comments * 2,
                })
        except Exception:
            continue

    all_posts.sort(key=lambda x: x["engagement"], reverse=True)
    return all_posts


def get_top_posts_this_week(limit_per_sub=10):
    """Get top posts from the past week - shows what content resonated."""
    reddit = _get_reddit()
    if reddit is None:
        return []

    all_posts = []
    for sub_name in config.MTG_SUBREDDITS:
        try:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.top(time_filter="week", limit=limit_per_sub):
                all_posts.append({
                    "title": post.title,
                    "subreddit": sub_name,
                    "score": post.score,
                    "num_comments": post.num_comments,
                    "url": f"https://reddit.com{post.permalink}",
                    "created": datetime.fromtimestamp(post.created_utc).strftime(
                        "%Y-%m-%d %H:%M"
                    ),
                    "flair": post.link_flair_text or "",
                    "engagement": post.score + post.num_comments * 2,
                })
        except Exception:
            continue

    all_posts.sort(key=lambda x: x["engagement"], reverse=True)
    return all_posts


def _get_demo_data():
    """Return demo data when Reddit API keys aren't configured."""
    return [
        {
            "title": "[Demo] Add your Reddit API keys in config.py to see real data!",
            "subreddit": "magicTCG",
            "score": 0,
            "num_comments": 0,
            "url": "https://www.reddit.com/prefs/apps",
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "flair": "Setup Required",
            "is_self": True,
            "upvote_ratio": 1.0,
            "engagement": 0,
        }
    ]
