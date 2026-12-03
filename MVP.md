# Herald — MVP Scope

**Goal:** one command no friend's bot can imitate.
Test: does this feature need the *model*, or just a pipe? Pipes don't ship.

## In scope

| Feature | The point |
|---|---|
| Capture: photo/text → filed, `/add`, `/due` | Game state input |
| Morning quest briefing | Bosses with HP (days left), one plan |
| `/quiz` + stored scores | Calibrates readiness per subject |
| `/trajectory` | **The demo.** Per-subject forecast from your real record |
| What-if questions | "What if I skip 3 days?" → cascade + recovery plan |
| XP + `/score` | Submissions + quiz wins → character sheet |

`/trajectory` is the friend-killer. A feed tells you what's due;
Herald shows you what happens next.

## Out of scope (later, or never)

- Google Classroom / WhatsApp sync — feeds; late-phase optional inputs
- Notes browsing or search UI — never
- Streaks, debriefs, hosting (phase 2+)

## Done-when checklist

- [ ] Photo of notes → filed → `/quiz` builds 5 questions from them
- [ ] Quiz scores are stored and change what `/trajectory` says
- [ ] `/trajectory` gives a per-subject forecast from your real record
- [ ] "What if I take 3 days off?" gets a cascade + recovery plan
- [ ] `/score` shows XP and levels that actually move

## Setup

1. Telegram → `@BotFather` → `/newbot` → copy token
2. [Google AI Studio](https://aistudio.google.com) → free API key
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env`, fill in the values
5. `python bot.py` → send `/start` to your bot

Runs entirely on your laptop. ~500 MB RAM. No server.
