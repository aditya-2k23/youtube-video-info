import re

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
