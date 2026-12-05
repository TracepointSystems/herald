"""Offline smoke test — no API keys, no network. Run: python smoke_test.py"""
import os
import sys
import tempfile
from pathlib import Path

# Point the data dir at a temp folder BEFORE importing store,
# and force the missing-key path for the brain.
TMP = tempfile.mkdtemp(prefix="herald-test-")
os.environ["RADAR_DATA_DIR"] = TMP
os.environ.pop("BRAIN_API_KEY", None)

failures = []


def check(name, fn):
    try:
        fn()
        print(f"  ok  {name}")
    except AssertionError as e:
        failures.append(name)
        print(f" FAIL {name}: {e}")
    except Exception as e:
        failures.append(name)
        print(f" FAIL {name}: {type(e).__name__}: {e}")


# --- store ---
import store


def t_init():
    store.init()


def t_add_deadline():
    store.add_deadline("DBMS assignment", "2026-12-05", "DBMS")
    rows = store.open_deadlines()
    assert len(rows) == 1 and rows[0]["title"] == "DBMS assignment", rows


def t_facts_stay_separate():
    store.add_note("i tan easily", source="fact")
    store.add_note("normalization chapter 4", source="text")
    store.add_note("[file: x.pdf]", source="file")
    assert len(store.facts()) == 1
    sources = {n["source"] for n in store.recent_notes()}
    assert "fact" not in sources and "file" not in sources, sources


def t_set_get_fact():
    store.set_fact("chat_id", "123")
    assert store.get_fact("chat_id") == "123"
    store.set_fact("chat_id", "456")
    assert store.get_fact("chat_id") == "456", "update failed"
    assert store.get_fact("nope") is None


# --- brain ---
import brain


def t_prompts_have_voice():
    assert "friend" in brain.SYSTEM.lower()
    assert "main quest" in brain.BRIEF.lower()


def t_lazy_client_friendly_error():
    try:
        brain.client()
        raise AssertionError("expected RuntimeError for missing key")
    except RuntimeError as e:
        assert "BRAIN_API_KEY" in str(e)


# --- weather ---
import weather


class FakeResp:
    def json(self):
        return {
            "hourly": {
                "time": ["2026-01-01T10:00", "2026-01-01T11:00", "2026-01-01T12:00"],
                "uv_index": [None, 6.2, 7.1],
                "temperature_2m": [29.0, 31.5, None],
            }
        }


def t_weather_parses_max():
    orig = weather.requests.get
    weather.requests.get = lambda *a, **k: FakeResp()
    try:
        uv_now, uv_max, temp_max = weather.today()
        assert uv_now is None, "fake hours should not match the real hour"
        assert uv_max == 7.1 and temp_max == 31.5, (uv_max, temp_max)
    finally:
        weather.requests.get = orig


def t_weather_survives_failure():
    def boom(*a, **k):
        raise ConnectionError("no network")
    orig = weather.requests.get
    weather.requests.get = boom
    try:
        assert weather.today() == (None, None, None)
    finally:
        weather.requests.get = orig


def t_xp_award_and_total():
    store.award_xp("build", 5, "commit:abc", source="github")
    store.award_xp("build", 15, "repo:x/herald", source="github")
    assert store.total_xp() == 20
    rows = store.xp_by_skill()
    assert rows[0]["skill"] == "build" and rows[0]["xp"] == 20


def t_xp_dedupe_guard():
    assert store.event_exists("github", "commit:abc")
    assert not store.event_exists("github", "commit:nope")


def t_streak_counts_today():
    assert store.streak() >= 1, "an event exists today, streak must be >= 1"


def t_quiz_item_lifecycle():
    item_id = store.add_quiz_item("DBMS", "What is 3NF?", "No transitive deps")
    store.mark_quiz_answered(item_id, False)
    store.mark_quiz_answered(item_id, True)
    item = store.get_quiz_item(item_id)
    assert item["asked"] == 2 and item["wrong"] == 1 and item["last_wrong"] == 0


def t_quiz_weak_items():
    weak = store.weak_quiz_items()
    assert any(w["question"] == "What is 3NF?" for w in weak), "wrong item not weak"


def t_quiz_stats():
    rows = store.quiz_stats()
    assert rows[0]["topic"] == "DBMS" and rows[0]["asked"] == 2 and rows[0]["wrong"] == 1


def t_quiz_parse():
    import bot
    raw = "1. Q: What is 3NF? || A: No transitive deps\nQ: Define PK || A: unique id"
    parsed = bot._parse_quiz(raw)
    assert len(parsed) == 2 and parsed[0][0] == "What is 3NF?", parsed
    assert parsed[1] == ("Define PK", "unique id"), parsed


def t_xp_days_counts_recent():
    assert store.xp_days(7) >= 20, "today's events must count toward the pace"
    assert store.xp_days(0) <= store.xp_days(7)


def t_mark_done():
    row = store.mark_deadline_done("dbms")
    assert row and row["title"] == "DBMS assignment", row
    assert store.open_deadlines() == [], "done deadline must leave the open list"
    assert store.mark_deadline_done("dbms") is None, "already done"


def t_events_since_window():
    assert store.xp_events_since(30), "this test run already awarded XP"


def t_proof_prompt_grounded():
    assert "record only" in brain.PROOF
    assert "Receipts" in brain.PROOF


def t_recap_prompt_speaks_first():
    assert "unasked" in brain.RECAP
    assert "pattern" in brain.RECAP
    assert "real events only" in brain.RECAP


def t_period_stats():
    stats = store.period_stats(30)
    assert stats["xp"] >= 20, "this run already awarded XP today"
    assert stats["moves"] >= 2
    assert stats["top_skill"] == "build"
    assert stats["best_day"] is not None
    assert stats["skills"].get("build", 0) >= 20, "per-skill map feeds the bars"
    tiny = store.period_stats(0)
    assert tiny["xp"] <= stats["xp"], "narrower window must not exceed wider one"


def t_wrapped_archetypes():
    import wrapped
    ghost = {"moves": 0, "peak_hour": None}
    assert wrapped.archetype(ghost, 0) == "GHOST"
    night = {"moves": 3, "peak_hour": 23}
    assert wrapped.archetype(night, 2) == "NIGHT GREMLIN"
    morning = {"moves": 3, "peak_hour": 7}
    assert wrapped.archetype(morning, 9) == "EARLY BIRD"
    grinder = {"moves": 3, "peak_hour": 14}
    assert wrapped.archetype(grinder, 8) == "UNSTOPPABLE"


def t_page_renders():
    import wrapped
    stats = {"xp": 245, "moves": 33, "top_skill": "build", "top_skill_xp": 175,
             "best_day": "2026-12-02", "best_day_xp": 45, "peak_hour": 23,
             "skills": {"build": 175, "study": 70}}
    out = str(Path(TMP) / "wrapped.html")
    wrapped.render(stats, 245, 3, 4, out)
    page = Path(out).read_text(encoding="utf-8")
    assert "NIGHT GREMLIN" in page and 'data-n="245"' in page
    assert "<canvas" in page and "Yo boss" in page
    assert 'class="fill"' in page, "skill bars must survive as markup"


def t_yo_boss_is_the_voice():
    assert '"Yo boss"' in brain.SYSTEM


def t_greet_exactly_once():
    import bot
    assert bot._greet("Noted.") == "Yo boss — Noted."
    assert bot._greet("Yo boss, you did it") == "Yo boss, you did it"
    assert bot._greet("Yo boss — Yo boss — You pushed 50 builds") == \
        "Yo boss — You pushed 50 builds"
    assert bot._greet("Yo boss\nYo boss! Get up") == "Yo boss — Get up"


# --- documents ---


def _tiny_pdf(text):
    """Smallest valid PDF with real extractable text. ASCII text only."""
    stream = f"BT /F1 12 Tf 100 700 Td ({text}) Tj ET"
    objs = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = "%PDF-1.4\n"
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out.encode("latin-1")))
        out += f"{i} 0 obj\n{body}\nendobj\n"
    xref = len(out.encode("latin-1"))
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n"
    for off in offsets:
        out += f"{off:010d} 00000 n \n"
    out += (
        f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF"
    )
    return out.encode("latin-1")


def t_pdf_extracts_text():
    import documents

    text = documents.extract("acoustics.pdf", _tiny_pdf("Hello Herald acoustics"))
    assert "Hello Herald" in text, repr(text[:100])


def t_pdf_garbage_returns_empty():
    import documents

    assert documents.extract("x.pdf", b"not a pdf at all") == ""
    assert documents.extract("x.exe", b"MZ") == ""


def t_chunks_never_split_words():
    import documents

    text = "\n".join(f"line {i} " + "x" * 60 for i in range(60))
    pieces = documents.chunks(text, size=200)
    assert len(pieces) > 2
    assert all(len(p) <= 200 for p in pieces)
    assert " ".join(pieces).replace("\n", " ").split() == text.split()


def t_trajectory_prompt_grounded():
    assert "quiz accuracy" in brain.TRAJECTORY
    assert "gap" in brain.TRAJECTORY.lower()
    assert "cascade" in brain.SYSTEM


# --- import pipeline ---


def t_parse_items_clean_json():
    raw = '{"items": [{"title": "Lab record", "due": "2026-12-10", "course": "EEE", "quote": "submit dec 10"}]}'
    items = brain.parse_items(raw)
    assert len(items) == 1 and items[0]["title"] == "Lab record"


def t_parse_items_garbage():
    assert brain.parse_items("no json here at all") == []
    assert brain.parse_items('{"items": [{"due": "2026-12-10"}]}') == [], "no title = dropped"
    assert brain.parse_items('prefix text {"items": []}') == []


def t_extract_prompt_grounded():
    assert "Nothing invented" in brain.EXTRACT
    assert "YYYY-MM-DD" in brain.EXTRACT


def t_parse_selection():
    import bot
    assert bot.parse_selection("1 3", 5) == [0, 2]
    assert bot.parse_selection("all", 3) == [0, 1, 2]
    assert bot.parse_selection("none", 3) == []
    assert bot.parse_selection("1 9", 3) == [0], "out of range dropped"
    assert bot.parse_selection("1, 2 and 3", 3) == [0, 1, 2]


def t_deadline_exists():
    store.add_deadline("Signals quiz", "2026-12-12", "EC")
    assert store.deadline_exists("Signals quiz")
    assert not store.deadline_exists("Other quiz")
    assert not store.deadline_exists("DBMS assignment"), "done ones don't block"


def t_watch_list():
    assert store.watched_groups() == []
    store.watch_group("EEE 3rd Year")
    store.watch_group("eee 3rd year")  # case-insensitive dup, no double
    store.watch_group("Placements 2026")
    assert store.watched_groups() == ["EEE 3rd Year", "Placements 2026"]
    store.unwatch_group("EEE 3rd YEAR")
    assert store.watched_groups() == ["Placements 2026"]
    store.unwatch_group("Placements 2026")


def t_whatsapp_export_detection():
    import documents
    android = "12/3/26, 10:15 PM - Prof: lab record due Dec 10\n12/3/26, 10:16 PM - A: ok\n12/4/26, 9:00 AM - B: noted"
    ios = "[12/3/26, 10:15:22 PM] Prof: lab record due Dec 10\n[12/3/26, 10:16:01 PM] A: ok\n[12/4/26, 9:00:00 AM] B: noted"
    assert documents.looks_like_chat_export("chat.txt", android)
    assert documents.looks_like_chat_export("chat.txt", ios)
    assert documents.looks_like_chat_export("WhatsApp Chat with Prof.txt", "anything")
    assert not documents.looks_like_chat_export("notes.txt", "just some\nplain notes\nhere")


def t_reader_cli_guard():
    import subprocess
    r = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("whatsapp_web.py")), "scan"],
        capture_output=True, text=True, timeout=60,
    )
    assert r.returncode == 2, (r.returncode, r.stderr[:200])
    assert "Use:" in r.stderr, r.stderr[:200]


CHECKS = [
    ("store.init", t_init),
    ("store: add + list deadline", t_add_deadline),
    ("store: facts stay out of notes", t_facts_stay_separate),
    ("store: set/get/overwrite fact", t_set_get_fact),
    ("brain: prompts carry the voice", t_prompts_have_voice),
    ("brain: missing key = friendly error", t_lazy_client_friendly_error),
    ("weather: parses max uv + temp", t_weather_parses_max),
    ("weather: survives network failure", t_weather_survives_failure),
    ("xp: award + per-skill total", t_xp_award_and_total),
    ("xp: dedupe guard", t_xp_dedupe_guard),
    ("xp: streak counts today", t_streak_counts_today),
    ("quiz: item lifecycle", t_quiz_item_lifecycle),
    ("quiz: misses become weak spots", t_quiz_weak_items),
    ("quiz: per-topic stats", t_quiz_stats),
    ("quiz: parser tolerates numbering", t_quiz_parse),
    ("xp: 7-day pace counts recent", t_xp_days_counts_recent),
    ("store: /done closes a boss, once", t_mark_done),
    ("proof: events window has receipts", t_events_since_window),
    ("proof: prompt answers from record only", t_proof_prompt_grounded),
    ("recap: prompt is grounded and speaks first", t_recap_prompt_speaks_first),
    ("wrapped: period stats from the record", t_period_stats),
    ("wrapped: archetype ladder", t_wrapped_archetypes),
    ("wrapped: page renders interactive HTML", t_page_renders),
    ("voice: Yo boss is in the system prompt", t_yo_boss_is_the_voice),
    ("voice: greeting lands exactly once", t_greet_exactly_once),
    ("trajectory: prompt is grounded in the record", t_trajectory_prompt_grounded),
    ("documents: PDF text comes out", t_pdf_extracts_text),
    ("documents: garbage in, empty out, no crash", t_pdf_garbage_returns_empty),
    ("documents: chunks never split words", t_chunks_never_split_words),
    ("import: parser reads clean JSON", t_parse_items_clean_json),
    ("import: parser survives garbage", t_parse_items_garbage),
    ("import: extract prompt is grounded", t_extract_prompt_grounded),
    ("import: selection parser", t_parse_selection),
    ("import: deadline dedupe guard", t_deadline_exists),
    ("import: watch list add/dedupe/remove", t_watch_list),
    ("import: WhatsApp export detection", t_whatsapp_export_detection),
    ("reader: CLI refuses scan with no groups", t_reader_cli_guard),
]

if __name__ == "__main__":
    print(f"Herald smoke test (data dir: {TMP})")
    for name, fn in CHECKS:
        check(name, fn)
    if failures:
        print(f"\n{len(failures)} FAILED: {', '.join(failures)}")
        sys.exit(1)
    print(f"\nAll {len(CHECKS)} checks passed.")
