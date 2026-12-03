# Herald — MVP Scope

**Goal:** the model is about YOU, not your semester.
Test (the dropout test): would this feature exist if the user had no college?
If not, it's friend-1 territory — cap it or cut it.

## In scope

| Feature | The point |
|---|---|
| Capture: photo/text → filed | Model input |
| `/add`, `/due` | Side-quest board. Capped, backgrounded |
| `/quiz` + stored scores | Proves skill; calibrates the skill map |
| GitHub watcher | Daily poll of your public activity → XP. The killer feature |
| `/score` | Character sheet: skill XP, levels, streak |
| `/proof` | "What did I do this month?" — receipts, compiled |
| Morning briefing | Main quest (skills/output) first, side quests last |

The GitHub watcher is the friend-killer: output becomes XP without you
saying a word. No deadline API can produce that.

## Out of scope (later, or never)

- Google Classroom / WhatsApp sync — side-quest importers, phase 4
- Notes browsing or search UI — never
- People CRM — phase 3
- Hosting

## Done-when checklist

- [ ] A commit on GitHub appears as XP without you telling Herald
- [ ] `/score` shows skill XP and levels that actually move
- [ ] `/proof` answers "what did I do this month?" with real receipts
- [ ] Morning briefing leads with your main quest; deadlines come last
- [ ] `/quiz` scores shift the skill map

## Setup

1. Telegram → `@BotFather` → `/newbot` → copy token
2. [Google AI Studio](https://aistudio.google.com) → free API key
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env`, fill in the values
   (add your GitHub username for the watcher)
5. `python bot.py` → send `/start` to your bot

Runs entirely on your laptop. ~500 MB RAM. No server.
