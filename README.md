# Herald

Their bots remind you and store things. Herald gets you through the week.
Throw everything at the chat — it files it, turns your notes into quizzes,
plans your day against your free time, and follows up until it's done.

> "UV hits 7 by 11am. DBMS due Friday, 0% started. Your week-4 notes cover it.
> Free slot tonight 7–9. Block it?"

## Docs

| File | What's inside |
|---|---|
| `PLAN.md` | The idea, the goal, the phases |
| `MVP.md` | Week-one scope + setup checklist |
| `ARCHITECTURE.md` | Parts, data flow, RAM budget |
| `ROADMAP.md` | Phase 0 → always-on |

## Quick start

```powershell
pip install -r requirements.txt
copy .env.example D:\RADAR-DATA\.env   # fill in your two keys
python bot.py
```

Two folders only: code in `D:\RADAR` (safe to delete, it's on GitHub),
your keys + database in `D:\RADAR-DATA` (the folder you keep).

Then open Telegram and send `/start` to your bot.

## Commands

| Command | Does |
|---|---|
| `/add title \| YYYY-MM-DD \| course` | Add a deadline |
| `/due` | List open deadlines |
| `/note text` | Save a note |
| `/brief` | UV + deadlines, right now |
| (any text) | Ask Radar anything |
| (any photo) | Reads it, stores it as a note |
