# Herald

One companion who knows the whole you.

Sometimes your game master. Sometimes your oracle. Sometimes just the friend
who says *"UV is 6, you'll get tanned — don't go out till 4."*

## The five modes

1. **The friend** — everyday life: sun, sport, sleep, people. Warm, funny, knows you.
2. **The aide** — files your deadlines and notes invisibly. Never asks you to organize.
3. **The game master** — bosses, quests, XP when you need a push. Fun, not guilt.
4. **The oracle** — `/trajectory`, what-if. Honest answers to big questions.
5. **The mirror** — `/proof`: your receipts, always current.

One brain, one memory, one chat. The modes are moods, not apps.

## Why it's not the other bots

- **Not a deadline feed.** Deadlines are side quests — they never lead the message.
- **Not a notes cabinet.** Notes are fuel for quizzes, never a place you browse.
- **Not a productivity app.** You never maintain it. It tracks you invisibly
  and shows up as a person. The system serves you, not the reverse.

## The engine underneath

A living model of you: skills, output, people, obligations, life context.
That's why the friend mode works — "you'll get tanned" only lands if it knows
your skin, your schedule AND the sun. Deadline bots model your semester.
Herald models you.

## Commands

| Command | Does |
|---|---|
| `/add title \| YYYY-MM-DD \| course` | Log a side quest |
| `/due` | Side quests standing |
| `/note text` | File material, never organize it |
| `/quiz` | Prove a skill from your own notes *(phase 2)* |
| `/score` | Character sheet: XP, levels, streak *(phase 1)* |
| `/proof` | Your receipts, compiled *(phase 3)* |
| `/trajectory` | Where you're heading *(phase 2)* |
| `/brief` | Today's briefing, on demand |
| *(any photo)* | Read, filed, quizzable |

## Docs

| File | Inside |
|---|---|
| `PLAN.md` | The five modes, the engine, the hard rules |
| `MVP.md` | Week-one scope + checklist |
| `ARCHITECTURE.md` | Parts, data flow, RAM budget |
| `ROADMAP.md` | Phase 0 → always-on |

## Run it

```powershell
pip install -r requirements.txt
copy .env.example D:\RADAR-DATA\.env   # fill in your keys + GitHub username
python bot.py
```

Code lives in `D:\RADAR`, keys + database in `D:\RADAR-DATA`.
Laptop-first: polling bot, Gemini free tier, ~500 MB RAM, no server.
