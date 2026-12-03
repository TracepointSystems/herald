# Radar — Architecture

## Parts and jobs

| Part | File | Job |
|---|---|---|
| Bot | `bot.py` | Talks to Telegram (polling). Routes commands. Schedules the brief. |
| Brain | `brain.py` | Every Gemini call. Fuses context into answers. Reads photos. |
| Memory | `store.py` | SQLite: deadlines, notes, facts. The whole long-term memory. |
| Weather | `weather.py` | Open-Meteo API. UV + forecast. Free, no key. |
| Config | `.env` | Two keys + timezone + location. Never committed. |

## Data flow

```
You (Telegram)
   |
   v
bot.py ----commands----> store.py (SQLite, local file)
   |                         |
   |----context------------> brain.py ----> Gemini API
   |                              |
   |<-----------answer------------+
   |
weather.py (Open-Meteo) --UV--> morning brief --> you, 8:00 daily
```

Key point: **bot.py never decides anything.** It gathers context (deadlines, notes,
UV) and hands it all to brain.py. All judgment lives in the brain. That is what
makes Radar a chief of staff and not a database with a chat window.

## RAM budget

| Part | RAM |
|---|---|
| Bot + scheduler | ~100 MB |
| SQLite | ~50 MB |
| Gemini (API) | 0 MB |
| **Total** | **< 500 MB** |

Runs fine on 8 GB. The brain lives in the cloud; only its memory lives with you.

## Known MVP shortcuts (fix in later phases)

- Blocking API calls are wrapped in `asyncio.to_thread` — fine at this size.
- Context sent to Gemini is capped at recent notes; no real search yet
  (phase 4 adds embeddings for note search).
- Dates are text (`2026-12-05`). Phase 1 parses "friday" and "next week".
- One user only. Group support is a phase-2 decision, not an accident to inherit.
