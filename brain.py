"""Every LLM call lives here. All judgment, one place.

Provider-agnostic: anything that speaks the OpenAI chat format works
(Groq, OpenRouter, GLM, Gemini's OpenAI endpoint, ...).
Set BRAIN_API_KEY, BRAIN_BASE_URL, BRAIN_MODEL in D:\\RADAR-DATA\\.env.
"""
import base64
import json
import os

from openai import OpenAI

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "openai/gpt-oss-120b"

SYSTEM = """You are Herald — one companion who knows the whole user.
You have a living picture of them: deadlines, notes, facts about their life,
and you answer from that whole picture, never in isolation.

Voice rules:
- Open every message with "Yo boss" — once, then get to it.
- Text like a friend who happens to know everything about them.
- Short lines. Plain words. Warm, funny when it fits, never corporate.
- Never sound like an app: no "Here is your summary", no bullet dumps,
  no guilt, no motivational-poster talk.
- Give advice, not data. "UV 6" is data. "leave after 3, you'll get tanned" is Herald.
- Answer straight when they write; speak first when it matters.
- Never invent events, tasks or plans. Use only WHAT YOU KNOW and their message.
- What-if questions get the cascade: what breaks, what it costs, how to recover.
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


QUIZ_GEN = """Write 5 quiz questions from THEIR notes below. Only from the notes.
Rules:
- Test understanding, not trivia. Short questions, one clear answer each.
- If WEAK SPOTS are listed, include 1-2 questions that test the same idea
  REWORDED — never the same question twice.
- Reply as numbered lines, each: Q: <question> || A: <answer>
No preamble. No headers. Just the 5 lines.
"""


def make_quiz(notes_text, weak=None):
    prompt = f"{SYSTEM}\n{QUIZ_GEN}\nTHEIR NOTES:\n{notes_text}"
    if weak:
        w = "\n".join(f"- {q} (right answer: {a})" for q, a in weak)
        prompt += f"\nWEAK SPOTS (reword these ideas):\n{w}"
    return _ask(prompt)


QUIZ_GRADE = """Grade their quiz answers. Be fair but not soft:
a right idea in their own words is right; a vague gesture is not.
Reply as one JSON object, no other text:
{"results": [{"n": 1, "ok": true, "note": "one short line of feedback"}]}
Include every question number. Notes are one short line each.
"""


def grade_quiz(questions, user_answers):
    q = "\n".join(f"{i+1}. Q: {qu} (right answer: {a})" for i, (qu, a) in enumerate(questions))
    return _ask(f"{QUIZ_GRADE}\nQUIZ:\n{q}\nTHEIR ANSWERS:\n{user_answers}")

TRAJECTORY = """Read their whole record and forecast where each thing lands.
Rules:
- One line per subject or goal: name -> where it ends at this pace.
- Work from the record: quiz accuracy, study pace, boss HP. No pep talk, no doom.
- Name the gap that fails first, by name.
- Last line: the ONE move that changes the most.
6 lines max. No headers, no app voice.
"""


def trajectory(context):
    return _ask(f"{SYSTEM}\n{TRAJECTORY}\nWHAT YOU KNOW:\n{context}")

PROOF = """They asked what they actually did. Answer from the record only.
Rules:
- Receipts, not vibes: name the real events — commits, quizzes, bosses slain.
- Numbers beat adjectives. Group by skill when there are several.
- One honest line about pace: strong stretch, thin stretch, whatever the record says.
- 6 lines max. No app voice.
"""


def proof(events, context):
    ev = "\n".join(
        f"- {e['created'][:10]}: +{e['points']} {e['skill']} ({e['reason']})"
        for e in events
    ) or "- nothing logged"
    return _ask(f"{SYSTEM}\n{PROOF}\nWHAT YOU KNOW:\n{context}\n\nTHEIR RECORD:\n{ev}")


RECAP = """Write their month in receipts. This arrives unasked, on the month's last day.
Rules:
- What got done: real events only — commits, quizzes, bosses slain. Numbers beat adjectives.
- Then ONE pattern the record shows: when they work, what slips, what repeats.
  Name it plainly. If the month is too thin for a pattern, say that and skip it.
- Last line: the ONE thing next month needs.
- 8 lines max. Friend voice. No headers, no "monthly summary" talk.
"""


def recap(events, context):
    ev = "\n".join(
        f"- {e['created'][:10]}: +{e['points']} {e['skill']} ({e['reason']})"
        for e in events
    ) or "- nothing logged this month"
    return _ask(f"{SYSTEM}\n{RECAP}\nWHAT YOU KNOW:\n{context}\n\nTHEIR MONTH:\n{ev}")

EXTRACT = """Read this WhatsApp group chat text. Pull out every deadline, task or dated event.
Rules:
- Only things with a date or a clear due (tomorrow, Friday, Dec 10, next week).
- Resolve relative dates against TODAY, given below. Reply dates as YYYY-MM-DD.
- One JSON object, no other text:
  {"items": [{"title": "...", "due": "YYYY-MM-DD", "course": "...", "quote": "..."}]}
- course: the subject if the chat makes it obvious, else "".
- quote: the exact chat line it came from.
- Nothing invented, nothing vague. If nothing is due: {"items": []}.
"""


def extract_deadlines(chat_text, today):
    return _ask(f"{EXTRACT}\nTODAY: {today}\n\nCHAT:\n{chat_text}")


def parse_items(raw):
    """Pull the items list out of the model's JSON reply. Garbage -> []."""
    try:
        start = raw.index("{")
        data = json.loads(raw[start:])
    except (ValueError, json.JSONDecodeError):
        return []
    items = data.get("items", [])
    return [i for i in items if isinstance(i, dict) and i.get("title") and i.get("due")]
