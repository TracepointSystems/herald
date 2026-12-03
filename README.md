# Herald

Deadline bots watch what college demands of you.
Herald watches what you're **becoming**.

It keeps a living model of you — your skills, your shipped work, your people —
forecasts where you're heading, and turns progress into a game.

## The three jobs

1. **The mirror** — your living record. "What did I do this semester?"
   answered with receipts: work shipped, problems solved, skills gained.
2. **The forecast** — `/trajectory` toward real goals: placement season,
   skill targets. "At this pace you arrive with 40 DSA problems and no
   shipped project. Here is the gap."
3. **The game** — XP for output, not obedience: commits, shipped projects,
   quiz wins. Bosses are exams, interviews and milestones.

## What it deliberately is not

- **Not a deadline feed.** Deadlines are side quests here — capped, backgrounded,
  never the main quest.
- **Not a notes cabinet.** Notes are XP fuel and quiz material, nothing more.
- **Not college software.** Its data comes from what you DO — GitHub, quizzes,
  check-ins — not from what institutions announce. If you dropped out tomorrow,
  Herald would still have plenty to say.

## Commands

| Command | Does |
|---|---|
| `/add title \| YYYY-MM-DD \| course` | Log a side quest |
| `/due` | Side quests standing |
| `/note text` | File material, never organize it |
| `/quiz` | Prove a skill; calibrates your map *(phase 1)* |
| `/score` | Character sheet: XP, levels, streak *(phase 1)* |
| `/proof` | Your receipts, compiled *(phase 1)* |
| `/trajectory` | Where you're heading, per goal *(phase 2)* |
| `/brief` | Today's quest briefing, on demand |
| *(any photo)* | Read, filed, quizzable |

## Docs

| File | Inside |
|---|---|
| `PLAN.md` | The model of you, the three jobs, the hard rules |
| `MVP.md` | Week-one scope + checklist |
| `ARCHITECTURE.md` | Parts, data flow, RAM budget |
| `ROADMAP.md` | Phase 0 → always-on |

## Run it

```powershell
pip install -r requirements.txt
copy .env.example D:\RADAR-DATA\.env   # fill in your keys + GitHub username
python bot.py
```

Code lives in `D:\RADAR`, keys + database in `D:\RADAR-DATA`.
Laptop-first: polling bot, Gemini free tier, ~500 MB RAM, no server.
