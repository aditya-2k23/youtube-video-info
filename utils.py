import re
import requests
from datetime import datetime
from dotenv import load_dotenv
import os

def extract_video_id(video_input: str) -> str:
    """
    Extracts the YouTube video ID from:
    - A full YouTube URL
    - A shortened youtu.be URL
    - A raw video ID
    """

    video_input = video_input.strip()

    # Case 1: Direct video ID (length 11)
    if len(video_input) == 11 and "/" not in video_input:
        return video_input

    # Case 2: Full YouTube URLs
    patterns = [
        r"v=([a-zA-Z0-9_-]{11})",           # youtube.com/watch?v=ID
        r"youtu\.be/([a-zA-Z0-9_-]{11})",    # youtu.be/ID
        r"embed/([a-zA-Z0-9_-]{11})"         # youtube.com/embed/ID
    ]

    for p in patterns:
        match = re.search(p, video_input)
        if match:
            return match.group(1)

    return ""


load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")

def fetch_video_details(video_id: str):
    """
    Fetch video metadata from YouTube Data API v3.
    Returns dict if successful, None on error.
    """

    url = (
        "https://www.googleapis.com/youtube/v3/videos"
        "?part=snippet,statistics"
        f"&id={video_id}"
        f"&key={API_KEY}"
    )

    response = requests.get(url)

    if response.status_code != 200:
        return None

    data = response.json()

    if "items" not in data or len(data["items"]) == 0:
        return None

    item = data["items"][0]
    snippet = item["snippet"]
    stats = item.get("statistics", {})

    # Format Publish Date
    publish_raw = snippet.get("publishedAt")
    publish_date = publish_raw
    if publish_raw:
        try:
            publish_dt = datetime.strptime(publish_raw, "%Y-%m-%dT%H:%M:%SZ")
            publish_date = publish_dt.strftime("%B %d, %Y")
        except ValueError:
            pass

    # Format Views
    views_raw = stats.get("viewCount", "0")
    views = views_raw
    if views_raw.isdigit():
        views = "{:,}".format(int(views_raw))

    return {
        "id": video_id,
        "title": snippet.get("title"),
        "channel": snippet.get("channelTitle"),
        "publish_date": publish_date,
        "views": views,
        "description": snippet.get("description"),
        "tags": snippet.get("tags", []),
        "thumbnail": snippet.get("thumbnails", {}).get("maxres", {}).get("url") or 
                     snippet.get("thumbnails", {}).get("high", {}).get("url") or 
                     snippet.get("thumbnails", {}).get("medium", {}).get("url")
    }

def search_videos(query: str):
    """
    Search for videos on YouTube by keyword.
    Returns: list of dicts (id, title, channel, thumbnail, description) or None
    """
    if not query:
        return []

    url = (
        "https://www.googleapis.com/youtube/v3/search"
        "?part=snippet"
        f"&q={query}"
        "&type=video"
        "&maxResults=12"
        f"&key={API_KEY}"
    )
    
    response = requests.get(url)
    if response.status_code != 200:
        return None
        
    data = response.json()
    if "items" not in data:
        return []
        
    results = []
    for item in data["items"]:
        snippet = item["snippet"]
        # id is a dict for search results: {"kind": "youtube#video", "videoId": "..."}
        if "videoId" in item["id"]:
            video_id = item["id"]["videoId"]
            results.append({
                "id": video_id,
                "title": snippet.get("title"),
                "channel": snippet.get("channelTitle"),
                "description": snippet.get("description"),
                "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url") or
                             snippet.get("thumbnails", {}).get("medium", {}).get("url")
            })
    return results
