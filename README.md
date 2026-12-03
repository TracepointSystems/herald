# Herald

Every student bot is a pipe: deadlines flow in, pings flow out.
Herald is not a pipe. It's a **flight simulator for your semester** —
it shows you where you're heading, lets you play what-if,
and turns getting there into a game you want to win.

## How it plays

1. **Capture** — throw anything at the chat: photo of a handout, a forward,
   "math test friday". It becomes game state.
2. **Trajectory** — `/trajectory` reads your record (deadlines, submissions,
   quiz scores) and forecasts each subject: current pace → likely outcome.
3. **What-if** — "what if I take the fest weekend off?" → the cascade,
   the cost, the recovery plan.
4. **The game** — deadlines are bosses with HP. Submissions and quiz wins
   grant XP. `/score` is your character sheet.

## What it deliberately is not

- **Not a deadline feed.** A feed tells you what's due. Herald shows you what happens next.
- **Not a notes cabinet.** Notes here are XP fuel — they become quizzes,
  and quizzes calibrate your forecast.

## Commands

| Command | Does |
|---|---|
| `/add title \| YYYY-MM-DD \| course` | Put a boss on the board |
| `/due` | Bosses standing, with HP |
| `/note text` | File material, never organize it |
| `/quiz` | Training grounds: exam from your own notes *(phase 1)* |
| `/trajectory` | Where you're heading, per subject *(phase 1)* |
| `/score` | Your character sheet *(phase 1)* |
| `/brief` | Today's quest briefing, on demand |
| *(any photo)* | Read, filed, quizzable |

## Docs

| File | Inside |
|---|---|
| `PLAN.md` | The foundation, the three pillars, the hard rules |
| `MVP.md` | Week-one scope + checklist |
| `ARCHITECTURE.md` | Parts, data flow, RAM budget |
| `ROADMAP.md` | Phase 0 → always-on |

## Run it

```powershell
pip install -r requirements.txt
copy .env.example D:\RADAR-DATA\.env   # fill in your two keys
python bot.py
```

Code lives in `D:\RADAR`, keys + database in `D:\RADAR-DATA`.
Laptop-first: polling bot, Gemini free tier, ~500 MB RAM, no server.
