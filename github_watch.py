"""Watches your public GitHub. Turns doing into XP, no input needed."""
import datetime
import os

import requests

import store

USER = os.getenv("GITHUB_USERNAME", "")
HEADERS = {"Accept": "application/vnd.github+json"}

XP_PER_COMMIT = 5
XP_PER_REPO = 15


def _get(url, **params):
    r = requests.get(url, headers=HEADERS, params=params, timeout=10)
    r.raise_for_status()
    return r.json()


def _since():
    """Last checked time. First run: 7 days back, so recent work counts."""
    raw = store.get_fact("github_last_check")
    if raw:
        return datetime.datetime.fromisoformat(raw)
    return datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)


def poll():
    """Award XP for new commits and repos. Returns [(skill, points, reason)]."""
    if not USER:
        return []
    since = _since()
    now = datetime.datetime.now(datetime.timezone.utc)
    awarded = []
    try:
        repos = _get(f"https://api.github.com/users/{USER}/repos",
                     sort="updated", per_page=20)
        for repo in repos:
            name = repo["full_name"]
            created = datetime.datetime.fromisoformat(
                repo["created_at"].replace("Z", "+00:00"))
            if created > since:
                reason = f"repo:{name}"
                if not store.event_exists("github", reason):
                    store.award_xp("build", XP_PER_REPO, reason, source="github")
                    awarded.append(("build", XP_PER_REPO, f"started {repo['name']}"))
            branches = _get(f"https://api.github.com/repos/{name}/branches",
                            per_page=100)
            for br in branches:
                commits = _get(
                    f"https://api.github.com/repos/{name}/commits",
                    sha=br["name"], since=since.isoformat(), per_page=100)
                for cm in commits:
                    author = (cm.get("author") or {}).get("login")
                    if author and author.lower() != USER.lower():
                        continue
                    reason = f"commit:{cm['sha']}"
                    if store.event_exists("github", reason):
                        continue
                    msg = cm["commit"]["message"].splitlines()[0][:60]
                    store.award_xp("build", XP_PER_COMMIT, reason, source="github")
                    awarded.append(("build", XP_PER_COMMIT,
                                    f"{repo['name']}: {msg}"))
    except Exception:
        return awarded
    store.set_fact("github_last_check", now.isoformat())
    return awarded
