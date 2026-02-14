"""
YouTube client for finding trending MTG content.
Uses YouTube's public RSS feeds and page scraping - no API key needed.
Falls back to YouTube Data API if a key is configured.
"""

import re
import json
import requests
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import config

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def get_trending_mtg_videos(days=7, max_results=20):
    """
    Find the most popular recent MTG videos on YouTube.
    Uses API if key is available, otherwise scrapes public search results.
    """
    if config.YOUTUBE_API_KEY:
        return _get_via_api(days, max_results)
    return _get_via_scrape(max_results)


def _get_via_scrape(max_results=20):
    """Scrape YouTube search results for MTG videos (no API key needed)."""
    search_queries = [
        "Magic The Gathering",
        "MTG deck tech",
        "MTG card price spike",
    ]

    all_videos = []
    seen_ids = set()

    for query in search_queries:
        try:
            url = "https://www.youtube.com/results"
            params = {"search_query": query, "sp": "CAMSAhAB"}  # Sort by view count
            resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue

            # YouTube embeds JSON data in a script tag
            match = re.search(
                r"var ytInitialData = ({.*?});</script>", resp.text
            )
            if not match:
                match = re.search(
                    r"ytInitialData\s*=\s*({.*?});\s*</script>", resp.text
                )
            if not match:
                continue

            data = json.loads(match.group(1))

            # Navigate the nested structure to find video results
            contents = (
                data.get("contents", {})
                .get("twoColumnSearchResultsRenderer", {})
                .get("primaryContents", {})
                .get("sectionListRenderer", {})
                .get("contents", [])
            )

            for section in contents:
                items = (
                    section.get("itemSectionRenderer", {})
                    .get("contents", [])
                )
                for item in items:
                    video_data = item.get("videoRenderer")
                    if not video_data:
                        continue

                    video_id = video_data.get("videoId", "")
                    if video_id in seen_ids:
                        continue
                    seen_ids.add(video_id)

                    # Parse view count
                    view_text = (
                        video_data.get("viewCountText", {})
                        .get("simpleText", "0 views")
                    )
                    views = _parse_view_count(view_text)

                    # Parse title
                    title_runs = video_data.get("title", {}).get("runs", [])
                    title = title_runs[0].get("text", "") if title_runs else ""

                    # Parse channel
                    channel_runs = (
                        video_data.get("ownerText", {}).get("runs", [])
                    )
                    channel = channel_runs[0].get("text", "") if channel_runs else ""

                    # Parse publish time
                    published = (
                        video_data.get("publishedTimeText", {})
                        .get("simpleText", "")
                    )

                    # Thumbnail
                    thumbnails = (
                        video_data.get("thumbnail", {}).get("thumbnails", [])
                    )
                    thumbnail = thumbnails[-1].get("url", "") if thumbnails else ""

                    # Description snippet
                    desc_runs = (
                        video_data.get("detailedMetadataSnippets", [{}])[0]
                        .get("snippetText", {})
                        .get("runs", [])
                    ) if video_data.get("detailedMetadataSnippets") else []
                    description = "".join(
                        r.get("text", "") for r in desc_runs
                    )[:200]

                    all_videos.append({
                        "title": title,
                        "channel": channel,
                        "views": views,
                        "likes": 0,
                        "comments": 0,
                        "published": published,
                        "thumbnail": thumbnail,
                        "url": f"https://youtube.com/watch?v={video_id}",
                        "description": description,
                        "engagement_rate": 0,
                    })

        except Exception:
            continue

    all_videos.sort(key=lambda x: x["views"], reverse=True)
    return all_videos[:max_results]


def _parse_view_count(text):
    """Parse view count strings like '1.2M views', '340K views', '5,432 views'."""
    text = text.lower().replace(",", "").replace("views", "").strip()
    try:
        if "m" in text:
            return int(float(text.replace("m", "").strip()) * 1_000_000)
        elif "k" in text:
            return int(float(text.replace("k", "").strip()) * 1_000)
        elif "b" in text:
            return int(float(text.replace("b", "").strip()) * 1_000_000_000)
        else:
            digits = re.sub(r"[^\d]", "", text)
            return int(digits) if digits else 0
    except (ValueError, TypeError):
        return 0


def search_mtg_topic(topic, max_results=10):
    """Search for videos about a specific MTG topic."""
    if config.YOUTUBE_API_KEY:
        return _search_via_api(topic, max_results=max_results)

    try:
        url = "https://www.youtube.com/results"
        params = {"search_query": f"MTG {topic}"}
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return []

        match = re.search(r"var ytInitialData = ({.*?});</script>", resp.text)
        if not match:
            match = re.search(r"ytInitialData\s*=\s*({.*?});\s*</script>", resp.text)
        if not match:
            return []

        data = json.loads(match.group(1))
        contents = (
            data.get("contents", {})
            .get("twoColumnSearchResultsRenderer", {})
            .get("primaryContents", {})
            .get("sectionListRenderer", {})
            .get("contents", [])
        )

        videos = []
        for section in contents:
            items = section.get("itemSectionRenderer", {}).get("contents", [])
            for item in items:
                video_data = item.get("videoRenderer")
                if not video_data:
                    continue
                video_id = video_data.get("videoId", "")
                title_runs = video_data.get("title", {}).get("runs", [])
                title = title_runs[0].get("text", "") if title_runs else ""
                channel_runs = video_data.get("ownerText", {}).get("runs", [])
                channel = channel_runs[0].get("text", "") if channel_runs else ""
                published = video_data.get("publishedTimeText", {}).get("simpleText", "")
                thumbnails = video_data.get("thumbnail", {}).get("thumbnails", [])
                thumbnail = thumbnails[-1].get("url", "") if thumbnails else ""

                videos.append({
                    "title": title,
                    "channel": channel,
                    "published": published,
                    "thumbnail": thumbnail,
                    "url": f"https://youtube.com/watch?v={video_id}",
                    "description": "",
                })
                if len(videos) >= max_results:
                    break
            if len(videos) >= max_results:
                break
        return videos
    except Exception:
        return []


# ── API-based methods (used when YOUTUBE_API_KEY is set) ───────────────────────

def _get_via_api(days=7, max_results=20):
    """Fetch trending videos using YouTube Data API."""
    published_after = (datetime.utcnow() - timedelta(days=days)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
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
            return []
        search_data = resp.json()
    except Exception:
        return []

    video_ids = [item["id"]["videoId"] for item in search_data.get("items", [])]
    if not video_ids:
        return []

    stats_params = {
        "part": "statistics,snippet,contentDetails",
        "id": ",".join(video_ids),
        "key": config.YOUTUBE_API_KEY,
    }
    try:
        resp = requests.get(YOUTUBE_VIDEOS_URL, params=stats_params, timeout=15)
        if resp.status_code != 200:
            return []
        stats_data = resp.json()
    except Exception:
        return []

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
            "engagement_rate": round((likes + comments) / max(views, 1) * 100, 2),
        })
    videos.sort(key=lambda x: x["views"], reverse=True)
    return videos


def _search_via_api(topic, days=30, max_results=10):
    """Search via API."""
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
