from django import template
import re

register = template.Library()

@register.filter
def youtube_embed(url):
    """
    Converts YouTube links into embeddable links.
    Supports:
    - https://www.youtube.com/watch?v=abcd1234
    - https://youtu.be/abcd1234
    """
    if not url:
        return ""

    # Match watch?v= style
    watch_match = re.search(r"v=([a-zA-Z0-9_-]+)", url)
    if watch_match:
        video_id = watch_match.group(1)
        return f"https://www.youtube.com/embed/{video_id}"

    # Match short youtu.be style
    short_match = re.search(r"youtu\.be/([a-zA-Z0-9_-]+)", url)
    if short_match:
        video_id = short_match.group(1)
        return f"https://www.youtube.com/embed/{video_id}"

    return url
