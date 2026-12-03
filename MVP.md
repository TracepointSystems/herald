# Radar — MVP Scope

**Goal:** useful in week one. Everything else waits.

## In scope

| Feature | How |
|---|---|
| Chat with memory | Free text → Gemini, with your deadlines + notes as context |
| Add a deadline | `/add DBMS assignment | 2026-12-05 | DBMS` |
| List deadlines | `/due` |
| Save a note | `/note anything worth remembering` |
| Photo → note | Send a photo of a handout; Gemini reads it, Radar stores it |
| Morning brief | 8:00 daily: UV + open deadlines, written by the brain |
| On-demand brief | `/brief` anytime |

## Out of scope (later phases)

- WhatsApp group scraping
- Google Classroom sync
- Quiz mode
- Habit tracking, evening debrief
- Hosting / 24-7 uptime

## Done-when checklist

- [ ] `python bot.py` runs with no errors
- [ ] `/add` then `/due` shows the deadline
- [ ] Free-text question ("what's due this week?") gets a smart answer
- [ ] A photo of a handwritten note comes back as stored text
- [ ] `/brief` returns UV + deadlines in one message
- [ ] Morning brief arrives by itself at 8:00

## Setup

1. Telegram → `@BotFather` → `/newbot` → copy token
2. [Google AI Studio](https://aistudio.google.com) → free API key
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `D:\RADAR-DATA\.env`, fill in the values
5. `python bot.py` → send `/start` to your bot

Runs entirely on your laptop. ~500 MB RAM. No server.
