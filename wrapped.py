"""The weekly Wrapped card: bold numbers, one earned title, no app voice."""
import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
BG = (18, 17, 15)
INK = (245, 240, 232)
ACCENT = (232, 163, 61)
MUTED = (140, 133, 122)

FONT_DIR = Path(r"C:\Windows\Fonts")


def _font(size, bold=True):
    name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except OSError:
        return ImageFont.load_default()


def archetype(stats, streak):
    """The title the week earned. Deterministic — no brain needed."""
    if stats["moves"] == 0:
        return "GHOST"
    h = stats["peak_hour"]
    if h is not None and (h >= 21 or h < 4):
        return "NIGHT GREMLIN"
    if h is not None and 4 <= h < 9:
        return "EARLY BIRD"
    if streak >= 7:
        return "UNSTOPPABLE"
    if stats["moves"] >= 15:
        return "WORKHORSE"
    return "STEADY CLIMBER"


def _md(iso_day):
    d = datetime.date.fromisoformat(iso_day)
    return d.strftime(f"%a %b {d.day}")


def _center(d, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)


def _fit(d, text, size, max_w, floor=40):
    f = _font(size)
    while d.textlength(text, font=f) > max_w and size > floor:
        size -= 8
        f = _font(size)
    return f


def render(stats, total_xp, level, streak, out_path):
    """Draw the monthly card and write it to out_path. Returns out_path."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    today = datetime.date.today()
    month_of = today - datetime.timedelta(days=29)
    span = f"{month_of.strftime(f'%b {month_of.day}')} - {today.strftime(f'%b {today.day}')}"

    _center(d, 70, f"HERALD · YOUR MONTH · {span.upper()}", _font(34, bold=False), MUTED)

    title = archetype(stats, streak)
    _center(d, 150, title, _fit(d, title, 120, W - 120), ACCENT)

    xp_text = str(stats["xp"])
    _center(d, 340, xp_text, _fit(d, xp_text, 300, W - 200), INK)
    _center(d, 640, "XP THIS MONTH", _font(44), MUTED)

    d.rectangle([90, 740, W - 90, 744], fill=ACCENT)

    rows = [
        ("TOP SKILL", f"{stats['top_skill']} · {stats['top_skill_xp']} XP"
         if stats["top_skill"] else "—"),
        ("MOVES", str(stats["moves"])),
        ("BEST DAY", f"{_md(stats['best_day'])} · +{stats['best_day_xp']}"
         if stats["best_day"] else "—"),
        ("STREAK", f"{streak} day" + ("s" if streak != 1 else "")),
    ]
    y = 790
    for label, value in rows:
        d.text((90, y), label, font=_font(38, bold=False), fill=MUTED)
        vf = _fit(d, value, 52, 620)
        vw = d.textlength(value, font=vf)
        d.text((W - 90 - vw, y - 8), value, font=vf, fill=INK)
        y += 115

    _center(d, 1230, f"LEVEL {level} · {total_xp} XP ALL TIME", _font(36, bold=False), MUTED)

    img.save(out_path)
    return out_path
