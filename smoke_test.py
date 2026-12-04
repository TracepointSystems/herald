"""Offline smoke test — no API keys, no network. Run: python smoke_test.py"""
import os
import sys
import tempfile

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
    assert len(store.facts()) == 1
    assert all(n["source"] != "fact" for n in store.recent_notes())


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


def t_trajectory_prompt_grounded():
    assert "quiz accuracy" in brain.TRAJECTORY
    assert "gap" in brain.TRAJECTORY.lower()
    assert "cascade" in brain.SYSTEM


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
    ("trajectory: prompt is grounded in the record", t_trajectory_prompt_grounded),
]

if __name__ == "__main__":
    print(f"Herald smoke test (data dir: {TMP})")
    for name, fn in CHECKS:
        check(name, fn)
    if failures:
        print(f"\n{len(failures)} FAILED: {', '.join(failures)}")
        sys.exit(1)
    print(f"\nAll {len(CHECKS)} checks passed.")
