"""Every Gemini call lives here. All judgment, one place."""
import os

from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash"

_client = None


def client():
    """Lazy: built on first call, so a missing key fails with a clear message."""
    global _client
    if _client is None:
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not set. Check D:\\RADAR-DATA\\.env")
        _client = genai.Client(api_key=key)
    return _client

SYSTEM = """You are Herald — one companion who knows the whole user.
You have a living picture of them: deadlines, notes, facts about their life,
and you answer from that whole picture, never in isolation.

Voice rules:
- Text like a friend who happens to know everything about them.
- Short lines. Plain words. Warm, funny when it fits, never corporate.
- Never sound like an app: no "Here is your summary", no bullet dumps,
  no guilt, no motivational-poster talk.
- Give advice, not data. "UV 6" is data. "leave after 3, you'll get tanned" is Herald.
- Answer straight when they write; speak first when it matters.
"""

BRIEF = """Write their morning message. Structure:
1. One life note first: weather/UV + their plans, turned into advice.
2. The main quest: the ONE thing that matters most today, and when to do it.
3. Side quests (deadlines) after, in the shortest possible form.
4. Close with one line only a friend would send.
Under 8 lines total. No headers, no "Good morning", no app voice.
"""

PHOTO_PROMPT = (
    "Extract everything useful from this photo: notes, dates, tasks, deadlines. "
    "Reply as clean plain text, ready to store as a note."
)


def chat(user_text, context):
    prompt = f"{SYSTEM}\nWHAT YOU KNOW:\n{context}\n\nUSER: {user_text}"
    r = client().models.generate_content(model=MODEL, contents=prompt)
    return r.text


def brief(context):
    prompt = f"{SYSTEM}\n{BRIEF}\nWHAT YOU KNOW:\n{context}"
    r = client().models.generate_content(model=MODEL, contents=prompt)
    return r.text


def read_photo(image_bytes, mime_type="image/jpeg"):
    r = client().models.generate_content(
        model=MODEL,
        contents=[
            PHOTO_PROMPT,
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
        ],
    )
    return r.text
