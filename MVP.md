# Herald — MVP Scope

**Goal:** visibly different from both friends in week one.
Test: if a friend could build it with one API, it is not in the MVP.

## In scope

| Feature | Why it is different |
|---|---|
| Chat capture: photo/text → filed | Input only; you never browse |
| `/add`, `/due` | Table stakes, kept minimal |
| Morning plan | Deadlines + UV + free time → one instruction |
| `/quiz` | 5 questions from YOUR notes; missed ones return reworded |
| Follow-up | "Did you submit?" after each deadline; score tracked |

The last two are the whole point:
notes become exams (beats the cabinet), pings become outcomes (beats the feed).

## Out of scope (later, or never)

- Google Classroom / WhatsApp sync — friend 1's whole project; late-phase optional input
- Notes browsing or search UI — friend 2's whole project; never
- Hosting, habits, multiplayer

## Done-when checklist

- [ ] Photo of a handout comes back filed as a note
- [ ] `/quiz` makes 5 questions from stored notes and re-asks a missed one
- [ ] After a deadline passes, Herald asks "submitted?" and keeps score
- [ ] Morning brief reads like an instruction, not a list
- [ ] Free-text chat still works with full context

## Setup

1. Telegram → `@BotFather` → `/newbot` → copy token
2. [Google AI Studio](https://aistudio.google.com) → free API key
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env`, fill in the values
5. `python bot.py` → send `/start` to your bot

Runs entirely on your laptop. ~500 MB RAM. No server.
