"""Radar — Telegram bot. Gathers context, hands judgment to the brain."""
import asyncio
import datetime
import json
import os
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

_pending_quiz = {}  # chat_id -> list of (item_id, question, answer)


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
    cold = store.people_going_cold(14)
    if cold:
        lines.append("PEOPLE GOING COLD:")
        lines += [
            f"- {p['name']} ({p['context']}), no contact in {p['silent_days']}d"
            for p in cold
        ]
    return "\n".join(lines)


def make_brief():
    return brain.brief(context_block())


async def cmd_start(update, context):
    store.set_fact("chat_id", str(update.effective_chat.id))
    await update.message.reply_text(
        "Herald online. I track what you make, and where it's taking you.\n"
        "/add | /due | /done | /note | /remember | /brief | /score | /quiz\n"
        "/trajectory | /proof | /person | /met | /people\n"
        "or just talk to me."
        "or just talk to me."
    )


async def cmd_add(update, context):
    parts = [p.strip() for p in " ".join(context.args).split("|")]
    if len(parts) < 2:
        await update.message.reply_text("Use: /add title | YYYY-MM-DD | course")
        return
    store.add_deadline(parts[0], parts[1], parts[2] if len(parts) > 2 else "")
    await update.message.reply_text(f"Side quest logged: {parts[0]}, due {parts[1]}.")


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
        await update.message.reply_text("No bosses on the field. Suspiciously free.")
        return
    msg = "\n".join(_boss_line(r) for r in rows)
    await update.message.reply_text(msg)


async def cmd_note(update, context):
    text = " ".join(context.args).strip()
    if not text:
        await update.message.reply_text("Use: /note anything worth remembering")
        return
    store.add_note(text)
    await update.message.reply_text("Noted.")


async def cmd_remember(update, context):
    text = " ".join(context.args).strip()
    if not text:
        await update.message.reply_text(
            "Use: /remember a fact about you — e.g. /remember i tan easily"
        )
        return
    store.add_note(text, source="fact")
    await update.message.reply_text("Locked in. I won't forget that one.")


async def cmd_brief(update, context):
    text = await asyncio.to_thread(make_brief)
    await update.message.reply_text(text)


async def cmd_trajectory(update, context):
    text = await asyncio.to_thread(brain.trajectory, context_block())
    await update.message.reply_text(text)


async def cmd_proof(update, context):
    events = store.xp_events_since(30)
    text = await asyncio.to_thread(brain.proof, events, context_block())
    await update.message.reply_text(text)


async def cmd_person(update, context):
    parts = [p.strip() for p in " ".join(context.args).split("|")]
    if not parts[0]:
        await update.message.reply_text("Use: /person name | who they are")
        return
    store.add_person(parts[0], parts[1] if len(parts) > 1 else "")
    await update.message.reply_text(f"On the map: {parts[0]}. I'll keep them warm.")


async def cmd_met(update, context):
    parts = [p.strip() for p in " ".join(context.args).split("|")]
    if not parts[0]:
        await update.message.reply_text("Use: /met name | what happened (optional)")
        return
    row = store.log_contact(parts[0], parts[1] if len(parts) > 1 else "")
    if not row:
        await update.message.reply_text(
            "I don't know them yet. /person name | who they are"
        )
        return
    await update.message.reply_text(f"Logged. {row['name']} stays warm.")


async def cmd_people(update, context):
    rows = store.people_going_cold(0)
    if not rows:
        await update.message.reply_text("No people yet. /person name | who they are")
        return
    lines = []
    for p in rows:
        ctx = f" ({p['context']})" if p["context"] else ""
        tag = " ❄" if p["silent_days"] >= 14 else ""
        lines.append(f"- {p['name']}{ctx} — {p['silent_days']}d ago{tag}")
    await update.message.reply_text("\n".join(lines))


async def cmd_done(update, context):
    part = " ".join(context.args).strip()
    if not part:
        await update.message.reply_text("Use: /done part of the title — e.g. /done dbms")
        return
    row = store.mark_deadline_done(part)
    if not row:
        await update.message.reply_text("No open boss matches that. /due shows the field.")
        return
    store.award_xp("grind", 10, f"boss slain: {row['title']}", source="boss")
    await update.message.reply_text(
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
        await update.message.reply_text(
            "No material yet. Send me notes or photos first, then quiz."
        )
        return
    weak = store.weak_quiz_items()
    weak_pairs = [(w["question"], w["answer"]) for w in weak]
    notes_text = "\n".join(n["content"][:800] for n in notes)
    raw = await asyncio.to_thread(brain.make_quiz, notes_text, weak_pairs)
    parsed = _parse_quiz(raw)
    if not parsed:
        await update.message.reply_text("Brain fumbled the quiz. Try /quiz again.")
        return
    items = []
    topic = " ".join(context.args)[:60] if context.args else ""
    for q, a in parsed:
        items.append((store.add_quiz_item(topic, q, a), q, a))
    _pending_quiz[chat_id] = items
    lines = ["Quiz time. Answer all, then send your answers in one message.\n"]
    lines += [f"{i}. {q}" for i, (_, q, _) in enumerate(items, 1)]
    await update.message.reply_text("\n".join(lines))


async def _grade_pending(update, chat_id):
    items = _pending_quiz.pop(chat_id)
    questions = [(q, a) for _, q, a in items]
    raw = await asyncio.to_thread(brain.grade_quiz, questions, update.message.text)
    try:
        start = raw.index("{")
        results = json.loads(raw[start:])["results"]
    except (ValueError, KeyError, json.JSONDecodeError):
        await update.message.reply_text("Grading glitched. Quiz voided — /quiz again.")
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
    await update.message.reply_text(head + "\n" + "\n".join(lines))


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
    await update.message.reply_text("\n".join(lines))


async def on_photo(update, context):
    f = await update.message.photo[-1].get_file()
    data = bytes(await f.download_as_bytearray())
    try:
        text = await asyncio.to_thread(brain.read_photo, data)
    except Exception:
        caption = (update.message.caption or "").strip()
        store.add_note(f"[photo, unread] {caption}".strip(), source="photo")
        await update.message.reply_text(
            "Filed it, but this brain can't read images yet. "
            "Tell me in words if something in it matters."
        )
        return
    store.add_note(text, source="photo")
    await update.message.reply_text("Read it and stored it:\n" + text[:500])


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
        await update.message.reply_text(
            f"No readable text in {doc.file_name} — kept the raw file anyway. "
            "If it's scanned pages, photograph them instead."
        )
        return
    pieces = documents.chunks(text)
    for piece in pieces:
        store.add_note(piece, source="pdf")
    await update.message.reply_text(
        f"Read {doc.file_name} — {len(pieces)} chunk(s) stored. "
        "It's quiz fuel now: /quiz"
    )


async def on_text(update, context):
    chat_id = update.effective_chat.id
    if chat_id in _pending_quiz:
        await _grade_pending(update, chat_id)
        return
    reply = await asyncio.to_thread(brain.chat, update.message.text, context_block())
    await update.message.reply_text(reply)


async def job_brief(context: ContextTypes.DEFAULT_TYPE):
    chat_id = store.get_fact("chat_id")
    if chat_id:
        text = await asyncio.to_thread(make_brief)
        await context.bot.send_message(chat_id=int(chat_id), text=text)


async def job_xp(context: ContextTypes.DEFAULT_TYPE):
    chat_id = store.get_fact("chat_id")
    awarded = await asyncio.to_thread(github_watch.poll)
    if awarded and chat_id:
        total = store.total_xp()
        level = total // 100 + 1
        text = await asyncio.to_thread(
            brain.announce, awarded, total, level, context_block()
        )
        await context.bot.send_message(chat_id=int(chat_id), text=text)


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
    app.add_handler(CommandHandler("person", cmd_person))
    app.add_handler(CommandHandler("met", cmd_met))
    app.add_handler(CommandHandler("people", cmd_people))
    app.add_handler(CommandHandler("score", cmd_score))
    app.add_handler(CommandHandler("quiz", cmd_quiz))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.ATTACHMENT, on_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    tz = ZoneInfo(os.getenv("TIMEZONE", "Asia/Kolkata"))
    app.job_queue.run_daily(job_brief, time=datetime.time(hour=8, tzinfo=tz))
    app.job_queue.run_repeating(job_xp, interval=6 * 3600, first=60)

    print("Herald is live. Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
