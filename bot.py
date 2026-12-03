"""Radar — Telegram bot. Gathers context, hands judgment to the brain."""
import asyncio
import datetime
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
import store
import weather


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
    return "\n".join(lines)


def make_brief():
    return brain.brief(context_block())


async def cmd_start(update, context):
    store.set_fact("chat_id", str(update.effective_chat.id))
    await update.message.reply_text(
        "Herald online. I track what you make, and where it's taking you.\n"
        "/add deadline | /due | /note | /remember a fact | /brief\n"
        "or just talk to me."
    )


async def cmd_add(update, context):
    parts = [p.strip() for p in " ".join(context.args).split("|")]
    if len(parts) < 2:
        await update.message.reply_text("Use: /add title | YYYY-MM-DD | course")
        return
    store.add_deadline(parts[0], parts[1], parts[2] if len(parts) > 2 else "")
    await update.message.reply_text(f"Side quest logged: {parts[0]}, due {parts[1]}.")


async def cmd_due(update, context):
    rows = store.open_deadlines()
    if not rows:
        await update.message.reply_text("Nothing due. Suspiciously free.")
        return
    msg = "\n".join(f"- {r['title']} ({r['course']}) — {r['due']}" for r in rows)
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


async def on_text(update, context):
    reply = await asyncio.to_thread(brain.chat, update.message.text, context_block())
    await update.message.reply_text(reply)


async def job_brief(context: ContextTypes.DEFAULT_TYPE):
    chat_id = store.get_fact("chat_id")
    if chat_id:
        text = await asyncio.to_thread(make_brief)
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
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    tz = ZoneInfo(os.getenv("TIMEZONE", "Asia/Kolkata"))
    app.job_queue.run_daily(job_brief, time=datetime.time(hour=8, tzinfo=tz))

    print("Herald is live. Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
