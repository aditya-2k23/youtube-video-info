import re
import requests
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

    return {
        "title": snippet.get("title"),
        "channel": snippet.get("channelTitle"),
        "publish_date": snippet.get("publishedAt"),
        "views": stats.get("viewCount", "N/A"),
        "description": snippet.get("description"),
        "tags": snippet.get("tags", []),
    }
