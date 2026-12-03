# Herald — Master Plan

**One line:** deadline bots watch what college demands of you. Herald watches what you're becoming.

## The 30% problem

Both friends' bots — and our first drafts — model the same thing: **the semester**.
Deadlines, notes, submissions. Change the wrapper (assistant, simulator, game)
and it's still college admin underneath. Same domain, same data, same smell.

The 70% move: keep the engine (model + forecast + game), change its subject.
Herald doesn't model your semester. **It models you.**

## The model of you

| Layer | What it holds | Fed by |
|---|---|---|
| Skills | Skill map, XP per skill | Quizzes, check-ins |
| Output | Everything you ship | GitHub, photos, "I made X" |
| People | Professors, seniors, teammates | Chat capture |
| Obligations | Deadlines — side quests only | `/add`, optional feeds |

Friend 1's data comes from institutions. Friend 2's comes from files.
Herald's data comes from what you **do**. If you dropped out tomorrow, their
bots would have nothing left to say. Herald still has your skills, your output,
your people. That is the 70%.

## The three jobs

1. **The mirror** — your living record. "What did I do this semester?" answered
   with receipts: work shipped, problems solved, skills gained. A portfolio
   that's always current because it's built from events, not memory.
2. **The forecast** — `/trajectory` toward real goals: placement season, skill
   targets. "At this pace you hit placements with 40 DSA problems and no shipped
   project. Here is the gap." Deadlines are weather, not the forecast.
3. **The game** — XP for output, not obedience: commits, shipped projects, quiz
   wins, promises kept to people. Bosses are exams, interviews and milestones.
   Deadlines are side quests.

## What the friends' projects are, in this frame

| | Their model | Question answered |
|---|---|---|
| Friend 1 | Your deadlines | What does college want? |
| Friend 2 | Your notes | Where is my material? |
| Herald | **You** | Who am I becoming, and am I winning? |

To copy this, friend 1 would have to abandon his foundation, not polish it.

## Hard rules

- College admin is a side quest: never more than a supporting line in any briefing.
- Data from doing, not institutions: GitHub, quizzes, check-ins before Classroom APIs.
- Feeds stay optional late-phase side-quest importers.
- No notes browsing. Notes are XP fuel and quiz material.
- **The dropout test:** would this feature exist if the user had no college?
  If not, it ships capped or not at all.

## The goal (v1.0)

1. Skill map + XP that moves from real doing
2. `/proof` — your receipts, compiled on demand
3. `/trajectory` — forecast toward goals, not just dates
4. GitHub watcher — output becomes XP without you saying a word
5. People layer — who you know, kept warm

## Principles

- Laptop-first. Polling bot, Gemini free tier, ~500 MB RAM, no server.
- Two folders on D: `D:\RADAR` (code), `D:\RADAR-DATA` (keys + database).
- Your data stays local: one SQLite file.

## Phases

| Phase | Name | Output |
|---|---|---|
| 0 | Skeleton | Bot answers, stores, briefs (done) |
| 1 | The mirror | Skill map, GitHub XP, `/score`, `/proof` |
| 2 | The oracle | `/trajectory` toward goals, what-if |
| 3 | The people | CRM lite, referral nudges |
| 4 | Feeds + always-on | Side-quest importers, free hosting |

Details in ROADMAP.md. Week-one scope in MVP.md. Parts in ARCHITECTURE.md.
