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
    Filters out non-embeddable videos and Shorts.
    Returns: list of dicts (id, title, channel, thumbnail, description) or None
    """
    if not query:
        return []

    url = (
        "https://www.googleapis.com/youtube/v3/search"
        "?part=snippet"
        f"&q={query}"
        "&type=video"
        "&maxResults=20"  # Fetch more to account for filtering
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
            
            # Filter out Shorts, music videos, and non-embeddable videos
            if not is_short(video_id) and not is_music_video(video_id) and check_embeddable(video_id):
                results.append({
                    "id": video_id,
                    "title": snippet.get("title"),
                    "channel": snippet.get("channelTitle"),
                    "description": snippet.get("description"),
                    "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url") or
                                 snippet.get("thumbnails", {}).get("medium", {}).get("url")
                })
            
            # Stop once we have 12 embeddable, non-short videos
            if len(results) >= 12:
                break
    
    return results


def get_search_suggestions(query: str) -> list:
    """
    Get YouTube search suggestions using Google's public suggestion API.
    This doesn't require an API key.
    Returns: list of suggestion strings
    """
    if not query:
        return []
    
    url = (
        "https://suggestqueries.google.com/complete/search"
        "?client=youtube"
        "&ds=yt"
        f"&q={query}"
    )
    
    try:
        response = requests.get(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        
        if response.status_code != 200:
            return []
        
        # Response is JSONP, need to extract JSON
        text = response.text
        # Format: window.google.ac.h(["query",[["suggestion1",...],["suggestion2",...],...]])
        # Extract the array part
        start = text.find("(") + 1
        end = text.rfind(")")
        if start > 0 and end > start:
            import json
            data = json.loads(text[start:end])
            # data[1] contains the suggestions array
            if len(data) > 1 and isinstance(data[1], list):
                suggestions = [item[0] for item in data[1] if isinstance(item, list) and len(item) > 0]
                return suggestions[:10]  # Limit to 10 suggestions
    except Exception as e:
        print(f"Error fetching suggestions: {e}")
    
    return []


# ============ EMBEDDABILITY CHECK ============

def check_embeddable(video_id: str) -> bool:
    """
    Check if a video can be embedded using YouTube API.
    Returns: True if embeddable, False otherwise
    """
    url = (
        "https://www.googleapis.com/youtube/v3/videos"
        "?part=status"
        f"&id={video_id}"
        f"&key={API_KEY}"
    )
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return False
        
        data = response.json()
        if "items" not in data or len(data["items"]) == 0:
            return False
        
        item = data["items"][0]
        status = item.get("status", {})
        
        # Check if video is embeddable
        return status.get("embeddable", False)
    except Exception as e:
        print(f"Error checking embeddability for {video_id}: {e}")
        return False


def is_short(video_id: str) -> bool:
    """
    Check if a video is a YouTube Short by checking its title and description
    for shorts-related keywords and hashtags.
    Returns: True if it's a Short, False otherwise
    """
    url = (
        "https://www.googleapis.com/youtube/v3/videos"
        "?part=snippet,contentDetails"
        f"&id={video_id}"
        f"&key={API_KEY}"
    )
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return True  # If we can't check, assume it's a short to filter it out
        
        data = response.json()
        if "items" not in data or len(data["items"]) == 0:
            return True
        
        item = data["items"][0]
        snippet = item.get("snippet", {})
        content_details = item.get("contentDetails", {})
        
        title = snippet.get("title", "").lower()
        description = snippet.get("description", "").lower()
        
        # Keywords and hashtags that indicate a Short
        shorts_keywords = [
            "#shorts", "#short", "#ytshorts", "#youtubeshorts",
            "#reels", "#reel", "#tiktokviral", "#tiktok",
            "#viral", "#viralshorts", "#trending",
            "yt shorts", "youtube shorts", "short video",
            "#shortvideo", "#shortsvideo", "#shortsfeed",
            "#shortsyoutube", "#shortsviral"
        ]
        
        # Check title and description for shorts keywords
        for keyword in shorts_keywords:
            if keyword in title or keyword in description:
                return True
        
        # Also check duration as a backup - Shorts are typically <= 60 seconds
        duration_iso = content_details.get("duration", "")
        match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_iso)
        if match:
            hours = int(match.group(1)) if match.group(1) else 0
            minutes = int(match.group(2)) if match.group(2) else 0
            seconds = int(match.group(3)) if match.group(3) else 0
            total_seconds = hours * 3600 + minutes * 60 + seconds
            
            # Consider videos 60 seconds or less as Shorts
            if total_seconds <= 60:
                return True
        
        return False
    except Exception as e:
        print(f"Error checking if video {video_id} is a short: {e}")
        return True  # If error, assume it's a short to filter it out


def is_music_video(video_id: str) -> bool:
    """
    Check if a video is a music video by checking its category.
    Music videos are in category ID 10 (Music).
    YouTube API v3 restricts music videos from being played.
    Returns: True if it's a Music video, False otherwise
    """
    url = (
        "https://www.googleapis.com/youtube/v3/videos"
        "?part=snippet"
        f"&id={video_id}"
        f"&key={API_KEY}"
    )
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return True  # If we can't check, assume it's music to filter it out
        
        data = response.json()
        if "items" not in data or len(data["items"]) == 0:
            return True
        
        item = data["items"][0]
        snippet = item.get("snippet", {})
        category_id = snippet.get("categoryId", "")
        
        # Category 10 = Music
        # Also check title for common music-related keywords
        title = snippet.get("title", "").lower()
        channel = snippet.get("channelTitle", "").lower()
        
        # Check if it's in Music category
        if category_id == "10":
            return True
        
        # Check for common music-related keywords in title
        music_keywords = [
            "official music video", "official video", "music video",
            "lyric video", "lyrics", "audio", "official audio",
            "mv", "m/v", "(official)", "[official]"
        ]
        
        for keyword in music_keywords:
            if keyword in title:
                return True
        
        # Check for music-related channel names
        music_channels = ["vevo", "music", "records", "entertainment"]
        for keyword in music_channels:
            if keyword in channel:
                return True
        
        return False
    except Exception as e:
        print(f"Error checking if video {video_id} is a music video: {e}")
        return True  # If error, assume it's music to filter it out

