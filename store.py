"""Radar's memory. One local SQLite file: deadlines, notes, facts, XP events."""
import os
import sqlite3
from pathlib import Path

DATA_DIR = Path(os.getenv("RADAR_DATA_DIR", r"D:\RADAR-DATA"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "radar.db"


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init():
    with _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS deadlines(
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            due TEXT NOT NULL,
            course TEXT DEFAULT '',
            done INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS notes(
            id INTEGER PRIMARY KEY,
            content TEXT NOT NULL,
            source TEXT DEFAULT 'text',
            created TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS facts(
            key TEXT PRIMARY KEY,
            value TEXT
        );
        CREATE TABLE IF NOT EXISTS xp_events(
            id INTEGER PRIMARY KEY,
            skill TEXT NOT NULL,
            points INTEGER NOT NULL,
            reason TEXT NOT NULL,
            source TEXT DEFAULT 'manual',
            created TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS quiz_items(
            id INTEGER PRIMARY KEY,
            topic TEXT DEFAULT '',
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            asked INTEGER DEFAULT 0,
            wrong INTEGER DEFAULT 0,
            last_wrong INTEGER DEFAULT 0,
            created TEXT DEFAULT (datetime('now'))
        );
        """)


def add_deadline(title, due, course=""):
    with _conn() as c:
        c.execute(
            "INSERT INTO deadlines(title, due, course) VALUES(?, ?, ?)",
            (title, due, course),
        )


def open_deadlines():
    with _conn() as c:
        return c.execute(
            "SELECT * FROM deadlines WHERE done = 0 ORDER BY due"
        ).fetchall()


def mark_deadline_done(title_part):
    """Close the first open deadline whose title contains title_part. Returns it or None."""
    with _conn() as c:
        row = c.execute(
            "SELECT * FROM deadlines WHERE done = 0 AND title LIKE ? "
            "ORDER BY due LIMIT 1",
            (f"%{title_part}%",),
        ).fetchone()
        if row:
            c.execute("UPDATE deadlines SET done = 1 WHERE id = ?", (row["id"],))
        return row


def add_note(content, source="text"):
    with _conn() as c:
        c.execute("INSERT INTO notes(content, source) VALUES(?, ?)", (content, source))


def recent_notes(limit=10):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM notes WHERE source NOT IN ('fact', 'file') "
            "ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()


def facts(limit=30):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM notes WHERE source = 'fact' ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()


def set_fact(key, value):
    with _conn() as c:
        c.execute(
            "INSERT INTO facts(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )


def get_fact(key):
    with _conn() as c:
        row = c.execute("SELECT value FROM facts WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None


def award_xp(skill, points, reason, source="manual"):
    with _conn() as c:
        c.execute(
            "INSERT INTO xp_events(skill, points, reason, source) VALUES(?, ?, ?, ?)",
            (skill, points, reason, source),
        )


def xp_by_skill():
    with _conn() as c:
        return c.execute(
            "SELECT skill, SUM(points) AS xp, COUNT(*) AS events "
            "FROM xp_events GROUP BY skill ORDER BY xp DESC"
        ).fetchall()


def total_xp():
    with _conn() as c:
        row = c.execute("SELECT COALESCE(SUM(points), 0) AS t FROM xp_events").fetchone()
        return row["t"]


def recent_events(limit=20):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM xp_events ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()


def event_exists(source, reason):
    """Dedupe guard: has this exact event already been awarded?"""
    with _conn() as c:
        row = c.execute(
            "SELECT 1 FROM xp_events WHERE source = ? AND reason = ? LIMIT 1",
            (source, reason),
        ).fetchone()
        return row is not None


def streak():
    """Consecutive days with at least one XP event, counting back from today."""
    with _conn() as c:
        rows = c.execute(
            "SELECT DISTINCT date(created) AS d FROM xp_events ORDER BY d DESC"
        ).fetchall()
    days = {r["d"] for r in rows}
    import datetime as _dt
    cur = _dt.date.today()
    if cur.isoformat() not in days:
        cur -= _dt.timedelta(days=1)  # today not over yet; start from yesterday
    n = 0
    while cur.isoformat() in days:
        n += 1
        cur -= _dt.timedelta(days=1)
    return n


def xp_days(n=7):
    """XP earned in the last n days — the pace number."""
    with _conn() as c:
        row = c.execute(
            "SELECT COALESCE(SUM(points), 0) AS t FROM xp_events "
            "WHERE created >= datetime('now', ?)",
            (f"-{n} days",),
        ).fetchone()
        return row["t"]


def add_quiz_item(topic, question, answer):
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO quiz_items(topic, question, answer) VALUES(?, ?, ?)",
            (topic, question, answer),
        )
        return cur.lastrowid


def get_quiz_item(item_id):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM quiz_items WHERE id = ?", (item_id,)
        ).fetchone()


def mark_quiz_answered(item_id, correct):
    with _conn() as c:
        c.execute(
            "UPDATE quiz_items SET asked = asked + 1, "
            "wrong = wrong + ?, last_wrong = ? WHERE id = ?",
            (0 if correct else 1, 0 if correct else 1, item_id),
        )


def weak_quiz_items(limit=3):
    """Items answered wrong before — the ones that come back reworded."""
    with _conn() as c:
        return c.execute(
            "SELECT * FROM quiz_items WHERE wrong > 0 "
            "ORDER BY wrong DESC, asked ASC LIMIT ?",
            (limit,),
        ).fetchall()


def quiz_stats(topic=None):
    """Per-topic accuracy, for calibrating the skill map."""
    q = (
        "SELECT topic, SUM(asked) AS asked, SUM(wrong) AS wrong "
        "FROM quiz_items GROUP BY topic"
    )
    args = ()
    if topic:
        q = q.replace("GROUP BY", "WHERE topic = ? GROUP BY")
        args = (topic,)
    with _conn() as c:
        return c.execute(q, args).fetchall()


def xp_events_since(days=30):
    """Every XP event in the window — the raw receipts for /proof."""
    with _conn() as c:
        return c.execute(
            "SELECT * FROM xp_events WHERE created >= datetime('now', ?) ORDER BY id",
            (f"-{days} days",),
        ).fetchall()


def period_stats(days=30):
    """The wrapped card's numbers for the window: XP, moves, top skill, best day, peak hour."""
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM xp_events WHERE created >= datetime('now', ?) "
            "ORDER BY id",
            (f"-{days} days",),
        ).fetchall()
    skills = {}
    days = {}
    hours = []
    for r in rows:
        skills[r["skill"]] = skills.get(r["skill"], 0) + r["points"]
        d = r["created"][:10]
        days[d] = days.get(d, 0) + r["points"]
        try:
            hours.append(int(r["created"][11:13]))
        except (ValueError, IndexError):
            pass
    top_skill = max(skills, key=skills.get) if skills else None
    best_day = max(days, key=days.get) if days else None
    peak_hour = None
    if hours:
        from collections import Counter
        peak_hour = Counter(hours).most_common(1)[0][0]
    return {
        "xp": sum(r["points"] for r in rows),
        "moves": len(rows),
        "top_skill": top_skill,
        "top_skill_xp": skills[top_skill] if top_skill else 0,
        "best_day": best_day,
        "best_day_xp": days[best_day] if best_day else 0,
        "peak_hour": peak_hour,
        "skills": skills,
    }


def deadline_exists(title):
    """Dedupe guard for imports: an open deadline with this exact title?"""
    with _conn() as c:
        row = c.execute(
            "SELECT 1 FROM deadlines WHERE done = 0 AND title = ? LIMIT 1", (title,)
        ).fetchone()
        return row is not None


def watched_groups():
    raw = get_fact("wa_groups")
    return [g.strip() for g in raw.split("|") if g.strip()] if raw else []


def watch_group(name):
    groups = watched_groups()
    if name.lower() not in {g.lower() for g in groups}:
        groups.append(name.strip())
        set_fact("wa_groups", "|".join(groups))


def unwatch_group(name):
    groups = [g for g in watched_groups() if g.lower() != name.lower()]
    set_fact("wa_groups", "|".join(groups))
