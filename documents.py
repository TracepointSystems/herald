"""Pull text out of files the user sends. Local, no API needed."""
import io
import re

READABLE = (".pdf", ".txt", ".md", ".csv")

# WhatsApp export lines: "12/3/26, 10:15 PM - Name: msg" (Android),
# "[12/3/26, 10:15:22 PM] Name: msg" (iOS).
_WA_LINE = re.compile(r"^\[?\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4}[\],]? \d{1,2}:\d{2}", re.M)


def looks_like_chat_export(filename, text):
    """WhatsApp chat export: the filename hints it, or the line format proves it."""
    if "whatsapp" in (filename or "").lower():
        return True
    return len(_WA_LINE.findall(text[:4000])) >= 3


def extract(filename, data):
    """-> extracted text, or '' when we can't read this file."""
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return _pdf_text(data)
    if name.endswith((".txt", ".md", ".csv")):
        return data.decode("utf-8", errors="replace")
    return ""


def _pdf_text(data):
    """The text layer of a PDF. Scanned pages have none -> whatever exists."""
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        parts = []
        for page in reader.pages[:40]:  # lecture decks, not books
            t = (page.extract_text() or "").strip()
            if t:
                parts.append(t)
        return "\n".join(parts)
    except Exception:
        return ""


def chunks(text, size=800, cap=12000):
    """Split long text for storage: on line/space boundaries, never mid-word."""
    text = text[:cap]
    out = []
    while text:
        cut = text.rfind("\n", 0, size)
        if cut < size // 2:
            cut = text.rfind(" ", 0, size)
        if cut <= 0:
            cut = size
        piece = text[:cut].strip()
        if piece:
            out.append(piece)
        text = text[cut:].strip()
    return out
