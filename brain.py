"""Every LLM call lives here. All judgment, one place.

Provider-agnostic: anything that speaks the OpenAI chat format works
(Groq, OpenRouter, GLM, Gemini's OpenAI endpoint, ...).
Set BRAIN_API_KEY, BRAIN_BASE_URL, BRAIN_MODEL in D:\\RADAR-DATA\\.env.
"""
import base64
import os

from openai import OpenAI

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "openai/gpt-oss-120b"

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
- Never invent events, tasks or plans. Use only WHAT YOU KNOW and their message.
"""

BRIEF = """Write their morning message. Structure:
1. One life note first: weather/UV + their plans, turned into advice.
2. The main quest: the ONE thing that matters most today, and when to do it.
3. Side quests after — ONLY ones listed under SIDE QUESTS. If none, skip this.
4. Close with one line only a friend would send.
Under 8 lines total. No headers, no "Good morning", no app voice.
"""

PHOTO_PROMPT = (
    "Extract everything useful from this photo: notes, dates, tasks, deadlines. "
    "Reply as clean plain text, ready to store as a note."
)

_client = None


def client():
    """Lazy: built on first call, so a missing key fails with a clear message."""
    global _client
    if _client is None:
        key = os.environ.get("BRAIN_API_KEY")
        if not key:
            raise RuntimeError("BRAIN_API_KEY is not set. Check D:\\RADAR-DATA\\.env")
        _client = OpenAI(
            api_key=key,
            base_url=os.environ.get("BRAIN_BASE_URL", DEFAULT_BASE_URL),
        )
    return _client


def _model():
    return os.environ.get("BRAIN_MODEL", DEFAULT_MODEL)


def _ask(prompt):
    r = client().chat.completions.create(
        model=_model(),
        messages=[{"role": "user", "content": prompt}],
    )
    return r.choices[0].message.content


def chat(user_text, context):
    return _ask(f"{SYSTEM}\nWHAT YOU KNOW:\n{context}\n\nUSER: {user_text}")


def brief(context):
    return _ask(f"{SYSTEM}\n{BRIEF}\nWHAT YOU KNOW:\n{context}")


ANNOUNCE = """You noticed they did work without telling you. Announce it.
Rules:
- 1-3 lines. Hype them, tease them, or both — like a friend who saw the commit.
- Mention what they actually did (the repo, the work) — not point math.
- End with the XP total and level if given, woven in naturally.
- Never start with "XP drop". Never list raw events. No app voice.
"""


def announce(events, total_xp, level, context):
    ev = "\n".join(f"+{p} {s}: {r}" for s, p, r in events)
    prompt = (
        f"{SYSTEM}\n{ANNOUNCE}\nWHAT YOU KNOW:\n{context}\n\n"
        f"WHAT JUST HAPPENED:\n{ev}\n"
        f"THEIR TOTAL: {total_xp} XP, level {level}"
    )
    return _ask(prompt)


def read_photo(image_bytes, mime_type="image/jpeg"):
    b64 = base64.b64encode(image_bytes).decode()
    r = client().chat.completions.create(
        model=_model(),
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PHOTO_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{b64}"},
                    },
                ],
            }
        ],
    )
    return r.choices[0].message.content
