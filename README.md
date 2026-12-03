# Herald

Most chatbots wait for questions. Herald keeps track of your life and speaks first.

> You: whats the uv rn
> Herald: 6. You'll get tanned. Football's at 4 anyway — leave after 3, it drops to 2.

It can say that because your deadlines, notes, GitHub activity, schedule and
weather all live in one place, and everything it says comes out of that one picture.

## What it does

- Files whatever you send it: photos of handouts, deadlines, random notes. You never organize anything.
- Sends one message each morning: today's plan, plus one thing about your actual life.
- Watches your GitHub. Commits earn XP without you telling it anything.
- `/quiz` builds a test from your own notes.
- `/score` shows your XP and levels, when you care to look.
- `/trajectory` reads your record and tells you where you're heading. *(phase 2)*

## What it won't do

- Nag you about deadlines. They show up in the morning message, that's all.
- Let you "browse" notes. Notes exist to be quizzed from, not organized.
- Shame you about streaks. No guilt mechanics.

## Setup

1. Telegram: `@BotFather` → `/newbot` → copy the token
2. [Google AI Studio](https://aistudio.google.com) → free API key
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env` and fill it in
5. `python bot.py`, then send `/start` to your bot

Code lives in `D:\RADAR`, keys and database in `D:\RADAR-DATA`.
Runs on a laptop: polling bot, Gemini free tier, ~500 MB RAM, no server.

## Docs

- `PLAN.md` — the idea and the rules
- `MVP.md` — week-one scope and checklist
- `ARCHITECTURE.md` — parts and data flow
- `ROADMAP.md` — phases to v1.0
