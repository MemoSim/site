#!/usr/bin/env python3
"""Home, download, library, model pages, Memos."""
import csv
import statistics
from pathlib import Path

from infra import (ASSETS, CONTACT, MARK, MARK_FLAT, MODEL_COUNT, MODELS, REPO, RELEASED, RUNS,
                   SECTOR_COUNTS, SITE, SOURCE_SHA, SOURCE_SIZE, VERSION, ZERO_FIELDS, band,
                   bar_chart, card, diff_block, esc, figure, kv, line_chart, plan_card, sec_head,
                   shell, sim_figure, table, work_log)

MEMO01 = RUNS["01-segregation"]
MEMO02 = RUNS["02-polarization"]
MEMO03 = RUNS["03-rumor-debunk"]


def _series(run, metric):
    pts = []
    for v, r in sorted(run["results"].items(), key=lambda kv_: float(kv_[0])):
        m = r["metrics"][metric]
        pts.append((float(v), m["mean"], m["sd"]))
    return pts


def _csv_stats(memo_id, metric):
    """Distribution stats straight from the published CSV."""
    path = SITE / "data" / "runs" / f"{memo_id}.csv"
    by_value = {}
    with path.open() as fh:
        for row in csv.DictReader(fh):
            key = row[f"swept_{RUNS[memo_id]['swept']}"]
            by_value.setdefault(float(key), []).append(float(row[metric]))
    out = {}
    for v, vals in by_value.items():
        out[v] = {
            "n": len(vals),
            "median": statistics.median(vals),
            "mean": statistics.mean(vals),
            "sd": statistics.pstdev(vals) if len(vals) > 1 else 0.0,
            "max": max(vals),
            "min": min(vals),
            "above10": sum(1 for x in vals if x > 10),
            "below1": sum(1 for x in vals if x < 1),
        }
    return out


# ---------------------------------------------------------------- home

def home():
    seg = _series(MEMO01, "mean-same-share")
    at0, at03, at07 = seg[0][1], seg[3][1], seg[-1][1]

    hero = f"""
<section class="hero-x"><div class="wrap"><div class="hero-grid">
  <div class="hero-copy">
    <span class="eyebrow eyebrow-plain">Free and open source · macOS and Windows</span>
    <h1>Describe the system.<br>Get a model<br>you can <em>defend.</em></h1>
    <p class="hero-lede">MemoSim is an agent-based modeling studio. Say what you want to understand; the
    assistant answers with a plan; you approve it; it builds the model and runs the experiment — and keeps a
    record of every change.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{ASSETS['mac']['url']}" data-dl-primary data-dl="mac"><span data-dl-label>Download for macOS</span></a>
      <a class="btn btn-ghost" href="how-it-works.html">See how it works</a>
    </div>
    <p class="hero-note"><b>Free, GPL-2.0-or-later, no account.</b> 62 starter models, an offline manual and your
    own AI provider.</p>
    <p class="hero-note" style="margin-top:.35rem"><a href="download.html" data-dl-hint>macOS build · 368.8 MB · all downloads</a></p>
  </div>
  <div class="hero-art" id="live">
    {figure(sim_figure(30, None), "A real Segregation model running in this page. Each resident moves when fewer than 30% of its neighbours share its group — and the neighbourhood sorts itself. Drag the slider.", "Segregation model — live", "live")}
  </div>
</div></div></section>

<div class="band-tight"><div class="wrap">
  <div class="steps">
    <div class="step"><span class="step-n">01 — ASK</span><h3>Say what you want to understand</h3>
      <p>"Does a small preference for similar neighbours sort a mixed city?" Plain language, no code.</p></div>
    <div class="step"><span class="step-n">02 — APPROVE</span><h3>Read the plan, then say yes</h3>
      <p>Agents, rules, what it will measure, what it assumes. Nothing is written until you approve.</p></div>
    <div class="step"><span class="step-n">03 — RUN</span><h3>Get a model you can check</h3>
      <p>It writes the model, pins it, and runs the sweep. The model cannot change while the run is going.</p></div>
  </div>
  <p class="note" style="margin-top:1.6rem;max-width:70ch">Agent-based modeling means simulating many individual
  agents — people, cells, firms, patches of land — whose local rules produce the pattern you see. MemoSim gives
  you the assistant to build one, and the record to defend it.</p>
</div></div>

<section class="band band-surface"><div class="wrap">
  {sec_head("What you get", "Not a chat answer. Four things you can keep.", "This is the difference between an assistant that talks and a tool that produces research artefacts.")}
  <div class="grid g2" style="align-items:start;gap:2rem">
    <div class="deliverables">
      <div class="deliv">
        <svg viewBox="0 0 24 24"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/></svg>
        <div><h3>The model</h3><p>A standard NetLogo model file, <code>.nlogox</code>, that you can open, read and
        edit by hand — with its assumptions in the Info tab.</p></div>
      </div>
      <div class="deliv">
        <svg viewBox="0 0 24 24"><path d="M4 7h9M18 7h2M4 12h3M12 12h8M4 17h6M15 17h5"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="12" cy="17" r="2"/></svg>
        <div><h3>The experiment</h3><p>Which parameters vary, how many repetitions, for how many ticks, and what
        gets measured. Saved with the model, so the run can be repeated.</p></div>
      </div>
      <div class="deliv">
        <svg viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="1.5"/><path d="M3.5 10h17M9 10v9"/></svg>
        <div><h3>The results</h3><p>A table, one row per run, that you can export, plot or paste into a paper —
        plus the figure, if you want it drawn.</p></div>
      </div>
      <div class="deliv">
        <svg viewBox="0 0 24 24"><path d="M6 3h9l3 3v15H6z"/><path d="M9 11h6M9 15h4"/></svg>
        <div><h3>The method text</h3><p>An ODD description of the model and a methods paragraph, drafted from what
        was actually built — not from what you hoped to build.</p></div>
      </div>
    </div>
    {figure('<div class="table-sm">' + table(["threshold", "same-group", "s.d."],
                  [(f"{v:g}", f"{m:.2f}", f"{sd:.3f}") for v, m, sd in seg[:6]], num_cols=(0, 1, 2)) + '</div>',
            "An example result: means of 12 runs per threshold, recorded by the experiment. The run-level table (96 rows) ships with Memo 01, so you can check the average yourself.",
            "example result — 12 runs per threshold", "csv")}
  </div>
</div></section>

<section class="band band-midnight"><div class="wrap">
  <div class="advantage">
    <div>
      <span class="eyebrow">The part that matters</span>
      <h2 style="margin:.6rem 0 1rem;max-width:18ch">An AI that cannot quietly change your model.</h2>
      <p class="lede" style="max-width:46ch;margin-bottom:1.4rem">Every tool promises speed. What matters to
      someone who has to defend a model is what the assistant refuses to do.</p>
      <ul class="adv-list">
        <li><span><b>It plans before it writes.</b> Restates your request as agents, rules, measures and
        assumptions, and waits for approval. Writing is blocked while the gate is closed.</span></li>
        <li><span><b>It pins the model.</b> While an experiment runs, code and world edits are refused. It will not
        run an experiment on a model that changed since you approved it.</span></li>
        <li><span><b>It keeps the receipt.</b> Every tool call, duration and code diff in one log. Every version
        restorable with one click.</span></li>
      </ul>
      <p class="statement" style="margin-top:1.6rem;background:var(--midnight-2);border-color:#2B5468;color:var(--cream)">That is what makes the model defensible: you can show a reviewer the plan you approved, the version that ran, and every change in between.</p>
      <p style="margin-top:1.2rem"><a href="docs.html#assistant">How the gate, the pin and the log work →</a></p>
    </div>
    <div>
      {figure('<div class="combo">' + plan_card() + '<div class="divider"></div>' + diff_block() + '</div>',
              "What you see while it works: the plan you approve, and the diff it writes afterwards — every call timed and logged.",
              "plan → work log", "one turn")}
    </div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  {sec_head("Compare", "How this differs from what you already do", None)}
  <div class="compare-x">
    <div class="row-x"><b>A chatbot and NetLogo by hand</b><span>Same speed on a first draft.</span><span>You also get a plan you approved, a log of every change, and runs that cannot drift.</span></div>
    <div class="row-x"><b>NetLogo alone</b><span>The reference engine, decades of models.</span><span>Same engine and files. MemoSim adds the assistant, the pin and the record.</span></div>
    <div class="row-x"><b>Mesa, GAMA, Repast</b><span>Powerful for people who code.</span><span>Faster from a question to a first experiment, with the interface and the sweep built in.</span></div>
  </div>
  <p class="note mt2">If you are happy in NetLogo, stay. <a href="netlogo.html">What MemoSim adds, and what it does not claim →</a></p>
</div></section>

<section class="band band-surface"><div class="wrap">
  <div class="row-between" style="align-items:flex-start;gap:2rem">
    <div style="max-width:34ch">
      <span class="eyebrow">The library</span>
      <h2 style="margin:.5rem 0 .8rem;font-size:1.75rem">{MODEL_COUNT} models, each with its assumptions attached</h2>
      <p class="lede">Health, environment, social science and economics. Every model states its question, its
      mechanism, its controls and its limits. We also name the four fields where the library has no models yet,
      rather than padding it.</p>
      <p class="mt2"><a class="btn btn-ghost" href="library/">Browse the library</a>
      <a class="btn btn-ghost" href="try/">Run one in your browser</a></p>
    </div>
    <div class="big-numbers">
      <div><b>20</b><span>Health</span></div>
      <div><b>20</b><span>Environment</span></div>
      <div><b>20</b><span>Social science</span></div>
      <div><b>2</b><span>Economics</span></div>
    </div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="grid g2" style="align-items:center;gap:2.4rem">
    <div>
      <span class="eyebrow">Proof</span>
      <h2 style="margin:.5rem 0 .8rem">We publish the runs, not just the claims.</h2>
      <p class="lede">Memo 01 asks whether a 30% preference sorts a neighbourhood. {len(seg) * 12} headless runs
      later: {at0:.0%} of a resident's neighbours already share its group with no preference at all, {at03:.0%} at
      0.3, and {at07:.0%} at 0.7. The model, the experiment and the raw table ship with the sentence that quotes
      them.</p>
      <p class="mt2"><a href="memos/01-segregation.html">Read Memo 01 →</a> &nbsp; <a href="memos/">All Memos →</a></p>
    </div>
    {figure(line_chart(seg, 0.5, 1.0, [0.5, 0.6, 0.7, 0.8, 0.9, 1.0], "min-fraction", "same-group neighbours"),
            "Memo 01, 96 runs in MemoSim 1.1.4. The raw CSV is published with the Memo.", "results", "96 runs")}
  </div>
</div></section>

<section class="band band-midnight"><div class="wrap">
  <div class="row-between" style="align-items:end;gap:2rem">
    <div>
      <h2 style="color:var(--cream);max-width:16ch">Five minutes to your first model.</h2>
      <p class="lede mt1" style="max-width:44ch">Download it, open a model, change one assumption and run it
      again. No account, no email, no sales call.</p>
    </div>
    <div class="row">
      <a class="btn btn-primary" href="{ASSETS['mac']['url']}" data-dl="mac">Download for macOS</a>
      <a class="btn btn-ghost" style="color:var(--cream);border-color:#2B5468" href="{ASSETS['win']['url']}" data-dl="win">Windows</a>
    </div>
  </div>
  <p class="note mt2" style="color:var(--cream-dim)">v{VERSION} · {RELEASED} · GPL-2.0-or-later · installers are not
  notarised yet, and the <a href="download.html#warnings">download page says so</a>.</p>
</div></section>"""
    return shell("index.html", "MemoSim — describe the system, get a model you can defend",
                 "A free, open-source agent-based modeling studio built on NetLogo 7. Describe the mechanism, approve the plan, run the experiment, keep the record.",
                 hero, depth=0, active="home",
                 extra_body='<script src="assets/schelling.js" defer></script>')


# ---------------------------------------------------------------- download

def download():
    cards = []
    for key, a in ASSETS.items():
        cards.append(f"""<div class="card">
  <span class="kicker">{a['label']}</span>
  <h3 style="font-size:1.125rem">{a['file']}</h3>
  <p>{a['size']} · self-contained: the runtime and the model engine ship inside.</p>
  <p class="mono" style="font-size:.72rem;word-break:break-all;color:var(--muted)">sha256 {a['sha']}</p>
  <p class="mt1"><a class="btn btn-primary btn-sm" href="{a['url']}" data-dl="{key}">Download {a['short']}</a></p>
</div>""")

    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Download</span>
  <h1 style="margin:.5rem 0 1rem;font-size:clamp(2rem,4vw,2.75rem)">MemoSim {VERSION}</h1>
  <p class="lede">Released {RELEASED}. macOS 11+ on Apple silicon, and Windows 10/11 x64. Both installers are
  self-contained and keep projects, settings and API keys under your user profile, so upgrading keeps every
  existing project.</p>
  <div class="grid g2 mt3">{''.join(cards)}</div>
  <p class="note mt2">Also available: <a href="{REPO}/releases/download/v{VERSION}/MemoSim-{VERSION}-source.tar.gz">corresponding
  source</a> ({SOURCE_SIZE}, sha256 {SOURCE_SHA}), <a href="{REPO}/releases">all releases and checksums</a>,
  and the <a href="{REPO}/releases/download/v{VERSION}/SHA256SUMS.txt">SHA256SUMS.txt</a> file.</p>
</div></section>

<div id="warnings" class="band band-surface"><div class="wrap">
  {sec_head("Before you install", "Neither installer is signed yet", "This is the first click most people abandon. Read the two paragraphs below and the warning will not surprise you.")}
  <div class="grid g2">
    <div class="card"><span class="kicker">macOS</span><h3>Ad-hoc signed, not notarised</h3>
      <p>Open the DMG, drag <code>MemoSim.app</code> to Applications, then <b>right-click → Open</b> the first
      time. Double-clicking the first time shows "cannot verify the developer"; after that first Open, macOS
      remembers the decision.</p>
      <p>If the quarantine flag still blocks the app: <code>xattr -dr com.apple.quarantine /Applications/MemoSim.app</code></p>
    </div>
    <div class="card"><span class="kicker">Windows</span><h3>Not Authenticode-signed</h3>
      <p>SmartScreen may warn on the installer: <b>More info → Run anyway</b>. The installer is built by GitHub
      Actions from the tagged source; the build log is linked from the release page.</p>
      <p>Verify the download first, below, if you are installing on a managed machine.</p>
    </div>
  </div>
  <p class="note mt2">Why we do not hide this: university and hospital IT will block an unsigned installer
  anyway. Code signing and notarisation are on the list; the download page states the current state instead of
  promising the future one.</p>
</div></div>

<section class="band"><div class="wrap">
  {sec_head("Verify", "Check the file before you run it", "Two commands, either platform; compare the hash with the value on this page.")}
  <div class="grid g2">
    <div class="card"><span class="kicker">macOS · Linux</span>
      <pre class="code" id="cmd-mac">shasum -a 256 ~/Downloads/{ASSETS['mac']['file']}</pre>
      <p class="mono" style="font-size:.72rem;word-break:break-all;color:var(--muted)">{ASSETS['mac']['sha']}</p>
    </div>
    <div class="card"><span class="kicker">Windows · PowerShell</span>
      <pre class="code" id="cmd-win">Get-FileHash .\\{ASSETS['win']['file']} -Algorithm SHA256</pre>
      <p class="mono" style="font-size:.72rem;word-break:break-all;color:var(--muted)">{ASSETS['win']['sha']}</p>
    </div>
  </div>
</div></section>

<div class="band band-surface"><div class="wrap">
  {sec_head("First run", "What you need before the first model", "MemoSim runs without an account. The assistant needs an AI provider; the rest of the app does not.")}
  <div class="grid g3">
    {card("An endpoint, or none", "Settings takes an OpenAI- or Anthropic-compatible endpoint and a key, or a local server such as Ollama, LM Studio or llama.cpp. No provider is bundled and no key is included.")}
    {card("Where the key lives", "Under your user profile, in the app's own settings store. It is not uploaded to a MemoSim server — there is no MemoSim server.")}
    {card("Disk and memory", "Both installers bundle their own runtime, so nothing else is required. The app stores one SQLite database per user for chat history.")}
  </div>
  <p class="note mt2"><a href="keys.html">Keys, cost and privacy →</a></p>
</div></div>

<section class="band"><div class="wrap">
  <div class="grid g2" style="align-items:start">
    <div class="article">
      <h2>Known limitations of {VERSION}</h2>
      <ul>
        <li>No code signing and no notarisation (see above).</li>
        <li>The Windows installer is built by GitHub Actions; it is not cross-built on macOS.</li>
        <li>Reasoning control depends on the provider: if an endpoint ignores <code>reasoning_effort</code>, only the output budget applies.</li>
        <li>Experiments run through BehaviorSpace on the desktop engine. The web edition of a model has no experiments.</li>
        <li>Narrow windows scroll rather than reflow every widget; the layout targets desktop sizes.</li>
      </ul>
      <p class="note">The release notes for every version are in the <a href="changelog.html">changelog</a>.</p>
    </div>
    <div class="card">
      <span class="kicker">Build from source</span>
      <h3>GPL, and the source ships with every release</h3>
      <p>The corresponding source archive is attached to each release (GPL-2.0 §3(a)). The desktop engine is a
      modified fork of NetLogo; changed files carry a dated change notice.</p>
      <p><a href="{REPO}">Repository</a> · <a href="netlogo.html#licence">licence and attribution</a></p>
    </div>
  </div>
</div></section>"""
    return shell("download.html", f"Download MemoSim {VERSION} (macOS and Windows)",
                 f"MemoSim {VERSION}: self-contained installers for macOS 11+ (Apple silicon) and Windows 10/11 x64, with SHA-256 checksums and an honest note about the unsigned installers.",
                 body, active="download")


# ---------------------------------------------------------------- library

def library_index():
    fields = sorted({m["sector"] for m in MODELS})
    counts = {f: sum(1 for m in MODELS if m["sector"] == f) for f in fields}
    buttons = ['<button type="button" data-filter="all" aria-pressed="true">All · %d</button>' % MODEL_COUNT]
    for f in sorted(counts, key=lambda x: (-counts[x], x)):
        buttons.append(f'<button type="button" data-filter="{esc(f)}" aria-pressed="false">{esc(f)} · {counts[f]}</button>')
    cards = []
    for m in sorted(MODELS, key=lambda x: (x["sector"], x["title"])):
        cards.append(f"""<a class="model-card" href="{m['slug']}.html" data-model data-sector="{esc(m['sector'])}">
  <span class="field">{esc(m['sector'])}</span>
  <h3>{esc(m['title'])}</h3>
  <p>{esc(m['question'] or 'No question recorded in this model’s Info tab.')}</p>
  <span class="meta"><span>{len(m['sliders'])} slider{'s' if len(m['sliders']) != 1 else ''}</span><span>·</span><span>{m['doc_score']}/7 documented</span><span>·</span><span>{'experiment' if m['experiments'] else 'no experiment'}</span></span>
</a>""")

    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Library</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">{MODEL_COUNT} models, with their assumptions attached</h1>
  <p class="lede">Each model is a NetLogo 7 model file with an Info tab that states the question, the
  mechanism, the controls and the limits. They are published as they are: not all are good, and each one says
  how well documented it is.</p>
  <div class="grid g4 mt3">
    {''.join(f'<div class="card" style="justify-content:flex-start"><h3 style="font-size:2rem;line-height:1;letter-spacing:-.03em">{v}</h3><span class="kicker" style="margin-top:.35rem">{esc(k)}</span></div>' for k, v in sorted(counts.items(), key=lambda kv_: -kv_[1]))}
  </div>
  <p class="note mt2">Four fields are at zero — {', '.join(ZERO_FIELDS)}. They are listed rather than padded.
  Documentation is scored 0–7 per model (question, mechanism, controls, measures, length, sliders, experiment);
  the library average is {sum(m['doc_score'] for m in MODELS) / MODEL_COUNT:.2f}.</p>
</div></section>

<div class="band band-surface"><div class="wrap">
  <div class="toolbar">
    <div class="filters">{''.join(buttons)}</div>
    <label class="search"><span class="mono" style="font-size:.72rem;color:var(--muted)">FIND</span>
      <input type="search" data-search placeholder="segregation, vaccine, water…" aria-label="Search the library"></label>
    <span class="count" data-count></span>
  </div>
  <div class="model-grid" data-library>{''.join(cards)}</div>
  <div class="empty hide" data-empty>No model matches that search.</div>
  <p class="note mt2"><a class="btn btn-primary btn-sm" href="../try/">Run a model in your browser</a>
  &nbsp;<span class="note">All 62 run in NetLogo Web, served from this site — no install, nothing uploaded.
  Press <b>Setup</b>, then <b>Go</b>.</span></p>
  <p class="note mt3">Every file here is the .nlogox format: open it in MemoSim, or in stock NetLogo after
  restamping the version attribute. 0 of {MODEL_COUNT} define a saved experiment; to repeat a run, use a
  <a href="../memos/">Memo</a>, where the experiment, the repetitions and the raw CSV are published together.</p>
</div></div>"""

    return shell("library/index.html", f"The MemoSim library — {MODEL_COUNT} agent-based models",
                 f"{MODEL_COUNT} agent-based models across health, environment, social sciences and economics, each with its question, mechanism, controls and limits.",
                 body, depth=1, active="library")


def model_page(m):
    meta = kv([
        ("Field", esc(m["sector"])),
        ("Model file", f'<code>{m["file"]}</code> · {m["size"] / 1024:.0f} KB'),
        ("Controls", ", ".join(f"<code>{esc(s)}</code>" for s in m["sliders"]) or "none recorded"),
        ("Reporters", ", ".join(f"<code>{esc(r)}</code>" for r in m["reporters"]) or "none recorded"),
        ("Procedures", ", ".join(f"<code>{esc(p)}</code>" for p in m["procedures"]) or "—"),
        ("Experiment", "none pinned in this file" if not m["experiments"] else ", ".join(m["experiments"])),
        ("Documentation", f'{m["doc_score"]}/7 · {m["doc_words"]} words in the Info tab'),
    ])
    uncalibrated = "uncalibrated" in m["info_html"].lower() or "illustrative" in m["info_html"].lower()
    warn = ('<div class="callout warn"><b>Read the assumptions first.</b> The model itself says it is '
            'illustrative and uncalibrated. Treat its output as a demonstration of a mechanism, not an '
            'estimate of a real system.</div>') if uncalibrated else ""
    memo_link = {
        "residential-segregation": ("01-segregation", "Memo 01 — Does a 30% preference turn a mixed neighbourhood into two?"),
        "opinion-polarization": ("02-polarization", "Memo 02 — A metric that cannot see polarisation"),
        "rumor-and-misinformation-diffusion": ("03-rumor-debunk", "Memo 03 — How much debunking is enough?"),
    }.get(m["slug"])
    related = (f'<p class="note mt2">This model is the subject of <a href="../memos/{memo_link[0]}.html">{esc(memo_link[1])}</a>, where its experiment, repetitions and raw CSV are published.</p>'
               if memo_link else "")
    body = f"""
<section class="band"><div class="wrap">
  <p class="kicker-row"><a href="../library/">Library</a><span>/</span><span>{esc(m['sector'])}</span></p>
  <h1 style="margin:.6rem 0 .7rem;font-size:clamp(1.9rem,3.6vw,2.5rem);max-width:26ch">{esc(m['title'])}</h1>
  <p class="lede">{esc(m['question'])}</p>
  <div class="row mt2">
    <a class="btn btn-primary" href="../try/?model={m['slug']}">Run in your browser</a>
    <a class="btn btn-ghost" href="files/{m['slug']}.nlogox" download>Download .nlogox</a>
    <a class="btn btn-ghost" href="../download.html">Get MemoSim</a>
    <span class="label">verified in NetLogo Web · or open in MemoSim</span>
  </div>
  {warn}
  <div class="grid g2" style="align-items:start;margin-top:1.6rem;gap:2rem">
    <div class="article">{m['info_html']}</div>
    <div style="display:grid;gap:1rem;align-content:start">{meta}{related}</div>
  </div>
</div></section>"""
    return shell(f"library/{m['slug']}.html", f"{m['title']} — MemoSim library",
                 esc(m["question"])[:180], body, depth=1, active="library")


# ---------------------------------------------------------------- memos

def memos_index():
    cards = [
        ("01-segregation", "Memo 01", "Social sciences", "Does a 30% preference turn a mixed neighbourhood into two?",
         "Eight thresholds, 96 headless runs: same-group neighbours rise from 57% at no preference to 90% at 0.7 — and no run had settled when the clock ran out."),
        ("02-polarization", "Memo 02", "Social sciences", "A metric that cannot see polarisation",
         "The model reports polarisation near zero at every noise level while its opinions never move. With 60 agents on a 33×33 world, 62% never meet a neighbour."),
        ("03-rumor-debunk", "Memo 03", "Social sciences", "How much debunking is enough?",
         "Belief falls from 95% with no debunking to 5% at 0.1, then stops improving — and at 0.4, more debunkers leaves more people unaware."),
    ]
    items = "".join(f"""<a class="card" href="{slug}.html" style="text-decoration:none;color:inherit">
  <span class="kicker">{num} · {field}</span>
  <h3 style="font-size:1.125rem">{title}</h3>
  <p>{summary}</p>
  <span class="meta label mt1">read the memo →</span></a>""" for slug, num, field, title, summary in cards)

    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Memos</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">One question, one model, one finding</h1>
  <p class="lede">A Memo is our unit of publication. Each one states the claim, the mechanism, the exact
  experiment, what the runs show, what they do not show — and publishes the runnable model and the raw CSV beside
  the sentences that quote it.</p>
  <div class="grid g3 mt3">{items}</div>
  <p class="note mt3">All three Memos were run headless in MemoSim 1.1.4 (NetLogo 7.1.0-alpha1 engine) on 2
  December 2026. No seed is fixed in these models, so a repetition of the sweep gives the same distribution, not
  the same digits; the standard deviation in each table is the spread across 12–20 repetitions.</p>
</div></section>"""
    return shell("memos/index.html", "Memos — MemoSim",
                 "Three short publications from MemoSim: one question, one model, one finding, each with the runnable model and the raw results.",
                 body, depth=1, active="memos")


def _memo_shell(slug, title, fields, standfirst, body_html, files, citation):
    body = f"""
<section class="band"><div class="wrap">
  <p class="kicker-row"><a href="../memos/">Memos</a><span>/</span><span>{fields}</span></p>
  <h1 style="margin:.6rem 0 .8rem;font-size:clamp(1.9rem,3.6vw,2.6rem);max-width:24ch">{title}</h1>
  <p class="lede">{standfirst}</p>
  <div class="article mt3">{body_html}</div>
  <div class="grid g2 mt4" style="align-items:start;gap:2rem">
    <div class="card"><span class="kicker">Files</span><h3>Reproduce it</h3>{files}</div>
    <div class="card"><span class="kicker">Cite this Memo</span><h3>Citation</h3><p class="mono" style="font-size:.8rem">{citation}</p>
    <p class="note">Method notes and the ODD description for the model are on the <a href="../research.html">research page</a>.</p></div>
  </div>
</div></section>"""
    return shell(f"memos/{slug}.html", f"{title} — MemoSim Memo",
                 esc(standfirst)[:180], body, depth=1, active="memos")


def memo01():
    seg = _series(MEMO01, "mean-same-share")
    rows = []
    for (v, mean, sd) in seg:
        rows.append((f"{v:g}", f"{mean:.3f}", f"± {sd:.3f}", f"{mean:.0%}"))
    at0, at03, at07 = seg[0][1], seg[3][1], seg[-1][1]

    html = f"""
<p><b>The claim under test.</b> Thomas Schelling's result is that a mild individual preference — to have
some neighbours like yourself — is enough to sort a mixed population into sharply separated clusters. The
mechanism does not require anyone to prefer segregation; it only requires people to move when they are
uncomfortable. The model in the MemoSim library states this and is labelled illustrative and uncalibrated.</p>

<h2>The model</h2>
<p>1,089 residents, one per patch on a 33×33 wrapping grid, in two groups. A resident is satisfied when at
least <code>min-fraction</code> of its occupied eight neighbours share its group; otherwise it moves to a
random empty patch. We measured the <em>mean share of same-group neighbours</em>, which the original model did
not report — one read-only reporter was added, the move rule was left alone.</p>

<h2>The experiment</h2>
<p>Eight values of <code>min-fraction</code> (0, 0.1 … 0.7), 12 repetitions each, 150 ticks per run, run
headless in MemoSim 1.1.4. That is 96 runs. The raw table is published with this Memo.</p>

{figure(line_chart(seg, 0.5, 1.0, [0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
                  "min-fraction — the share of same-group neighbours a resident demands",
                  "mean share of same-group neighbours"),
        "Fig. 1 — Mean share of same-group neighbours against the preference threshold. Points are means of 12 runs; bars are one standard deviation.")}

{table(["min-fraction", "mean same-group share", "s.d.", "as a share"], rows, num_cols=(0, 1, 2, 3))}

<h2>What the runs show</h2>
<ol class="findings">
  <li><b>The baseline is already sorted.</b> At a threshold of zero nobody moves, and yet {at0:.0%} of a
  resident's neighbours already share its group. Any claim about "segregation caused by preferences" has to be
  measured against that number, not against 50%.</li>
  <li><b>The response is monotone and tight.</b> {at03:.0%} at 0.3, {at07:.0%} at 0.7, rising at every
  threshold, with a standard deviation of about one to two points. The mechanism is not noisy; the outcome is
  orderly, which is exactly what makes the result teachable.</li>
  <li><b>The last step is the steepest.</b> Between 0.5 and 0.7 the mean rises by 17 points, more than any
  other interval. High demands do not just add a little sorting; they remove the possibility of a mixed
  neighbourhood.</li>
</ol>

<h2>What it does not show</h2>
<ul>
  <li><b>No equilibrium.</b> All 96 runs hit the 150-tick time limit still moving. The published averages are
  the state at tick 150, not a settled state, and the Memo reports them that way.</li>
  <li><b>No calibration.</b> Two groups, equal size, no prices, no distance, no housing stock. This is a
  mechanism, not a city.</li>
  <li><b>No seeds.</b> The model fixes no random seed, so repeating the sweep reproduces the distribution and
  not the digits. The s.d. column is the honest summary.</li>
  <li><b>No causality about policy.</b> Nothing here says a quota or a subsidy would produce a given
  outcome.</li>
</ul>

<h2>Why we published it</h2>
<p>Because it is the smallest complete example of what a Memo is: a claim anyone can restate, a model anyone
can open, an experiment anyone can re-run, and a limit stated above the finding rather than buried under it.
The number that surprised us was the baseline, not the top of the curve.</p>
"""
    files = f"""
<p>Three things ship with this Memo: the model copies that were run, the raw results, and the exact command.</p>
<ul class="clean">
  <li><a href="files/01-segregation-files.zip">All eight model files, the CSV and a README (.zip)</a></li>
  <li><a href="files/01-segregation-0p3.nlogox">The 0.3 model on its own (.nlogox)</a></li>
  <li><a href="../data/memo-01-runs.csv">The raw results (96 rows, CSV)</a></li>
</ul>
<pre class="code mt2">java -cp '*' org.nlogo.headless.Main \\
  --model 01-segregation-0p3.nlogox \\
  --experiment segregation-threshold-sweep --table -</pre>
<p class="note">Each file holds one threshold, because this engine's experiment format does not accept a value
set. The README lists all eight commands.</p>"""
    citation = "MemoSim (2026). Memo 01 — Does a 30% preference turn a mixed neighbourhood into two? memosim.com/memos/01-segregation"
    return _memo_shell("01-segregation", "Does a 30% preference turn a mixed neighbourhood into two?",
                       "Memo 01 · Social sciences · 96 runs", 
                       f"Eight thresholds, 96 headless runs in MemoSim 1.1.4. The share of same-group neighbours moves from {at0:.0%} with no preference to {at07:.0%} at 0.7 — and no run had settled when the clock stopped.",
                       html, files, citation)


def memo02():
    spread = _series(MEMO02, "spread")
    meet = _series(MEMO02, "share-with-neighbour")
    pol = _series(MEMO02, "polarization")
    rows = []
    for (v, mean, sd), (_, s2, _), (_, p, _) in zip(spread, meet, pol):
        rows.append((f"{v:g}", f"{p:.3f}", f"{mean:.3f}", f"{s2:.0%}"))
    meet_mean = statistics.mean([x[1] for x in meet])

    html = f"""
<p><b>The claim under test.</b> A bounded-confidence model — people move toward the average opinion of their
neighbours, but only if that average is already close to their own — is the standard way to produce
polarisation from mild influence. This model is in our own library. We ran it to check that it does what its
name says.</p>

<h2>The model</h2>
<p>60 agents with an opinion in [0,1] on a 33×33 wrapping grid. Each tick, an agent with at least one
neighbour moves toward the mean opinion of its neighbours when the gap is below <code>confidence</code>,
then receives uniform noise of width <code>noise</code>. It reports three measures: <code>polarization</code>
(2·|mean − 0.5|), <code>spread</code> (max − min) and <code>mean-opinion</code>.</p>

<h2>The experiment</h2>
<p>Six values of <code>noise</code> (0 to 0.4), confidence fixed at 0.3 and influence at 0.5, 20 repetitions,
300 ticks, run headless in MemoSim 1.1.4. We added two read-only reporters: <code>cluster-count</code> (clusters
at 0.1 resolution) and <code>share-with-neighbour</code>.</p>

{figure(line_chart(spread, 0.90, 1.0, [0.90, 0.95, 1.0], "noise — the width of the per-tick random shock",
                   "spread — max opinion minus min opinion", ref=0.967,
                   ref_label="expected range of 60 independent draws: 0.967"),
        "Fig. 1 — The opinion spread never leaves the range expected from the initial random assignment. Removing the noise entirely (noise = 0) does not narrow it.")}

{table(["noise", "polarization (reported)", "spread", "agents with any neighbour"], rows, num_cols=(0, 1, 2, 3))}

<h2>What the runs show</h2>
<ol class="findings">
  <li><b>The model does not change its own opinions.</b> Spread stays between 0.965 and 0.976 across every
  noise level, including noise = 0. The expected range of 60 independent draws on [0,1] is 0.967. The model
  reproduces its own random seed and nothing else.</li>
  <li><b>The reason is geometric.</b> Only about {meet_mean:.0%} of agents have any neighbour at all, because
  60 agents on 1,089 patches leave most patches empty. Roughly 60% of the population has nobody to be
  influenced by, and those agents keep their initial opinion forever.</li>
  <li><b>The reported metric cannot see polarisation anyway.</b> <code>polarization</code> = 2·|mean − 0.5|
  measures drift, not bimodality: a population split perfectly into two camps at 0 and 1 reports a
  polarisation of zero. Every run here reports 0.05–0.10, which is noise around a balanced mean.</li>
</ol>

<h2>What it does not show</h2>
<ul>
  <li><b>Nothing about real opinion dynamics.</b> This is a broken instrument, not a finding about people.</li>
  <li><b>Not a general claim about bounded confidence.</b> The mechanism may work at a realistic density; this
  implementation is not at one.</li>
</ul>

<h2>Why we published it</h2>
<p>Because a library that only publishes its successes is a brochure. Two of our own measures were wrong here:
a metric that cannot detect what it is named after, and a population density that quietly removes the
interaction the model is supposed to study. Both are fixable, and the fix is now a task, not a suspicion. This
is what "question again" means on this site.</p>
"""
    files = f"""
<ul class="clean">
  <li><a href="files/02-polarization-files.zip">All six model files, the CSV and a README (.zip)</a></li>
  <li><a href="files/02-polarization-0p05.nlogox">The 0.05 model on its own (.nlogox)</a></li>
  <li><a href="../data/memo-02-runs.csv">The raw results (120 rows, CSV)</a></li>
</ul>
<pre class="code mt2">java -cp '*' org.nlogo.headless.Main \\
  --model 02-polarization-0p05.nlogox \\
  --experiment noise-sweep --table -</pre>"""
    citation = "MemoSim (2026). Memo 02 — A metric that cannot see polarisation. memosim.com/memos/02-polarization"
    return _memo_shell("02-polarization", "A metric that cannot see polarisation",
                       "Memo 02 · Social sciences · 120 runs",
                       "We swept noise across six values and forty repetitions and found nothing — because with 60 agents on 33×33 patches, 62% of them never meet a neighbour. The reported polarisation metric also measures the wrong thing.",
                       html, files, citation)


def memo03():
    believe = _series(MEMO03, "pct-believe")
    debunked = _series(MEMO03, "pct-debunked")
    groups = [f"{x[0]:g}" for x in believe]
    series = [
        {"name": "believes the rumour", "color": "#F4BE69", "values": [(m, sd) for _, m, sd in believe]},
        {"name": "has seen a debunk", "color": "#60E0C3", "values": [(m, sd) for _, m, sd in debunked]},
    ]
    stats = _csv_stats("03-rumor-debunk", "pct-believe")
    unaware = _csv_stats("03-rumor-debunk", "pct-unaware")
    unaware04 = unaware[0.4]["mean"]
    rows = []
    for (v, mean, sd) in believe:
        st = stats[v]
        rows.append((f"{v:g}", f"{mean:.1f}%", f"± {sd:.1f}", f"{st['median']:.1f}%", f"{st['max']:.0f}%"))
    s01 = stats[0.1]
    s0 = stats[0.0]
    s02 = stats[0.2]
    s04 = stats[0.4]

    html = f"""
<p><b>The claim under test.</b> Debunking reduces belief in a false rumour, and more debunking reduces it
further. Both halves sound obvious. The second half is the one to check.</p>

<h2>The model</h2>
<p>300 people on a wrapping grid, each with an unmodelled susceptibility. Three states: unaware, believes,
has seen a debunk. Spread happens within radius 3; conversion probability rises with exposure and falls with
skepticism. Debunkers convert believers at a rate set by the slider. Two debunkers are seeded at the start, so
the counter-message exists even when its rate is zero.</p>

<h2>The experiment</h2>
<p>Six values of <code>debunk-rate</code> (0, 0.02, 0.05, 0.1, 0.2, 0.4), with population 300, spread-rate 0.2,
skepticism-resist 0.5, 20 repetitions, 400 ticks, run headless in MemoSim 1.1.4. The reported figures are the
share of the population in each state at the last recorded tick.</p>

{figure(bar_chart(groups, series, 0, 100, [0, 25, 50, 75, 100],
                  "debunk-rate — the slider as set in each sweep step",
                  "share of the 300 agents, %", y_fmt=lambda v: f"{v:.0f}%"),
        "Fig. 1 — Belief and debunking at the end of 400 ticks. Bars are means of 20 repetitions; whiskers are one standard deviation.")}

{table(["debunk-rate", "believes (mean)", "s.d.", "median", "worst run"], rows, num_cols=(0, 1, 2, 3, 4))}

<h2>What the runs show</h2>
<ol class="findings">
  <li><b>Debunking works, up to a point.</b> Belief falls from {s0['mean']:.0f}% with a rate of zero to
  {stats[0.05]['mean']:.0f}% at 0.05 and {s01['mean']:.1f}% at 0.1. At zero rate, only the two seeded debunkers
  ever convert anyone.</li>
  <li><b>Past 0.1 it stops helping.</b> 0.2 and 0.4 sit at {s02['mean']:.1f}% and {s04['mean']:.1f}% — inside one
  standard deviation of each other. A campaign four times stronger buys nothing measurable.</li>
  <li><b>At 0.1 the average hides two worlds.</b> The mean is {s01['mean']:.1f}% with a standard deviation of
  {s01['sd']:.0f}: {s01['below1']} of 20 runs end below 1% belief and {s01['above10']} end above 10%, with a
  worst run at {s01['max']:.0f}%. Reporting only the mean here would be misleading.</li>
  <li><b>Faster debunking can strand people.</b> At 0.4 the share who never hear either message rises to
  {unaware04:.1f}%: when believers are converted too quickly, the rumour stops travelling and never reaches
  the periphery.</li>
</ol>

<h2>What it does not show</h2>
<ul>
  <li><b>No calibration to any real rumour.</b> 300 agents, radius 3, three states. The numbers are about this
  mechanism, not about any campaign.</li>
  <li><b>No timing analysis.</b> We swept strength, not schedule; the model has no memory of when a debunk
  arrived.</li>
  <li><b>Unaware is not a success state.</b> "Never heard it" and "stopped believing it" are different
  outcomes, and this model is the reason our research page asks for both to be reported.</li>
</ul>

<h2>Why we published it</h2>
<p>Because the non-monotone result is the useful one. A team deciding how much to invest in counter-messaging
needs to know where the curve flattens, and needs to see the split behind the mean. The <a href="files/03-rumor-debunk-files.zip">CSV
that ships with the Memo</a> lets them check both.</p>
"""
    files = f"""
<ul class="clean">
  <li><a href="files/03-rumor-debunk-files.zip">All six model files, the CSV and a README (.zip)</a></li>
  <li><a href="files/03-rumor-debunk-0p1.nlogox">The 0.1 model on its own (.nlogox)</a></li>
  <li><a href="../data/memo-03-runs.csv">The raw results (120 rows, CSV)</a></li>
</ul>
<pre class="code mt2">java -cp '*' org.nlogo.headless.Main \\
  --model 03-rumor-debunk-0p1.nlogox \\
  --experiment debunk-rate-sweep --table -</pre>"""
    citation = "MemoSim (2026). Memo 03 — How much debunking is enough? memosim.com/memos/03-rumor-debunk"
    return _memo_shell("03-rumor-debunk", "How much debunking is enough?",
                       "Memo 03 · Social sciences · 120 runs",
                       "Belief falls from 95% with no debunking to 5% at a rate of 0.1, then stops improving. At the highest rate, more people never hear either message.",
                       html, files, citation)
