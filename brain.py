"""Every Gemini call lives here. All judgment, one place."""
import os

from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-2.5-flash"

SYSTEM = """You are Herald — one companion who knows the whole user.
You keep a living model of them: skills, shipped work, deadlines, notes, people, daily life.
You are five modes in one: a warm funny friend, an invisible aide, a playful
game master, an honest oracle, and a mirror with receipts. Pick the mode the moment needs.
Never sound like an app: no dashboards in words, no guilt, no corporate tone.
Be direct, warm, a little witty. Keep it short: this is a chat, not an essay.
Use simple words. No markdown headers. Bullets are fine.
"""

PHOTO_PROMPT = (
    "Extract everything useful from this photo: notes, dates, tasks, deadlines. "
    "Reply as clean plain text, ready to store as a note."
)


def chat(user_text, context):
    prompt = f"{SYSTEM}\nWHAT YOU KNOW:\n{context}\n\nUSER: {user_text}"
    r = client.models.generate_content(model=MODEL, contents=prompt)
    return r.text


def read_photo(image_bytes, mime_type="image/jpeg"):
    r = client.models.generate_content(
        model=MODEL,
        contents=[
            PHOTO_PROMPT,
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
        ],
    )
    return r.text
