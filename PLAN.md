# Herald — Master Plan

**One line:** their bots remind you and store things. Herald gets you through the week.

## The two projects we are NOT

| | Friend 1 (feed) | Friend 2 (cabinet) |
|---|---|---|
| Flow | Classroom/WhatsApp in, pings out | Notes in, links out |
| You still | Plan, start, finish, remember alone | Read, revise, organize alone |
| Ceiling | You don't miss a date | You don't lose a file |

Both move data from A to B. Neither touches what happens after you know.

## Herald's bet

Knowing what's due was never the hard part. Doing it is.
Herald owns the gap between knowing and doing:

**Capture → Plan → Act → Follow up**

1. **Capture** — throw anything at the chat: photo of a handout, a forward,
   "math test friday". Herald files it. You never open a second app.
2. **Plan** — deadlines + free time + your track record → one instruction:
   "DBMS tonight 7–9, your week-4 notes cover it." Not a ping list; a decision.
3. **Act** — Herald works with you: quizzes you from YOUR notes, drafts the
   assignment skeleton, summarizes the 60 unread class messages.
   This is the part neither friend has.
4. **Follow up** — after every deadline: "did you submit?" Slippage tracked,
   timing learned, tomorrow's nudge adjusted. Notifications become outcomes.

## Hard rules (these keep us different)

- Feeds (Classroom, WhatsApp) are optional late-phase inputs, never the product.
  If friend 1 could build it with one API, it is not a Herald feature.
- No notes browsing, ever. Notes are fuel for quizzes, drafts and context —
  not a place you visit. That is friend 2's whole project and we leave it to him.
- Every feature must close a loop, not move data.

## The goal (v1.0)

1. Chat-only capture: photo, forward, text
2. Daily plan, not a reminder list
3. Prep mode: quizzes + drafts from your own material
4. Follow-up loop with a weekly scorecard
5. Habit model: knows when you work, warns at your moment

## Principles

- Laptop-first. Polling bot, Gemini free tier, ~500 MB RAM, no server.
- Two folders on D: `D:\RADAR` (code), `D:\RADAR-DATA` (keys + database).
- Your data stays local: one SQLite file.

## Phases

| Phase | Name | Output |
|---|---|---|
| 0 | Skeleton | Bot answers, stores, briefs (done) |
| 1 | The loop | /quiz, follow-up + scorecard, /done |
| 2 | Knows you | Habit timing, stall detection, evening debrief |
| 3 | Feeds (optional inputs) | Classroom sync, WhatsApp export ingest |
| 4 | Always-on | Free hosting, persona dial |

Details in ROADMAP.md. Week-one scope in MVP.md. Parts in ARCHITECTURE.md.
