# Herald — Master Plan

**One line:** a flight simulator for your semester. It shows you where you're
heading, lets you play what-if, and turns getting there into a game you want to win.

## Why the old foundation was wrong

Every student bot — both friends' included — stands on the same foundation:
**information flow**. Data comes in from somewhere (Classroom, WhatsApp, a notes
folder) and the bot's job is to move it to you. A pipe with a nice voice is
still a pipe. Any feature built on that foundation can be copied in a weekend.

But you already roughly know when your deadlines are, and knowing doesn't move you.
The real problems are different: you can't see consequences until they arrive,
and doing the work is boring.

## The new foundation

Herald keeps a **living model of your semester** — and everything it does is
reasoning or play over that model. Three pillars:

1. **Trajectory** — every deadline, submission and quiz score updates the model.
   Ask "where am I heading?" and get a per-subject forecast: current pace →
   likely outcome. A pipe can't answer this. A pipe has no model.

2. **What-if** — "What if I take the fest weekend off?" Herald plays the
   semester forward and shows the cascade: what slips, what it costs, and the
   recovery plan. A simulator, not a reminder.

3. **The game** — deadlines are bosses with HP (days left). Submissions and quiz
   wins grant XP. Each subject is a skill tree. The morning message is a quest
   briefing. Streaks punish slacking before the grade does.

## What the friends' projects are, in this frame

| | Their foundation | Herald's foundation |
|---|---|---|
| Friend 1 | Information: what's due | Consequence: what happens if you keep this up |
| Friend 2 | Location: where the notes are | Capability: how ready you actually are |

They answer *what* and *where*. Herald answers *what happens* and *am I winning*.
To copy it, they'd have to rebuild from the foundation up.

## What carries over — and what it becomes

| Was (pipe thinking) | Becomes (model thinking) |
|---|---|
| Photo/notes capture | Game state feeding the model |
| `/quiz` | Training grounds; scores calibrate subject risk |
| Follow-up ("did you submit?") | Game events: XP granted, or a failed quest |
| Morning brief | Quest briefing from the game master |
| Habit timing | Makes the trajectory honest |

## Hard rules

- Feeds (Classroom, WhatsApp) stay optional late-phase inputs.
  The product is the model, not the pipe.
- No notes browsing, ever. Notes are XP fuel.
- Forecasts are honest: judgment over your real record, never fake precision.
- The game serves the outcome, not the reverse. A mechanic that doesn't
  change behavior gets cut.

## The goal (v1.0)

1. `/trajectory` — where you're heading, per subject, narrated straight
2. What-if — play the semester forward before you live it
3. XP + character sheet — `/score` shows your build
4. Boss deadlines with HP, quest briefings
5. Quiz-driven calibration: the model knows how ready you are

## Principles

- Laptop-first. Polling bot, Gemini free tier, ~500 MB RAM, no server.
- Two folders on D: `D:\RADAR` (code), `D:\RADAR-DATA` (keys + database).
- Your data stays local: one SQLite file.
- The name fits the job: a herald announces what's *coming*.

## Phases

| Phase | Name | Output |
|---|---|---|
| 0 | Skeleton | Bot answers, stores, briefs (done) |
| 1 | The oracle | `/trajectory`, what-if, XP + `/score`, quiz calibration |
| 2 | The game master | Bosses, streaks, check-ins, evening debrief |
| 3 | Feeds (optional inputs) | Classroom sync, WhatsApp export ingest |
| 4 | Always-on | Free hosting, persona dial |

Details in ROADMAP.md. Week-one scope in MVP.md. Parts in ARCHITECTURE.md.
