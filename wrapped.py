"""The monthly Wrapped: one interactive HTML page, earned by waiting."""
import datetime
import html

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__MONTH__ Wrapped — Herald</title>
<style>
  :root { --bg:#12110f; --ink:#f5f0e8; --accent:#e8a33d; --muted:#8c857a; }
  * { margin:0; padding:0; box-sizing:border-box; }
  body {
    background: radial-gradient(1200px 800px at 50% -10%, #241c10 0%, var(--bg) 55%);
    color: var(--ink);
    font-family: "Segoe UI", Arial, sans-serif;
    min-height: 100vh;
    display: flex; flex-direction: column; align-items: center;
    padding: 48px 20px 40px;
    overflow-x: hidden;
  }
  .eyebrow { letter-spacing:.35em; color:var(--muted); font-size:13px; text-transform:uppercase; }
  .month { margin-top:10px; font-size:20px; font-weight:600; }
  .title {
    margin-top:34px; font-size:clamp(44px, 9vw, 96px); font-weight:800;
    color:var(--accent); text-align:center; animation:rise .8s ease-out both;
  }
  .xp { margin-top:18px; font-size:clamp(72px, 16vw, 180px); font-weight:800;
        line-height:1; animation:rise .8s .15s ease-out both; }
  .xp-label { color:var(--muted); letter-spacing:.3em; font-size:14px; margin-top:8px;
              animation:rise .8s .25s ease-out both; }
  hr { width:min(560px, 80vw); border:none; border-top:3px solid var(--accent); margin:40px 0; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:26px 48px; width:min(560px, 90vw); }
  .stat .k { color:var(--muted); font-size:13px; letter-spacing:.18em; text-transform:uppercase; }
  .stat .v { font-size:24px; font-weight:700; margin-top:6px; }
  .skills { width:min(560px, 90vw); margin-top:44px; }
  .skills h2 { color:var(--muted); font-size:13px; letter-spacing:.18em;
               text-transform:uppercase; margin-bottom:14px; }
  .skill { display:grid; grid-template-columns:90px 1fr 60px; align-items:center;
           gap:12px; margin:10px 0; }
  .skill span { font-weight:600; }
  .skill b { text-align:right; color:var(--accent); }
  .bar { background:#2a261f; border-radius:6px; height:12px; overflow:hidden; }
  .fill { height:100%; width:0; background:var(--accent); border-radius:6px;
          animation:grow 1.2s .4s ease-out forwards; }
  @keyframes grow { to { width:var(--w); } }
  @keyframes rise { from { opacity:0; transform:translateY(18px); } to { opacity:1; transform:none; } }
  footer { margin-top:54px; color:var(--muted); font-size:14px; letter-spacing:.12em;
           text-align:center; line-height:1.8; }
  #confetti { position:fixed; inset:0; pointer-events:none; }
  @media (prefers-reduced-motion: reduce) { * { animation:none !important; } }
</style>
</head>
<body>
<canvas id="confetti"></canvas>
<div class="eyebrow">Yo boss · Herald wrapped</div>
<div class="month">__MONTH__</div>
<div class="title">__TITLE__</div>
<div class="xp" id="xp" data-n="__XP__">0</div>
<div class="xp-label">XP THIS MONTH</div>
<hr>
<div class="grid">
  <div class="stat"><div class="k">Top skill</div><div class="v">__TOPSKILL__</div></div>
  <div class="stat"><div class="k">Moves</div><div class="v">__MOVES__</div></div>
  <div class="stat"><div class="k">Best day</div><div class="v">__BESTDAY__</div></div>
  <div class="stat"><div class="k">Streak</div><div class="v">__STREAK__</div></div>
</div>
<div class="skills">
  <h2>Where the XP came from</h2>
__BARS__
</div>
<footer>LEVEL __LEVEL__ · __TOTAL__ XP ALL TIME<br>rendered by Herald · __RENDERED__</footer>
<script>
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const xpEl = document.getElementById('xp');
const target = +xpEl.dataset.n;
if (reduce || target === 0) { xpEl.textContent = target; }
else {
  const t0 = performance.now(), dur = 1400;
  requestAnimationFrame(function tick(t) {
    const p = Math.min((performance.now() - t0) / dur, 1);
    xpEl.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(tick);
  });
}
if (!reduce) {
  const c = document.getElementById('confetti'), x = c.getContext('2d');
  const size = () => { c.width = innerWidth; c.height = innerHeight; };
  size(); addEventListener('resize', size);
  const colors = ['#e8a33d', '#f5f0e8', '#8c857a', '#c46b4a'];
  const ps = Array.from({length: 140}, () => ({
    x: innerWidth / 2, y: innerHeight * 0.25,
    vx: (Math.random() - .5) * 14, vy: Math.random() * -11 - 3,
    s: Math.random() * 7 + 3, r: Math.random() * Math.PI,
    vr: (Math.random() - .5) * .25, col: colors[Math.random() * colors.length | 0]
  }));
  let frames = 0;
  (function fall() {
    x.clearRect(0, 0, c.width, c.height);
    for (const p of ps) {
      p.x += p.vx; p.y += p.vy; p.vy += .28; p.r += p.vr;
      x.save(); x.translate(p.x, p.y); x.rotate(p.r);
      x.fillStyle = p.col; x.fillRect(-p.s / 2, -p.s / 2, p.s, p.s * .6);
      x.restore();
    }
    if (++frames < 240) requestAnimationFrame(fall);
    else x.clearRect(0, 0, c.width, c.height);
  })();
}
</script>
</body>
</html>
"""


def archetype(stats, streak):
    """The title the month earned. Deterministic — no brain needed."""
    if stats["moves"] == 0:
        return "GHOST"
    h = stats["peak_hour"]
    if h is not None and (h >= 21 or h < 4):
        return "NIGHT GREMLIN"
    if h is not None and 4 <= h < 9:
        return "EARLY BIRD"
    if streak >= 7:
        return "UNSTOPPABLE"
    if stats["moves"] >= 15:
        return "WORKHORSE"
    return "STEADY CLIMBER"


def _md(iso_day):
    d = datetime.date.fromisoformat(iso_day)
    return d.strftime(f"%a %b {d.day}")


def render(stats, total_xp, level, streak, out_path):
    """Write the interactive Wrapped page to out_path. Returns out_path."""
    month = datetime.date.today().strftime("%B %Y")
    title = archetype(stats, streak)

    skills = stats.get("skills") or {}
    top = max(skills.values()) if skills else 0
    bars = "\n".join(
        f'  <div class="skill"><span>{html.escape(k)}</span>'
        f'<div class="bar"><div class="fill" style="--w:{v / top * 100:.0f}%"></div></div>'
        f"<b>{v}</b></div>"
        for k, v in sorted(skills.items(), key=lambda kv: -kv[1])
    ) or '  <div class="skill"><span>nothing yet</span></div>'

    page = TEMPLATE
    for token, value in {
        "__MONTH__": month,
        "__TITLE__": title,
        "__XP__": str(stats["xp"]),
        "__TOPSKILL__": (
            f"{stats['top_skill']} · {stats['top_skill_xp']} XP"
            if stats["top_skill"] else "—"
        ),
        "__MOVES__": str(stats["moves"]),
        "__BESTDAY__": (
            f"{_md(stats['best_day'])} · +{stats['best_day_xp']}"
            if stats["best_day"] else "—"
        ),
        "__STREAK__": f"{streak} day" + ("s" if streak != 1 else ""),
        "__LEVEL__": str(level),
        "__TOTAL__": str(total_xp),
        "__RENDERED__": datetime.date.today().isoformat(),
    }.items():
        page = page.replace(token, html.escape(value, quote=False))
    page = page.replace("__BARS__", bars)  # bars are markup, built escaped above

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    return out_path
