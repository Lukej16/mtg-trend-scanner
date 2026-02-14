"""
YouTube Data API client for finding trending MTG content.
Requires a YouTube API key in config.py.
Docs: https://developers.google.com/youtube/v3
"""

import requests
import pandas as pd
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import config

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


def get_trending_mtg_videos(days=7, max_results=20):
    """
    Find the most popular recent MTG videos on YouTube.
    Returns videos sorted by view count.
    """
    if not config.YOUTUBE_API_KEY:
        return _get_demo_data()

    published_after = (datetime.utcnow() - timedelta(days=days)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    # Search for recent MTG videos
    search_params = {
        "part": "snippet",
        "q": "Magic The Gathering",
        "type": "video",
        "order": "viewCount",
        "publishedAfter": published_after,
        "maxResults": max_results,
        "key": config.YOUTUBE_API_KEY,
    }

    try:
        resp = requests.get(YOUTUBE_SEARCH_URL, params=search_params, timeout=15)
        if resp.status_code != 200:
            return _get_demo_data()
        search_data = resp.json()
    except Exception:
        return _get_demo_data()

    video_ids = [item["id"]["videoId"] for item in search_data.get("items", [])]
    if not video_ids:
        return []

    # Get detailed stats for each video
    stats_params = {
        "part": "statistics,snippet,contentDetails",
        "id": ",".join(video_ids),
        "key": config.YOUTUBE_API_KEY,
    }

    try:
        resp = requests.get(YOUTUBE_VIDEOS_URL, params=stats_params, timeout=15)
        if resp.status_code != 200:
            return _get_demo_data()
        stats_data = resp.json()
    except Exception:
        return _get_demo_data()

    videos = []
    for item in stats_data.get("items", []):
        snippet = item.get("snippet", {})
        stats = item.get("statistics", {})
        video_id = item["id"]

        views = int(stats.get("viewCount", 0))
        likes = int(stats.get("likeCount", 0))
        comments = int(stats.get("commentCount", 0))

        videos.append({
            "title": snippet.get("title", ""),
            "channel": snippet.get("channelTitle", ""),
            "views": views,
            "likes": likes,
            "comments": comments,
            "published": snippet.get("publishedAt", "")[:10],
            "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
            "url": f"https://youtube.com/watch?v={video_id}",
            "description": snippet.get("description", "")[:200],
            "engagement_rate": round(
                (likes + comments) / max(views, 1) * 100, 2
            ),
        })

    videos.sort(key=lambda x: x["views"], reverse=True)
    return videos


def search_mtg_topic(topic, days=30, max_results=10):
    """Search for videos about a specific MTG topic."""
    if not config.YOUTUBE_API_KEY:
        return []

    published_after = (datetime.utcnow() - timedelta(days=days)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    search_params = {
        "part": "snippet",
        "q": f"MTG {topic}",
        "type": "video",
        "order": "viewCount",
        "publishedAfter": published_after,
        "maxResults": max_results,
        "key": config.YOUTUBE_API_KEY,
    }

    try:
        resp = requests.get(YOUTUBE_SEARCH_URL, params=search_params, timeout=15)
        if resp.status_code != 200:
            return []
        data = resp.json()
    except Exception:
        return []

    videos = []
    for item in data.get("items", []):
        snippet = item.get("snippet", {})
        video_id = item["id"]["videoId"]
        videos.append({
            "title": snippet.get("title", ""),
            "channel": snippet.get("channelTitle", ""),
            "published": snippet.get("publishedAt", "")[:10],
            "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
            "url": f"https://youtube.com/watch?v={video_id}",
            "description": snippet.get("description", "")[:200],
        })

    return videos


def _get_demo_data():
    """Return demo data when YouTube API key isn't configured."""
    return [
        {
            "title": "[Demo] Add your YouTube API key in config.py to see real data!",
            "channel": "Setup Required",
            "views": 0,
            "likes": 0,
            "comments": 0,
            "published": datetime.now().strftime("%Y-%m-%d"),
            "thumbnail": "",
            "url": "https://console.cloud.google.com",
            "description": "Go to Google Cloud Console to get your YouTube Data API key",
            "engagement_rate": 0,
        }
    ]
