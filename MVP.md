# Herald — MVP Scope

**Goal:** one chat that feels like a person who knows you — with an engine
no ordinary bot has.

## In scope

| Feature | Which mode |
|---|---|
| Persona: warm, funny, knows you | The friend |
| Life context: UV + your plans → advice, not numbers | The friend |
| Capture: photo/text → filed; `/add`, `/due` (side quests) | The aide |
| GitHub watcher → silent XP | The game master |
| `/score` — character sheet, on request | The game master |
| `/quiz` — skill proof from your own notes | Oracle fuel |
| Morning brief: main quest first, one life note, deadlines last | All modes |

## Out of scope (later, or never)

- Google Classroom / WhatsApp sync — side-quest importers, phase 5
- Notes browsing or search UI — never
- People CRM — never. No contact tracking, no kept-warm nudges
- Hosting

## Done-when checklist

- [ ] The morning brief reads like a friend wrote it, not an app
- [ ] "what's the UV" gets advice with YOUR schedule in it, not a number
- [ ] A GitHub commit earns XP without you saying a word
- [ ] `/score` and `/quiz` work and feel like play
- [ ] Deadlines show up, but never lead the message

## Setup

1. Telegram → `@BotFather` → `/newbot` → copy token
2. [Groq Console](https://console.groq.com) → sign in with GitHub → API Keys → Create (free)
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env`, fill in the values
   (add your GitHub username for the watcher)
5. `python bot.py` → send `/start` to your bot

Runs entirely on your laptop. ~500 MB RAM. No server.
