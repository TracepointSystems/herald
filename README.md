# Herald

Every student bot does the same two tricks: it pings you about deadlines,
or it holds your notes. Neither of those is Herald's job.

Herald's job starts *after* you know — the starting, the finishing, the submitting.

## The loop

**Capture → Plan → Act → Follow up**

1. **Capture** — throw anything at the chat: a photo of a handout, a forward,
   "math test friday". Filed. You never open a second app.
2. **Plan** — "DBMS tonight 7–9. Your week-4 notes cover it."
   One instruction, not a list of pings.
3. **Act** — `/quiz` turns your own notes into an exam.
   Miss a question and it comes back reworded.
4. **Follow up** — after every deadline: "did you submit?"
   Done-vs-slipped is tracked. Pings become outcomes.

## What it deliberately is not

- **Not a deadline feed.** A feed tells you what's due. Herald asks what you did about it.
- **Not a notes cabinet.** Notes here are fuel for quizzes and drafts, not a place you browse.

## Commands

| Command | Does |
|---|---|
| `/add title \| YYYY-MM-DD \| course` | Put a deadline on the radar |
| `/due` | What's open |
| `/note text` | File a thought, never organize it |
| `/quiz` | Exam built from your own notes *(phase 1)* |
| `/score` | Done vs slipped this week *(phase 1)* |
| `/brief` | Today's plan, on demand |
| *(any photo)* | Read, filed, quizzable |

## Docs

| File | Inside |
|---|---|
| `PLAN.md` | The bet, the loop, the hard rules |
| `MVP.md` | Week-one scope + checklist |
| `ARCHITECTURE.md` | Parts, data flow, RAM budget |
| `ROADMAP.md` | Phase 0 → always-on |

## Run it

```powershell
pip install -r requirements.txt
copy .env.example D:\RADAR-DATA\.env   # fill in your two keys
python bot.py
```

Code lives in `D:\RADAR`, keys + database in `D:\RADAR-DATA`.
Laptop-first: polling bot, Gemini free tier, ~500 MB RAM, no server.
