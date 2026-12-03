# Radar — Roadmap

## Phase 0 — Skeleton ✅ (this scaffold)
Bot runs, stores deadlines/notes, reads photos, sends a morning brief.
Exit: every box in MVP.md ticked.

## Phase 1 — Smart core
- Add deadlines in plain words: "math test next friday" → parsed, stored
- `/done <name>` marks a deadline complete
- Brain sees due-date countdowns ("due in 2 days") not raw dates
- `/remember` for facts about you (gym time, subjects, weak spots)
Exit: a week of real use without touching the database by hand.

## Phase 2 — Feeds
- Google Classroom API: courses, assignments, due dates → auto-imported
- WhatsApp: group chat export → Gemini pulls out dates and tasks → you confirm
- `/radar` command: everything on your plate, ranked by urgency
Exit: you stop entering deadlines by hand.

## Phase 3 — Proactive
- Evening debrief: what slipped, what it rescheduled
- Nudge timing: learns you start work late, warns earlier for hard subjects
- Stall detection: "you haven't touched X in 5 days"
Exit: Radar messages you first more often than you message it.

## Phase 4 — Study brain
- Quiz mode: questions from YOUR notes, missed ones come back reworded
- Note search with embeddings (small local model, ~200 MB)
- Exam countdowns with auto study-plan blocks
Exit: notes stop being storage and start being material.

## Later — Always-on
- Free hosting: Oracle Cloud free tier or a Raspberry Pi
- Persona dial: how much wit, how much nag
- Friends' instances: one Radar per person, shared class facts
