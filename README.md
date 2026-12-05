# Herald

Most chatbots wait for questions. This one texts you first.

> **Herald, 7:58 am**
> UV hits 7 by 11, and your football's at 4 — leave after 3, it drops to 2.
> DBMS due Friday, 0% started. Tonight 7–9 is free. Take it.

It keeps your deadlines, notes, GitHub, schedule and weather in one picture,
and pings you when something in that picture needs you. Not a feed you go check.
A person who knows your life, tapping your shoulder.

## What it does

- Sends one message each morning: today's plan, plus one thing about your actual life.
- Watches your GitHub. Commits earn XP without you telling it anything.
- Speaks up on its own when it matters: a deadline closing in, a plan going stale.
- Files whatever you send it: photos of handouts, deadlines, random notes. You never organize anything.
- Reads your PDFs (lecture decks, handouts) and turns them into quiz fuel.
- `/remember` tells it a fact about you, once. It never forgets.
- `/quiz` builds a test from your own notes.
- `/score` shows your XP and levels, when you care to look.
- `/trajectory` reads your record and tells you where you're heading.
- `/proof` answers "what did I actually do this month?" from the record, not your memory.
- On the last day of each month, one message you can't pull early: your Wrapped — an interactive page with your XP, top skill, best day and the title you earned, plus one pattern it noticed. `/delete` wipes the file after you've seen it.
- Reads your WhatsApp groups for deadlines, read-only: `/watch Exact Group Name`, then a nightly 9 pm scan (or `/scan` now) lists what it found — nothing lands on the radar until you pick it. One-time setup: `python whatsapp_web.py` and scan the QR. A WhatsApp chat export file sent to the bot works the same way, no browser needed.

## What it won't do

- Store your WhatsApp chats. The reader is read-only; raw chat text is never saved — only candidates you confirm become deadlines.
- Nag you about deadlines. They show up in the morning message, that's all.
- Let you "browse" notes. Notes exist to be quizzed from, not organized.
- Shame you about streaks. No guilt mechanics.
- Track your people. No contact logging, no "you haven't talked to X" — your personal life stays yours.

## Setup

1. Telegram: `@BotFather` → `/newbot` → copy the token
2. [Groq Console](https://console.groq.com) → sign in with GitHub → API Keys → Create (free)
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env` and fill it in
5. `python bot.py`, then send `/start` to your bot

Code lives in `D:\RADAR`, keys and database in `D:\RADAR-DATA`.
Runs on a laptop: polling bot, Groq free tier, ~500 MB RAM, no server.

## Docs

- `PLAN.md` — the idea and the rules
- `MVP.md` — week-one scope and checklist
- `ARCHITECTURE.md` — parts and data flow
- `ROADMAP.md` — phases to v1.0
