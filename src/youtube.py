import re
from youtube_transcript_api import NoTranscriptFound, YouTubeTranscriptApi


def extract_video_id(url):
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Invalid YouTube URL")

    pattern = (
        r"(?:youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/)|youtu\.be/)"
        r"([a-zA-Z0-9_-]{11})"
    )

    match = re.search(pattern, url)

    if not match:
        raise ValueError("Invalid YouTube URL")

    return match.group(1)


def fetch_transcript(video_id):

    youtube = YouTubeTranscriptApi()

    transcript_list = youtube.list(video_id)

    try:
        selected = transcript_list.find_transcript(["en", "en-US", "en-GB", "en-IN", "hi"])
    except NoTranscriptFound:
        available = list(transcript_list)
        if not available:
            raise
        selected = available[0]

    if not selected.language_code.startswith("en") and selected.is_translatable:
        if any(lang.language_code == "en" for lang in selected.translation_languages):
            selected = selected.translate("en")

    fetched = selected.fetch()

    transcript = " ".join(
        snippet.text for snippet in fetched
    )

    transcript = transcript.encode(
        "utf-8", errors="ignore"
    ).decode("utf-8").strip()

    if not transcript:
        raise ValueError("Transcript is empty for this video.")

    return transcript
