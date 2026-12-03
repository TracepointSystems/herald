# Radar — Master Plan

**One line:** a chief of staff in your pocket. It scans your life, so you don't have to.

## The idea

Not a store. Not a search box. A Telegram assistant that holds everything about you —
deadlines, notes, schedule, weather, projects, habits — and finds the **connections**
between them before you ask.

> "UV hits 7 by 11am, and your cricket is at 4 — you're fine. DBMS due Friday, 0% started.
> Your week-4 notes cover it. Free slot tonight 7–9. Block it?"

That one message fuses five data sources into a judgment. That is the product.

## Why it is not a mixture of the two friend-projects

| | Theirs | Radar |
|---|---|---|
| Direction | You pull, it gives | It pushes, you react |
| Data | One type (deadlines OR notes) | All types, fused |
| Value | Retrieval | Judgment + pattern-spotting |
| Personality | None | Knows you cram, plans around it |

## The goal (v1.0)

1. **Morning brief** — UV, today's deadlines, one nudge. Proactive, not asked.
2. **Evening debrief** — what slipped, what it moved, what it noticed.
3. **Quiz mode** — questions generated from YOUR notes, weak spots repeated.
4. **Group intel** — deadlines and notes harvested from class chats and Classroom.
5. **Project awareness** — knows what you're building, notices when you stall.
6. **Habit model** — learns your patterns, times its nudges to them.

## Principles

- **Laptop-first.** Polling bot, no server, no hosting bill. Runs on 8 GB RAM.
- **API brain.** Gemini free tier. Reads text AND photos — no separate OCR.
- **Free everything.** Open-Meteo for weather, SQLite for memory, no keys beyond two.
- **Your data stays yours.** One local SQLite file. Nothing leaves except the API call.

## Phases

| Phase | Name | Output |
|---|---|---|
| 0 | Skeleton | Bot answers, stores, briefs. (this scaffold) |
| 1 | Smart core | Plain-language dates, /done, better memory |
| 2 | Feeds | Google Classroom sync, WhatsApp group ingest |
| 3 | Proactive | Evening debrief, habit tracking, nudge timing |
| 4 | Study brain | Quiz mode, exam countdowns, note-to-test |
| Later | Always-on | Free hosting (Oracle tier / Raspberry Pi), persona |

Details in ROADMAP.md. Scope of phase 0–1 in MVP.md. Parts in ARCHITECTURE.md.
