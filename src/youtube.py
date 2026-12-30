import re
from youtube_transcript_api import YouTubeTranscriptApi

def extract_video_id(url):

    pattern = (
        r"(?:youtube\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)"
        r"([a-zA-Z0-9_-]{11})"
    )

    match = re.search(pattern, url)

    if not match:
        raise ValueError("Invalid YouTube URL")

    return match.group(1)



def fetch_transcript(video_id):

    youtube = YouTubeTranscriptApi()

    transcript_list = youtube.fetch(
        video_id,
        languages=["en","hi"]
    )

    transcript = " ".join(
        snippet.text for snippet in transcript_list
    )

    transcript = transcript.encode(
        "utf-8", errors="ignore"
    ).decode("utf-8")

    return transcript



