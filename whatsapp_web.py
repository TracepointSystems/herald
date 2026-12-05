"""Read-only WhatsApp Web reader.

A real browser with your real logged-in session. The profile lives in
D:\\RADAR-DATA\\wa-profile, so the QR scan happens once and the link persists.
Raw chat text is never stored anywhere — the caller extracts candidates
out of it and the text dies with the process.
"""
import os
from pathlib import Path

DATA_DIR = Path(os.getenv("RADAR_DATA_DIR", r"D:\RADAR-DATA"))
PROFILE_DIR = DATA_DIR / "wa-profile"

WEB_URL = "https://web.whatsapp.com/"

# WhatsApp Web's layout changes now and then. These selectors are current
# as of Dec 2026 — if reads come back empty, they moved.
CHAT_LIST = "#pane-side"
SEARCH_BOX = "div[contenteditable='true'][data-tab='3']"
MSG_CONTAINER = "div.copyable-text"
MSG_TEXT = "span.selectable-text"

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def read_groups(group_names, per_group=80, headless=True, timeout_s=90):
    """-> one text blob: per group, '[time] sender: message' lines.

    Raises RuntimeError with plain words when the read fails.
    """
    from playwright.sync_api import sync_playwright

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=headless,
            user_agent=_USER_AGENT,
            args=["--disable-blink-features=AutomationControlled"],
        )
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(WEB_URL, timeout=60_000)
            try:
                page.wait_for_selector(CHAT_LIST, timeout=timeout_s * 1000)
            except Exception:
                raise RuntimeError(
                    "not logged in — run `python whatsapp_web.py` once "
                    "and scan the QR it shows"
                )
            out = []
            for name in group_names:
                out.append(f"=== {name} ===")
                out.append(_read_one(page, name, per_group))
            return "\n".join(out)
        finally:
            ctx.close()


def _read_one(page, name, per_group):
    try:
        page.click(SEARCH_BOX)
        page.fill(SEARCH_BOX, name)
        page.wait_for_timeout(1500)
        page.click(f'span[title="{name}"]', timeout=8_000)
        page.wait_for_timeout(2500)
        page.fill(SEARCH_BOX, "")  # leave the search clean for the next group
        lines = []
        for msg in page.query_selector_all(MSG_CONTAINER)[-per_group:]:
            meta = (msg.get_attribute("data-pre-plain-text") or "").strip()
            bubble = msg.query_selector(MSG_TEXT)
            text = bubble.inner_text().strip() if bubble else ""
            if text:
                lines.append(f"{meta} {text}")
        return "\n".join(lines) if lines else "(no messages read)"
    except Exception:
        return "(group not found — check the name is spelled exactly)"


if __name__ == "__main__":
    import sys

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "scan":
        # Headless read. bot.py runs this as its own process, so a browser
        # crash kills the reader and never Herald.
        groups = sys.argv[2:]
        if not groups:
            print(
                "Use: python whatsapp_web.py scan GROUP [GROUP ...]",
                file=sys.stderr,
            )
            sys.exit(2)
        try:
            print(read_groups(groups))
        except RuntimeError as e:
            print(str(e), file=sys.stderr)
            sys.exit(1)
    else:
        # First run: a visible window. Scan the QR once; the link persists.
        from playwright.sync_api import sync_playwright

        print("Opening WhatsApp Web. Scan the QR if it asks.")
        print("The window closes by itself once you're linked.")
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                str(PROFILE_DIR), headless=False, user_agent=_USER_AGENT
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(WEB_URL, timeout=60_000)
            try:
                page.wait_for_selector(CHAT_LIST, timeout=180_000)
                print(f"Linked. Session saved in {PROFILE_DIR}")
            except Exception:
                print("Timed out waiting for login. Run this again.")
            ctx.close()
