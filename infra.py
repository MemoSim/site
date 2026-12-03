#!/usr/bin/env python3
"""Shared infrastructure for the memosim.com build: data, shell, components, charts."""
import json
import statistics
from pathlib import Path

SITE = Path(__file__).resolve().parent
BUILD = SITE / "build"

VERSION = "1.1.4"
RELEASED = "22 November 2026"
REPO = "https://github.com/MemoSim/app"
CONTACT = "unes.jalali@gmail.com"
SITE_URL = "https://memosim.com"

ASSETS = {
    "mac": {
        "label": "macOS 11+ · Apple silicon",
        "short": "macOS",
        "file": f"MemoSim-{VERSION}-macOS.dmg",
        "size": "368.8 MB",
        "sha": "0cbb8dd375b40cad062d2d864376c6f422f6ad00931f3441e178560bfe49750a",
    },
    "win": {
        "label": "Windows 10/11 · x64",
        "short": "Windows",
        "file": f"MemoSim-{VERSION}.exe",
        "size": "363.6 MB",
        "sha": "0a580bea03550800f0db0bbfd8722361359c757595a5e238e55277ed85344481",
    },
}
SOURCE_SHA = "66ff773d6a110fd874d8a19bf1e6e2159c0ddebc93b5f194e71979654d0843a0"
SOURCE_SIZE = "64.3 MB"

for _k, _a in ASSETS.items():
    _a["url"] = f"{REPO}/releases/download/v{VERSION}/{_a['file']}"

MODELS = json.loads((SITE / "data" / "models.json").read_text(encoding="utf8"))
RUNS = {p.stem: json.loads(p.read_text(encoding="utf8")) for p in sorted((SITE / "data" / "runs").glob("*.json"))}

SECTOR_COUNTS = {}
for m in MODELS:
    SECTOR_COUNTS[m["sector"]] = SECTOR_COUNTS.get(m["sector"], 0) + 1
MODEL_COUNT = len(MODELS)
ZERO_FIELDS = [s for s in ("Business and operations", "Digital systems", "Engineering and infrastructure",
                           "Government and public policy") if SECTOR_COUNTS.get(s, 0) == 0]

# ---------------------------------------------------------------- brand marks

MARK = """<svg viewBox="0 0 1024 1024" role="img" aria-label="MemoSim"><rect x="48" y="48" width="928" height="928" rx="216" fill="#17384A"/><path d="M246 716V322L512 588L778 322V716" fill="none" stroke="#60E0C3" stroke-width="80" stroke-linecap="round" stroke-linejoin="round"/><circle cx="246" cy="322" r="66" fill="#F4F1E8"/><circle cx="778" cy="322" r="66" fill="#F4F1E8"/><circle cx="512" cy="588" r="66" fill="#F4BE69"/><circle cx="246" cy="716" r="48" fill="#60E0C3"/><circle cx="778" cy="716" r="48" fill="#60E0C3"/></svg>"""
MARK_FLAT = """<svg viewBox="0 0 1024 1024" role="img" aria-label="MemoSim"><rect x="48" y="48" width="928" height="928" rx="216" fill="#17384A"/><path d="M246 716V322L512 588L778 322V716" fill="none" stroke="#60E0C3" stroke-width="84" stroke-linecap="round" stroke-linejoin="round"/><circle cx="512" cy="588" r="72" fill="#F4BE69"/></svg>"""
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><rect x="32" y="32" width="960" height="960" rx="224" fill="#17384A"/><path d="M232 736V288L512 568L792 288V736" fill="none" stroke="#60E0C3" stroke-width="104" stroke-linecap="round" stroke-linejoin="round"/><circle cx="512" cy="568" r="84" fill="#F4BE69"/></svg>"""

# ---------------------------------------------------------------- components


def esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def sec_head(label, title, lede=None, cls=""):
    out = [f'<div class="sec-head {cls}"><span class="eyebrow">{label}</span><h2>{title}</h2>']
    if lede:
        out.append(f'<p class="lede">{lede}</p>')
    out.append("</div>")
    return "".join(out)


def card(title, body, kicker=None, cls=""):
    return (f'<article class="card {cls}">' + (f'<span class="kicker">{kicker}</span>' if kicker else "") +
            f"<h3>{title}</h3><p>{body}</p></article>")


def kv(rows, cls=""):
    out = [f'<dl class="kv {cls}">']
    for k, v in rows:
        out.append(f"<div><dt>{k}</dt><dd>{v}</dd></div>")
    out.append("</dl>")
    return "".join(out)


def table(headers, rows, cls="", num_cols=()):
    out = [f'<div class="tablewrap"><table class="{cls}"><thead><tr>']
    for i, h in enumerate(headers):
        c = "num" if i in num_cols else ""
        out.append(f'<th class="{c}">{h}</th>')
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>")
        for i, cell in enumerate(r):
            c = "num" if i in num_cols else ""
            out.append(f'<td class="{c}">{cell}</td>')
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def figure(inner, caption, title="figure", badge=None):
    b = f'<span class="badge">{badge}</span>' if badge else ""
    return (f'<figure class="figure"><div class="figure-bar"><span class="dot"></span>{title}{b}</div>'
            f'<div class="figure-body">{inner}</div><figcaption>{caption}</figcaption></figure>')


def band(label, title, lede, body, cls="", sid=None):
    idattr = f' id="{sid}"' if sid else ""
    return (f'<section class="band {cls}"{idattr}><div class="wrap">{sec_head(label, title, lede)}'
            f"{body}</div></section>")


# ---------------------------------------------------------------- sim figure

def sim_figure(threshold=30, caption=None):
    return f"""<div class="sim" data-schelling>
  <canvas width="960" height="540" aria-label="Grid of agents that move until a share of their neighbours share their group"></canvas>
  <div class="sim-controls">
    <label for="thr-a">similar-neighbour threshold
      <span class="sim-row"><input id="thr-a" data-threshold type="range" min="0" max="80" step="5" value="{threshold}">
      <output data-threshold-out>{threshold}%</output></span>
    </label>
    <div class="sim-btns">
      <button type="button" data-run>Pause</button>
      <button type="button" data-reset>New population</button>
    </div>
  </div>
  <div class="sim-readout">
    <span class="legend"><i style="background:#60E0C3"></i>group A <i class="sq" style="background:#F4BE69"></i>group B <i class="sq" style="background:#17384A;box-shadow:inset 0 0 0 1px #2B5468"></i>empty</span>
    <span class="sim-stats">same-group <b data-same>–</b><span class="sep">·</span>unhappy <b data-unhappy>–</b><span class="sep">·</span>step <b data-step>0</b></span>
    <span class="sim-status" data-status>Running</span>
  </div>
</div>"""


def plan_card(actions=True):
    rows = [
        ("Agents", "1,089 residents in two groups, one per patch, on a 33×33 torus"),
        ("Rules", "move to a random empty patch when the same-group share of neighbours falls below the threshold"),
        ("Measures", "mean same-group share, share of residents satisfied, ticks to settle"),
        ("Levers", "min-fraction (0–0.7), move-prob"),
        ("Assumes", "two groups, equal size, no preferences over distance or price"),
        ("Changes", "one new reporter, mean-same-share; no change to the move rule"),
    ]
    body = "".join(f'<div class="plan-row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    acts = ('<div class="plan-actions"><span class="btn btn-primary btn-sm">Approve &amp; build</span>'
            '<span class="btn btn-ghost btn-sm">Change something</span>'
            '<span class="note" style="margin-left:auto">Nothing is written until you approve.</span></div>') if actions else ""
    return f"""<div class="plan">
  <div class="plan-head"><b>Plan — Residential segregation</b><span class="tag t-mute">proposed</span></div>
  <dl style="margin:0;display:grid;gap:0">{body}</dl>
  {acts}
</div>"""


def work_log():
    rows = [
        ("1", "read the request, restated the mechanism", "plan · awaiting approval", "ok"),
        ("2", "get_model → 1,089 residents, 2 sliders", "0.4 s", ""),
        ("3", "write_code → add mean-same-share reporter", "+6 lines", "ok"),
        ("4", "define_experiment → min-fraction 0–0.7, 12 reps", "model pinned", "wait"),
        ("5", "run_experiment → 96 runs, headless", "2 m 11 s", "ok"),
        ("6", "report → table, chart, methods text", "4 files", "ok"),
    ]
    trs = "".join(
        f'<div class="log-row"><span class="n">{n}</span><span class="t">{t}</span>'
        f'<span class="d {c}">{d}</span></div>' for n, t, d, c in rows)
    return f'<div class="log">{trs}</div>'


def diff_block():
    return """<pre class="diff"><span class="ctx">@@ to-report segregation-index</span>
<span class="add">+ to-report mean-same-share</span>
<span class="add">+   if not any? residents [ report 0 ]</span>
<span class="add">+   let tot 0  let cnt 0</span>
<span class="add">+   ask residents [ ... ]</span>
<span class="add">+   report tot / cnt</span>
<span class="ctx">  end</span></pre>"""


# ---------------------------------------------------------------- charts

def _scale(v, lo, hi, a, b):
    if hi == lo:
        return (a + b) / 2
    return a + (v - lo) / (hi - lo) * (b - a)


def line_chart(points, y_lo, y_hi, y_ticks, x_label, y_label, width=680, height=300,
               y_fmt=lambda v: f"{v:.0%}", ref=None, ref_label=None):
    """points: list of (x, mean, sd). Minimal, instrument-like line chart."""
    pad_l, pad_r, pad_t, pad_b = 56, 18, 16, 46
    iw, ih = width - pad_l - pad_r, height - pad_t - pad_b
    xs = [p[0] for p in points]
    x_lo, x_hi = min(xs), max(xs)
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{esc(y_label)} versus {esc(x_label)}" font-family="Plex Mono, monospace" font-size="10">']
    # grid + y axis
    for t in y_ticks:
        y = _scale(t, y_lo, y_hi, pad_t + ih, pad_t)
        out.append(f'<line x1="{pad_l}" x2="{pad_l + iw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#D9D5C8" stroke-width="1"/>')
        out.append(f'<text x="{pad_l - 8}" y="{y + 3:.1f}" text-anchor="end" fill="#4F6672">{y_fmt(t)}</text>')
    if ref is not None:
        y = _scale(ref, y_lo, y_hi, pad_t + ih, pad_t)
        out.append(f'<line x1="{pad_l}" x2="{pad_l + iw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#A13A2E" stroke-width="1" stroke-dasharray="4 4"/>')
        if ref_label:
            out.append(f'<text x="{pad_l + 6}" y="{y - 5:.1f}" fill="#A13A2E">{esc(ref_label)}</text>')
    # x axis
    out.append(f'<line x1="{pad_l}" x2="{pad_l + iw}" y1="{pad_t + ih}" y2="{pad_t + ih}" stroke="#102C3A" stroke-width="1"/>')
    for xv in xs:
        x = _scale(xv, x_lo, x_hi, pad_l, pad_l + iw)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{pad_t + ih}" y2="{pad_t + ih + 4}" stroke="#102C3A"/>')
        out.append(f'<text x="{x:.1f}" y="{pad_t + ih + 17}" text-anchor="middle" fill="#4F6672">{xv:g}</text>')
    # series with error bars
    path = []
    for xv, mean, sd in points:
        x = _scale(xv, x_lo, x_hi, pad_l, pad_l + iw)
        y = _scale(mean, y_lo, y_hi, pad_t + ih, pad_t)
        path.append((x, y))
        if sd:
            ya = _scale(mean + sd, y_lo, y_hi, pad_t + ih, pad_t)
            yb = _scale(mean - sd, y_lo, y_hi, pad_t + ih, pad_t)
            out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ya:.1f}" y2="{yb:.1f}" stroke="#08735F" stroke-width="1" opacity=".55"/>')
            out.append(f'<line x1="{x - 3:.1f}" x2="{x + 3:.1f}" y1="{ya:.1f}" y2="{ya:.1f}" stroke="#08735F" opacity=".55"/>')
            out.append(f'<line x1="{x - 3:.1f}" x2="{x + 3:.1f}" y1="{yb:.1f}" y2="{yb:.1f}" stroke="#08735F" opacity=".55"/>')
    d = " ".join(("M" if i == 0 else "L") + f"{x:.1f} {y:.1f}" for i, (x, y) in enumerate(path))
    out.append(f'<path d="{d}" fill="none" stroke="#08735F" stroke-width="2"/>')
    for x, y in path:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#F4F1E8" stroke="#08735F" stroke-width="2"/>')
    # labels
    out.append(f'<text x="{pad_l + iw / 2}" y="{height - 6}" text-anchor="middle" fill="#102C3A">{esc(x_label)}</text>')
    out.append(f'<text transform="translate(14 {pad_t + ih / 2}) rotate(-90)" text-anchor="middle" fill="#102C3A">{esc(y_label)}</text>')
    out.append("</svg>")
    return "".join(out)


def bar_chart(groups, series, y_lo, y_hi, y_ticks, x_label, y_label, width=680, height=300, y_fmt=lambda v: f"{v:.0f}"):
    """groups: x labels; series: list of dict(name, color, values[(mean, sd)])."""
    pad_l, pad_r, pad_t, pad_b = 52, 14, 18, 52
    iw, ih = width - pad_l - pad_r, height - pad_t - pad_b
    n = len(groups)
    band = iw / max(n, 1)
    bw = band * 0.62 / max(len(series), 1)
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{esc(y_label)} by {esc(x_label)}" font-family="Plex Mono, monospace" font-size="10">']
    for t in y_ticks:
        y = _scale(t, y_lo, y_hi, pad_t + ih, pad_t)
        out.append(f'<line x1="{pad_l}" x2="{pad_l + iw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#D9D5C8"/>')
        out.append(f'<text x="{pad_l - 8}" y="{y + 3:.1f}" text-anchor="end" fill="#4F6672">{y_fmt(t)}</text>')
    for gi, g in enumerate(groups):
        x0 = pad_l + band * gi + (band - bw * len(series)) / 2
        for si, s in enumerate(series):
            mean, sd = s["values"][gi]
            x = x0 + bw * si
            y = _scale(mean, y_lo, y_hi, pad_t + ih, pad_t)
            h = pad_t + ih - y
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw * 0.86:.1f}" height="{max(h, 0):.1f}" fill="{s["color"]}"/>')
            if sd:
                ya = _scale(min(mean + sd, y_hi), y_lo, y_hi, pad_t + ih, pad_t)
                yb = _scale(max(mean - sd, y_lo), y_lo, y_hi, pad_t + ih, pad_t)
                cx = x + bw * 0.43
                out.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{ya:.1f}" y2="{yb:.1f}" stroke="#102C3A" stroke-width="1"/>')
                out.append(f'<line x1="{cx - 3:.1f}" x2="{cx + 3:.1f}" y1="{ya:.1f}" y2="{ya:.1f}" stroke="#102C3A"/>')
                out.append(f'<line x1="{cx - 3:.1f}" x2="{cx + 3:.1f}" y1="{yb:.1f}" y2="{yb:.1f}" stroke="#102C3A"/>')
        out.append(f'<text x="{pad_l + band * gi + band / 2:.1f}" y="{pad_t + ih + 16}" text-anchor="middle" fill="#4F6672">{esc(g)}</text>')
    out.append(f'<line x1="{pad_l}" x2="{pad_l + iw}" y1="{pad_t + ih}" y2="{pad_t + ih}" stroke="#102C3A"/>')
    out.append(f'<text x="{pad_l + iw / 2}" y="{height - 6}" text-anchor="middle" fill="#102C3A">{esc(x_label)}</text>')
    out.append(f'<text transform="translate(12 {pad_t + ih / 2}) rotate(-90)" text-anchor="middle" fill="#102C3A">{esc(y_label)}</text>')
    legend = []
    for si, s in enumerate(series):
        lx = pad_l + 4 + si * 150
        legend.append(f'<rect x="{lx}" y="4" width="9" height="9" fill="{s["color"]}"/>'
                      f'<text x="{lx + 14}" y="12" fill="#102C3A">{esc(s["name"])}</text>')
    out.extend(legend)
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- shell

NAV = [("how", "How it works", "how-it-works.html"), ("library", "Library", "library/"), ("memos", "Memos", "memos/"), ("docs", "Docs", "docs.html"),
       ("research", "Research", "research.html"), ("services", "Work with us", "work-with-us.html")]


def shell(page, title, description, body, depth=0, active="", extra_head="", extra_body=""):
    root = "../" * depth
    nav_items = []
    for key, label, href in NAV:
        cur = ' aria-current="page"' if key == active else ""
        nav_items.append(f'<a href="{root}{href}"{cur}>{label}</a>')
    nav = "".join(nav_items)
    canonical = f"{SITE_URL}/{page}" if page else SITE_URL + "/"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MemoSim">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}/assets/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#102C3A">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; font-src 'self'; script-src 'self'; base-uri 'self'; form-action 'self'">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}assets/img/touch-icon.png">
<link rel="stylesheet" href="{root}assets/brand.css">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap bar">
    <a class="brand" href="{root}index.html">{MARK}<span>MemoSim</span><small>agent-based modeling studio</small></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">
      {nav}
      <a class="btn btn-primary btn-sm" href="{root}download.html">Download</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="cols">
      <div>
        <a class="brand" href="{root}index.html">{MARK}<span>MemoSim</span></a>
        <p>A free, open-source studio for agent-based models. Built on NetLogo 7. A model is a memo you can run.</p>
        <p class="follow mt2">Follow the evidence.</p>
      </div>
      <div>
        <h4>Product</h4>
        <ul>
          <li><a href="{root}download.html">Download {VERSION}</a></li>
          <li><a href="{root}library/">Library</a></li>
          <li><a href="{root}memos/">Memos</a></li>
          <li><a href="{root}docs.html">Docs</a></li>
          <li><a href="{root}changelog.html">Changelog</a></li>
        </ul>
      </div>
      <div>
        <h4>Trust</h4>
        <ul>
          <li><a href="{root}research.html">Reproducibility and citation</a></li>
          <li><a href="{root}keys.html">Keys, cost and privacy</a></li>
          <li><a href="{root}netlogo.html">NetLogo and credits</a></li>
          <li><a href="{root}netlogo.html#licence">Licence (GPL-2.0-or-later)</a></li>
        </ul>
      </div>
      <div>
        <h4>Project</h4>
        <ul>
          <li><a href="{root}about.html">About</a></li>
          <li><a href="{root}work-with-us.html">Work with us</a></li>
          <li><a href="{REPO}">GitHub</a></li>
          <li><a href="{REPO}/discussions">Discussions</a></li>
          <li><a href="mailto:{CONTACT}">Email</a></li>
        </ul>
      </div>
    </div>
    <div class="fine">
      <span>MemoSim {VERSION} · {RELEASED}</span>
      <span>GPL-2.0-or-later</span>
      <span>No tracking by default</span>
      <span>Independent project, not affiliated with the NetLogo project</span>
      <span>© <span data-year>2026</span> MemoSim</span>
    </div>
  </div>
</footer>
<script src="{root}assets/app.js" defer></script>
{extra_body}
</body>
</html>
"""
