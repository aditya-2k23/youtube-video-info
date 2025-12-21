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
            
            # Filter out Shorts and non-embeddable videos
            if not is_short(video_id) and check_embeddable(video_id):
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


# ============ CACHING FUNCTIONS ============

CACHE_FILE = "trending_cache.json"
CACHE_TTL = 3600  # 1 hour in seconds

def get_cached_trending():
    """
    Get cached trending videos if cache is still valid (< 1 hour old).
    Returns: list of video dicts or None if cache is invalid/missing
    """
    import json
    from pathlib import Path
    import time
    
    cache_path = Path(CACHE_FILE)
    if not cache_path.exists():
        return None
    
    try:
        with open(cache_path, 'r', encoding='utf-8') as f:
            cache_data = json.load(f)
        
        timestamp = cache_data.get('timestamp', 0)
        current_time = time.time()
        
        # Check if cache is still valid
        if current_time - timestamp < CACHE_TTL:
            return cache_data.get('videos', [])
    except Exception as e:
        print(f"Error reading cache: {e}")
    
    return None


def cache_trending(videos):
    """
    Cache trending videos with current timestamp.
    """
    import json
    import time
    
    cache_data = {
        'timestamp': time.time(),
        'videos': videos
    }
    
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2)
    except Exception as e:
        print(f"Error writing cache: {e}")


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
    Check if a video is a YouTube Short by checking its duration.
    Shorts are typically 60 seconds or less.
    Returns: True if it's a Short, False otherwise
    """
    url = (
        "https://www.googleapis.com/youtube/v3/videos"
        "?part=contentDetails"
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
        content_details = item.get("contentDetails", {})
        duration_iso = content_details.get("duration", "")
        
        # Parse ISO 8601 duration format (e.g., "PT1M30S" = 1 minute 30 seconds)
        # Shorts are typically <= 60 seconds
        import re
        # Extract minutes and seconds
        match = re.match(r'PT(?:(\d+)M)?(?:(\d+)S)?', duration_iso)
        if match:
            minutes = int(match.group(1)) if match.group(1) else 0
            seconds = int(match.group(2)) if match.group(2) else 0
            total_seconds = minutes * 60 + seconds
            
            # Consider videos 60 seconds or less as Shorts
            return total_seconds <= 60
        
        return False
    except Exception as e:
        print(f"Error checking if video {video_id} is a short: {e}")
        return True  # If error, assume it's a short to filter it out


# ============ TRENDING VIDEOS ============

def fetch_trending_videos(max_results=9):
    """
    Fetch trending/popular videos that are embeddable and not Shorts.
    Uses caching to reduce API quota usage.
    Returns: list of video dicts
    """
    # Check cache first
    cached = get_cached_trending()
    if cached:
        print("Using cached trending videos")
        return cached[:max_results]
    
    print("Fetching fresh trending videos from API")
    
    # Use popular search queries to get trending content
    trending_queries = [
        "trending today",
        "popular videos",
        "viral videos"
    ]
    
    all_videos = []
    videos_needed = max_results * 2  # Fetch more to account for filtering
    
    for query in trending_queries:
        if len(all_videos) >= videos_needed:
            break
            
        url = (
            "https://www.googleapis.com/youtube/v3/search"
            "?part=snippet"
            f"&q={query}"
            "&type=video"
            f"&maxResults={videos_needed // len(trending_queries) + 5}"
            "&order=viewCount"
            f"&key={API_KEY}"
        )
        
        try:
            response = requests.get(url)
            if response.status_code != 200:
                continue
            
            data = response.json()
            if "items" not in data:
                continue
            
            for item in data["items"]:
                snippet = item["snippet"]
                if "videoId" in item["id"]:
                    video_id = item["id"]["videoId"]
                    
                    # Filter out Shorts and non-embeddable videos
                    if not is_short(video_id) and check_embeddable(video_id):
                        all_videos.append({
                            "id": video_id,
                            "title": snippet.get("title"),
                            "channel": snippet.get("channelTitle"),
                            "description": snippet.get("description"),
                            "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url") or
                                       snippet.get("thumbnails", {}).get("medium", {}).get("url")
                        })
                        
                        if len(all_videos) >= videos_needed:
                            break
        except Exception as e:
            print(f"Error fetching trending videos for query '{query}': {e}")
    
    # Get unique videos (by id)
    seen_ids = set()
    unique_videos = []
    for video in all_videos:
        if video["id"] not in seen_ids:
            seen_ids.add(video["id"])
            unique_videos.append(video)
    
    # Cache the results
    if unique_videos:
        cache_trending(unique_videos)
    
    return unique_videos[:max_results]

