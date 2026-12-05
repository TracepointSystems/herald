"""Radar — Telegram bot. Gathers context, hands judgment to the brain."""
import asyncio
import datetime
import json
import os
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

DATA_DIR = Path(os.getenv("RADAR_DATA_DIR", r"D:\RADAR-DATA"))
load_dotenv(DATA_DIR / ".env")

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import brain
import documents
import github_watch
import store
import weather
import wrapped

_pending_quiz = {}  # chat_id -> list of (item_id, question, answer)
_pending_import = {}  # chat_id -> list of deadline candidates awaiting a pick
IMPORT_CAP = 10

_GREETING = re.compile(r"^[\s*_>]*yo\s+boss[\s*_!\.,—:–-]*", re.I)


def _greet(text):
    """Exactly one 'Yo boss' opener, whatever the brain did."""
    body = text.strip()
    m = _GREETING.match(body)
    if not m:
        return f"Yo boss — {body}"
    rest = body[m.end():]
    if not _GREETING.match(rest):
        return body  # the brain greeted once — keep its own styling
    while True:  # stuttered greeting: collapse to one canonical opener
        m = _GREETING.match(rest)
        if not m:
            break
        rest = rest[m.end():]
    return f"Yo boss — {rest.strip()}"


async def _say(message, text):
    await message.reply_text(_greet(text))


async def _send(bot, chat_id, text):
    """Job-sent messages greet exactly once too — the model can stutter."""
    await bot.send_message(chat_id=int(chat_id), text=_greet(text))


def context_block():
    lines = [f"NOW: {datetime.datetime.now().strftime('%A, %Y-%m-%d %H:%M')}"]
    uv_now, uv_max, temp_max = weather.today()
    if uv_max is not None:
        if uv_now is not None and uv_now <= 0:
            w = f"WEATHER: night there now, UV 0. Day's max UV {uv_max:.0f}, max temp {temp_max:.0f}C."
        elif uv_now is not None:
            w = f"WEATHER: UV right now {uv_now:.0f} (day max {uv_max:.0f}), max temp {temp_max:.0f}C."
        else:
            w = f"WEATHER TODAY: max UV {uv_max:.0f}, max temp {temp_max:.0f}C."
        lines.append(w)
    lines.append("FACTS ABOUT THEM:")
    fs = store.facts()
    lines += [f"- {f['content']}" for f in fs] or ["- none yet"]
    lines.append("SIDE QUESTS (deadlines):")
    rows = store.open_deadlines()
    lines += [f"- {d['title']} ({d['course']}) due {d['due']}" for d in rows] or ["- none"]
    lines.append("RECENT MATERIAL:")
    notes = store.recent_notes()
    lines += [f"- {n['content'][:200]}" for n in notes] or ["- none"]
    lines.append("STUDY RECORD (quiz accuracy):")
    stats = store.quiz_stats()
    lines += [
        f"- {s['topic'] or 'general'}: {(s['asked'] or 0) - (s['wrong'] or 0)}/{s['asked'] or 0} right"
        for s in stats if s["asked"]
    ] or ["- no quizzes yet"]
    lines.append(
        f"PACE: {store.xp_days(7)} XP in the last 7 days, streak {store.streak()} day(s)"
    )
    return "\n".join(lines)


def make_brief():
    return brain.brief(context_block())


async def cmd_start(update, context):
    store.set_fact("chat_id", str(update.effective_chat.id))
    await _say(update.message,
        "Herald online. I track what you make, and where it's taking you.\n"
        "/add | /due | /done | /note | /remember | /brief | /score | /quiz\n"
        "/trajectory | /proof | /delete\n"
        "or just talk to me."
    )


async def cmd_add(update, context):
    parts = [p.strip() for p in " ".join(context.args).split("|")]
    if len(parts) < 2:
        await _say(update.message,"Use: /add title | YYYY-MM-DD | course")
        return
    store.add_deadline(parts[0], parts[1], parts[2] if len(parts) > 2 else "")
    await _say(update.message,f"Side quest logged: {parts[0]}, due {parts[1]}.")


def _boss_line(r):
    try:
        days = (datetime.date.fromisoformat(r["due"]) - datetime.date.today()).days
    except ValueError:
        return f"- {r['title']} ({r['course']}) — {r['due']}"
    if days < 0:
        hp = f"OVERDUE by {-days}d"
    elif days == 0:
        hp = "FINAL HIT — due today"
    else:
        hp = f"HP {days}d"
    return f"- {r['title']} ({r['course']}) — {hp}"


async def cmd_due(update, context):
    rows = store.open_deadlines()
    if not rows:
        await _say(update.message,"No bosses on the field. Suspiciously free.")
        return
    msg = "\n".join(_boss_line(r) for r in rows)
    await _say(update.message,msg)


async def cmd_note(update, context):
    text = " ".join(context.args).strip()
    if not text:
        await _say(update.message,"Use: /note anything worth remembering")
        return
    store.add_note(text)
    await _say(update.message,"Noted.")


async def cmd_remember(update, context):
    text = " ".join(context.args).strip()
    if not text:
        await _say(update.message,
            "Use: /remember a fact about you — e.g. /remember i tan easily"
        )
        return
    store.add_note(text, source="fact")
    await _say(update.message,"Locked in. I won't forget that one.")


async def cmd_brief(update, context):
    text = await asyncio.to_thread(make_brief)
    await _say(update.message,text)


async def cmd_trajectory(update, context):
    text = await asyncio.to_thread(brain.trajectory, context_block())
    await _say(update.message,text)


async def cmd_proof(update, context):
    events = store.xp_events_since(30)
    text = await asyncio.to_thread(brain.proof, events, context_block())
    await _say(update.message,text)


async def cmd_done(update, context):
    part = " ".join(context.args).strip()
    if not part:
        await _say(update.message,"Use: /done part of the title — e.g. /done dbms")
        return
    row = store.mark_deadline_done(part)
    if not row:
        await _say(update.message,"No open boss matches that. /due shows the field.")
        return
    store.award_xp("grind", 10, f"boss slain: {row['title']}", source="boss")
    await _say(update.message,
        f"Boss slain: {row['title']}. +10 XP.\n/due to see what's left."
    )


def _parse_quiz(text):
    """'Q: ... || A: ...' lines -> [(question, answer)]. Tolerant of numbering."""
    out = []
    for line in text.splitlines():
        if "||" not in line:
            continue
        left, _, right = line.partition("||")
        q = left.split("Q:", 1)[-1].strip().lstrip("0123456789.):- ").strip()
        a = right.split("A:", 1)[-1].strip()
        if q and a:
            out.append((q, a))
    return out


async def cmd_quiz(update, context):
    chat_id = update.effective_chat.id
    notes = store.recent_notes(limit=15)
    if not notes:
        await _say(update.message,
            "No material yet. Send me notes or photos first, then quiz."
        )
        return
    weak = store.weak_quiz_items()
    weak_pairs = [(w["question"], w["answer"]) for w in weak]
    notes_text = "\n".join(n["content"][:800] for n in notes)
    raw = await asyncio.to_thread(brain.make_quiz, notes_text, weak_pairs)
    parsed = _parse_quiz(raw)
    if not parsed:
        await _say(update.message,"Brain fumbled the quiz. Try /quiz again.")
        return
    items = []
    topic = " ".join(context.args)[:60] if context.args else ""
    for q, a in parsed:
        items.append((store.add_quiz_item(topic, q, a), q, a))
    _pending_quiz[chat_id] = items
    lines = ["Quiz time. Answer all, then send your answers in one message.\n"]
    lines += [f"{i}. {q}" for i, (_, q, _) in enumerate(items, 1)]
    await _say(update.message,"\n".join(lines))


async def _grade_pending(update, chat_id):
    items = _pending_quiz.pop(chat_id)
    questions = [(q, a) for _, q, a in items]
    raw = await asyncio.to_thread(brain.grade_quiz, questions, update.message.text)
    try:
        start = raw.index("{")
        results = json.loads(raw[start:])["results"]
    except (ValueError, KeyError, json.JSONDecodeError):
        await _say(update.message,"Grading glitched. Quiz voided — /quiz again.")
        return
    score = 0
    lines = []
    for r in results:
        n = int(r.get("n", 0))
        if not (1 <= n <= len(items)):
            continue
        ok = bool(r.get("ok"))
        store.mark_quiz_answered(items[n - 1][0], ok)
        if ok:
            score += 1
            lines.append(f"{n}. Right. {r.get('note', '')}".rstrip())
        else:
            lines.append(
                f"{n}. Missed — answer: {items[n - 1][2]}. {r.get('note', '')}".rstrip()
            )
    if score:
        store.award_xp("study", score * 3, f"quiz {score}/{len(items)}", source="quiz")
    head = f"{score}/{len(items)}."
    if score == len(items):
        head += " Clean sweep."
    elif score == 0:
        head += " Rough one. The misses will come back, reworded."
    await _say(update.message,head + "\n" + "\n".join(lines))


def parse_selection(text, n):
    """'1 3', 'all', 'none' -> sorted index list into n candidates."""
    t = text.strip().lower()
    if t in ("all", "everything", "all of them"):
        return list(range(n))
    if t in ("none", "nothing", "no", "nope"):
        return []
    picks = set()
    for tok in re.split(r"\D+", t):
        if tok.isdigit():
            i = int(tok) - 1
            if 0 <= i < n:
                picks.add(i)
    return sorted(picks)


def _import_lines(items):
    return "\n".join(
        f"{i}. {it['title']} — due {it['due']}"
        + (f" ({it['course']})" if it.get("course") else "")
        for i, it in enumerate(items, 1)
    )


async def _start_import(send, chat_id, chat_text, source_label):
    """Shared import pipeline: chat text -> brain candidates -> user confirms."""
    raw = await asyncio.to_thread(
        brain.extract_deadlines, chat_text, str(datetime.date.today())
    )
    fresh = [it for it in brain.parse_items(raw) if not store.deadline_exists(it["title"])]
    items = fresh[:IMPORT_CAP]
    if not items:
        await send(f"Read {source_label} — nothing new with a date on it.")
        return
    _pending_import[chat_id] = items
    await send(
        f"From {source_label}, these look like quests:\n"
        + _import_lines(items)
        + "\n\nWhich go on the radar? Numbers (e.g. 1 3), 'all', or 'none'."
    )


async def _confirm_import(update, chat_id):
    items = _pending_import.pop(chat_id)
    picks = parse_selection(update.message.text, len(items))
    if not picks:
        await _say(update.message, "Nothing added. Radar stays as it was.")
        return
    for i in picks:
        it = items[i]
        store.add_deadline(it["title"], it["due"], it.get("course", ""))
    await _say(
        update.message,
        f"{len(picks)} quest(s) on the radar. /due to see the field.",
    )


def _make_wrapped():
    """The monthly page + brain recap. Sync — run in a thread."""
    stats = store.period_stats(30)
    total = store.total_xp()
    out_dir = DATA_DIR / "wrapped"
    out_dir.mkdir(exist_ok=True)
    path = wrapped.render(
        stats, total, total // 100 + 1, store.streak(),
        str(out_dir / f"wrapped-{datetime.date.today():%Y-%m}.html"),
    )
    recap = brain.recap(store.xp_events_since(30), context_block())
    return path, recap


async def cmd_delete(update, context):
    """Wipe the stored wrapped pages — they earn their keep, then they go."""
    out_dir = DATA_DIR / "wrapped"
    files = sorted(out_dir.glob("*.html")) if out_dir.exists() else []
    if not files:
        await _say(update.message, "No wrapped pages on disk. Nothing to wipe.")
        return
    size = sum(f.stat().st_size for f in files)
    for f in files:
        f.unlink()
    await _say(
        update.message,
        f"Wiped {len(files)} wrapped page(s), freed {size / 1024:.0f} KB.",
    )


async def cmd_score(update, context):
    total = store.total_xp()
    level = total // 100 + 1
    progress = total % 100
    bar = "█" * (progress // 10) + "░" * (10 - progress // 10)
    lines = [f"LEVEL {level} — {total} XP", f"{bar} {progress}/100 to next"]
    streak = store.streak()
    if streak > 1:
        lines.append(f"Streak: {streak} days")
    for row in store.xp_by_skill():
        lines.append(f"  {row['skill']}: {row['xp']} XP ({row['events']} moves)")
    await _say(update.message,"\n".join(lines))


async def cmd_watch(update, context):
    name = " ".join(context.args).strip()
    if not name:
        groups = store.watched_groups()
        msg = (
            "Watching:\n" + "\n".join(f"- {g}" for g in groups)
            if groups
            else "No groups watched. /watch Exact Group Name — spelled like in WhatsApp."
        )
        await _say(update.message, msg)
        return
    store.watch_group(name)
    await _say(
        update.message,
        f"Watching {name}. The daily scan pulls its deadlines; you confirm each.",
    )


async def cmd_unwatch(update, context):
    name = " ".join(context.args).strip()
    if not name:
        await _say(update.message, "Use: /unwatch Exact Group Name")
        return
    store.unwatch_group(name)
    await _say(update.message, f"Stopped watching {name}.")


async def _run_reader(groups):
    """Run the WhatsApp reader as its own process.

    The reader drives a real browser. Kept out of Herald's process so a
    browser crash or hang kills the reader and never the bot.
    """
    cmd = [
        sys.executable,
        str(Path(__file__).with_name("whatsapp_web.py")),
        "scan",
        *groups,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=180)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise RuntimeError("the reader timed out — try /scan again")
    if proc.returncode != 0:
        lines = err.decode(errors="replace").strip().splitlines()
        raise RuntimeError(lines[-1] if lines else "the reader crashed")
    return out.decode(errors="replace")


async def _scan(chat_id, send):
    groups = store.watched_groups()
    if not groups:
        await send("No groups watched. /watch Exact Group Name first.")
        return
    try:
        blob = await _run_reader(groups)
    except Exception as e:
        await send(f"WhatsApp read failed: {e}")
        return
    if not blob.strip():
        await send("WhatsApp gave me nothing this time.")
        return
    await _start_import(send, chat_id, blob[-15000:], "your WhatsApp groups")


async def cmd_scan(update, context):
    await _say(update.message, "Reading your watched groups — give me a minute.")
    await _scan(update.effective_chat.id, lambda t: _say(update.message, t))


async def on_photo(update, context):
    f = await update.message.photo[-1].get_file()
    data = bytes(await f.download_as_bytearray())
    try:
        text = await asyncio.to_thread(brain.read_photo, data)
    except Exception:
        caption = (update.message.caption or "").strip()
        store.add_note(f"[photo, unread] {caption}".strip(), source="photo")
        await _say(update.message,
            "Filed it, but this brain can't read images yet. "
            "Tell me in words if something in it matters."
        )
        return
    store.add_note(text, source="photo")
    await _say(update.message,"Read it and stored it:\n" + text[:500])


async def on_document(update, context):
    doc = update.message.document
    if not doc:
        return
    f = await doc.get_file()
    data = bytes(await f.download_as_bytearray())
    text = await asyncio.to_thread(documents.extract, doc.file_name, data)
    if not text.strip():
        files_dir = DATA_DIR / "files"
        files_dir.mkdir(exist_ok=True)
        (files_dir / doc.file_name).write_bytes(data)
        caption = (update.message.caption or "").strip()
        store.add_note(f"[file: {doc.file_name}] {caption}".strip(), source="file")
        await _say(update.message,
            f"No readable text in {doc.file_name} — kept the raw file anyway. "
            "If it's scanned pages, photograph them instead."
        )
        return
    if documents.looks_like_chat_export(doc.file_name, text):
        await _start_import(
            lambda t: _say(update.message, t),
            update.effective_chat.id,
            text[-15000:],  # recent messages matter most
            doc.file_name,
        )
        return
    pieces = documents.chunks(text)
    for piece in pieces:
        store.add_note(piece, source="pdf")
    await _say(update.message,
        f"Read {doc.file_name} — {len(pieces)} chunk(s) stored. "
        "It's quiz fuel now: /quiz"
    )


async def on_text(update, context):
    chat_id = update.effective_chat.id
    if chat_id in _pending_quiz:
        await _grade_pending(update, chat_id)
        return
    if chat_id in _pending_import:
        await _confirm_import(update, chat_id)
        return
    reply = await asyncio.to_thread(brain.chat, update.message.text, context_block())
    await _say(update.message,reply)


async def job_brief(context: ContextTypes.DEFAULT_TYPE):
    chat_id = store.get_fact("chat_id")
    if chat_id:
        text = await asyncio.to_thread(make_brief)
        await _send(context.bot, chat_id, text)


async def job_recap(context: ContextTypes.DEFAULT_TYPE):
    """Last day of the month: the Wrapped page arrives, unasked."""
    chat_id = store.get_fact("chat_id")
    if not chat_id:
        return
    path, recap = await asyncio.to_thread(_make_wrapped)
    month = datetime.date.today().strftime("%B")
    await _send(context.bot, chat_id, recap)
    with open(path, "rb") as f:
        await context.bot.send_document(
            chat_id=int(chat_id),
            document=f,
            filename=Path(path).name,
            caption=f"Your {month} wrapped — open it in a browser. "
            "/delete wipes it when you're done.",
        )


async def job_whatsapp(context: ContextTypes.DEFAULT_TYPE):
    """Every evening: watched groups -> candidates -> you confirm."""
    chat_id = store.get_fact("chat_id")
    if chat_id and store.watched_groups():
        await _scan(int(chat_id), lambda t: _send(context.bot, chat_id, t))


async def job_xp(context: ContextTypes.DEFAULT_TYPE):
    chat_id = store.get_fact("chat_id")
    awarded = await asyncio.to_thread(github_watch.poll)
    if awarded and chat_id:
        total = store.total_xp()
        level = total // 100 + 1
        text = await asyncio.to_thread(
            brain.announce, awarded, total, level, context_block()
        )
        await _send(context.bot, chat_id, text)


def main():
    missing = [k for k in ("TELEGRAM_BOT_TOKEN", "BRAIN_API_KEY") if not os.getenv(k)]
    if missing:
        print(f"Missing in {DATA_DIR / '.env'}: {', '.join(missing)}")
        print("Fill them in, then run again.")
        return
    store.init()
    app = ApplicationBuilder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("add", cmd_add))
    app.add_handler(CommandHandler("due", cmd_due))
    app.add_handler(CommandHandler("note", cmd_note))
    app.add_handler(CommandHandler("remember", cmd_remember))
    app.add_handler(CommandHandler("brief", cmd_brief))
    app.add_handler(CommandHandler("trajectory", cmd_trajectory))
    app.add_handler(CommandHandler("done", cmd_done))
    app.add_handler(CommandHandler("proof", cmd_proof))
    app.add_handler(CommandHandler("delete", cmd_delete))
    app.add_handler(CommandHandler("score", cmd_score))
    app.add_handler(CommandHandler("quiz", cmd_quiz))
    app.add_handler(CommandHandler("watch", cmd_watch))
    app.add_handler(CommandHandler("unwatch", cmd_unwatch))
    app.add_handler(CommandHandler("scan", cmd_scan))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.ATTACHMENT, on_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    tz = ZoneInfo(os.getenv("TIMEZONE", "Asia/Kolkata"))
    app.job_queue.run_daily(job_brief, time=datetime.time(hour=8, tzinfo=tz))
    app.job_queue.run_monthly(
        job_recap, when=datetime.time(hour=19, tzinfo=tz), day=-1  # last day of month
    )
    app.job_queue.run_repeating(job_xp, interval=6 * 3600, first=60)
    app.job_queue.run_daily(job_whatsapp, time=datetime.time(hour=21, tzinfo=tz))

    print("Herald is live. Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
