"""Radar's memory. One local SQLite file: deadlines, notes, facts."""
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


def add_note(content, source="text"):
    with _conn() as c:
        c.execute("INSERT INTO notes(content, source) VALUES(?, ?)", (content, source))


def recent_notes(limit=10):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM notes WHERE source != 'fact' ORDER BY id DESC LIMIT ?",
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
