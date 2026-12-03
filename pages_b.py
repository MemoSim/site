#!/usr/bin/env python3
"""Docs, research, keys, NetLogo, changelog, work with us, about, 404."""
from infra import (ASSETS, CONTACT, MODEL_COUNT, REPO, RELEASED, RUNS, SOURCE_SHA, VERSION, band,
                   card, diff_block, esc, figure, kv, line_chart, plan_card, sec_head, shell, table)

# ---------------------------------------------------------------- docs

def docs():
    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Docs</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">The field manual</h1>
  <p class="lede">Five minutes to a first model, then the parts that matter when something goes wrong: the plan
  gate, pinned experiments, versions, and what the assistant does when a provider fails.</p>
  <div class="grid g3 mt3">
    {card("First model", "From an empty window to a running experiment, in five steps.", "Tutorial")}
    {card("The assistant", "Plan policy, the work log, pinning, finish step, restore.", "Behaviour")}
    {card("Offline manual", "The whole manual ships with the app, as one HTML file and one PDF. Works with no network.", "Reference")}
  </div>
</div></section>

<div id="quickstart" class="band band-surface"><div class="wrap">
  {sec_head("Quickstart", "Five steps to a first run", "Nothing here needs an account. Steps 3–5 need a provider; 1, 2 and 6 do not.")}
  <ol class="clean" style="display:grid;gap:.9rem;font-size:1rem">
    <li><b>Install.</b> Drag MemoSim to Applications, right-click → Open the first time. On Windows, run the
    installer past SmartScreen. <a href="download.html">Downloads and checksums →</a></li>
    <li><b>Open a model.</b> File → Open, and pick anything from the <a href="library/">library</a>. The
    Segregation model is the shortest path: two sliders, one plot.</li>
    <li><b>Connect a provider.</b> Settings → AI connection: choose OpenAI-compatible or Anthropic-compatible,
    paste the endpoint and the key. A local server works here too. <a href="keys.html">Keys, cost and privacy →</a></li>
    <li><b>Ask for a change in plain language.</b> "Add a monitor for the mean share of same-group neighbours."
    The assistant answers with a <b>plan</b>, not a diff.</li>
    <li><b>Approve, then run.</b> Press <b>Approve &amp; build</b>. When the code change lands, define an
    experiment and run it: the model is pinned while it runs.</li>
    <li><b>Question it.</b> Open the work log, read the diff, open Model history and restore the version
    before your change. Nothing is lost.</li>
  </ol>
</div></div>

<section id="assistant" class="band"><div class="wrap">
  {sec_head("The assistant", "What it will and will not do", "The assistant is a collaborator with a gate, not an oracle. These are its rules, as implemented in " + VERSION + ".")}
  <div class="grid g2">
    <div class="card"><span class="kicker">Plan</span><h3>It proposes before it writes</h3>
      <p>The <code>propose_plan</code> step restates your request and describes how the model will address it:
      agents, environment, rules, measured outputs, levers, assumptions, and what will change. Nothing is
      written until you press <b>Approve &amp; build</b>; <b>Change something</b> sends a correction and it
      re-plans.</p>
      <p>Policy is per workspace: <code>auto</code> (new models and structural changes need a plan, small tweaks
      do not), <code>always</code>, or <code>off</code>. Writing tools refuse to run while the gate is closed
      and say why.</p></div>
    <div class="card"><span class="kicker">Log</span><h3>One work log per turn</h3>
      <p>Every tool call, notice, duration and code diff of a turn lives in one collapsible block. While the
      turn runs, the header shows the phase, a monotonic action count, thinking tokens and elapsed time with an
      indeterminate bar — no invented "step 3 of 12".</p>
      <p>Each row expands to the arguments and the result; failures open with the error text.</p></div>
    <div class="card"><span class="kicker">Pin</span><h3>The approved model cannot drift</h3>
      <p><code>define_experiment</code> pins the model: code, widget and world edits are refused until the run
      finishes or you press <b>Unlock</b> in the header.</p>
      <p><code>run_experiment</code> refuses to start if the model changed after the experiment was defined,
      and estimates how many runs the parameter space implies before it begins.</p></div>
    <div class="card"><span class="kicker">Versions</span><h3>Every change is restorable</h3>
      <p>Each successful change is stored as a version; <b>Model history</b> restores any of them.
      <b>Finish step</b> stops gracefully after the current step and keeps what was applied.</p></div>
  </div>
  <h3 class="mt3">When a provider fails</h3>
  <p class="note">Failures are classified — rejected key, rate limit, wrong URL, unsupported model, context
  overflow, upstream error, network, timeout — each with its own handling and a one-line instruction. A stalled
  stream is a timeout that is retried; a stream that dies on its own is retried too; pressing Stop still stops
  immediately. <b>Connection diagnostics</b> in the header show the model, endpoint, latency of a live test and
  recent events.</p>
</div></section>

<div id="experiments" class="band band-surface"><div class="wrap">
  {sec_head("Experiments", "Repetitions, sweeps, and the clock", "Experiments run through BehaviorSpace on the desktop engine. The web edition of a model has no experiments.")}
  <div class="grid g2" style="align-items:start">
    <div class="article">
      <p>An experiment is a saved definition: which parameters vary, how many repetitions per combination, a
      time limit, and which reporters are recorded. Ask for one in plain language — "sweep min-fraction from 0
      to 0.7 in steps of 0.1, 12 repetitions, 150 ticks, record the mean same-group share" — and the assistant
      writes it, then runs it headless.</p>
      <p>The run writes a table, one row per run at the recording interval, with the parameter values
      prepended. That table is what the <a href="memos/">Memos</a> publish beside their sentences.</p>
      <p class="note">This engine's experiment format does not accept a value set inside one file, so a sweep
      is written as one model copy per value. The Memo files and their READMEs show exactly how.</p>
    </div>
    {kv([("Setup", "your <code>setup</code> procedure"),
         ("Step", "your <code>go</code> procedure"),
         ("Time limit", "ticks per run"),
         ("Repetitions", "runs per parameter combination"),
         ("Metrics", "reporters recorded at the end of each run"),
         ("Output", "CSV table, plus the model file it ran")])}
  </div>
</div></div>

<section class="band"><div class="wrap">
  {sec_head("Reference", "Offline, because a lab machine is often offline", "The app ships the manual, the language dictionary and the licences as local files. Nothing here fetches a page.")}
  <div class="grid g3">
    <div class="card"><span class="kicker">PDF</span><h3>Field manual</h3>
      <p>The complete manual as one printable PDF, inside <code>docs/</code> in the app. Also published here:
      7.5 MB, no network needed.</p>
      <p><a class="btn btn-ghost btn-sm" href="assets/manual.pdf">Open the manual (PDF)</a></p></div>
    <div class="card"><span class="kicker">HTML</span><h3>Single-file manual</h3>
      <p>The same content as one self-contained HTML file, searchable, with the dictionary built in. Opens in
      any browser, including on a machine where MemoSim is not installed.</p></div>
    <div class="card"><span class="kicker">Dictionary</span><h3>Language reference</h3>
      <p>Every NetLogo primitive, offline, with the adapted language reference. The assistant reads the
      dictionary before it reads the web.</p></div>
  </div>
</div></section>

<div class="band band-surface"><div class="wrap">
  {sec_head("Troubleshooting", "The five things that actually go wrong", None)}
  {table(["Symptom", "What it means", "What to do"], [
    ("macOS: “cannot verify the developer”", "The app is ad-hoc signed and not notarised.", "Right-click → Open once, or <code>xattr -dr com.apple.quarantine /Applications/MemoSim.app</code>."),
    ("Windows: SmartScreen blocks the installer", "No Authenticode signature.", "More info → Run anyway after checking the SHA-256."),
    ("“Rejected key” in the assistant", "The provider refused the credential or the endpoint path.", "Open Connection diagnostics: it shows the endpoint, a live latency test and the failing request."),
    ("The assistant stops with a plan card instead of building", "The plan gate is doing its job.", "Approve &amp; build, or Change something. Policy is per workspace: auto, always, off."),
    ("“Model changed after the experiment was defined”", "The pin refused a run on a drifted model.", "Unlock in the header, re-define the experiment, or restore the version the experiment used."),
  ])}
</div></div>"""
    return shell("docs.html", "Docs — MemoSim",
                 "Quickstart, the assistant's rules, experiments, the offline manual and the five failures that actually happen.",
                 body, active="docs")


# ---------------------------------------------------------------- research

def research():
    runs_rows = []
    for key in ("01-segregation", "02-polarization", "03-rumor-debunk"):
        r = RUNS[key]
        n = sum(v["runs"] for v in r["results"].values())
        runs_rows.append((key.split("-", 1)[1], f"{r['swept']} · {len(r['results'])} values",
                          str(n), str(r["reps"]), str(r["time_limit"]),
                          f'<a href="data/memo-{key.split("-")[0]}-runs.csv">CSV</a>'))

    bib = """@software{memosim2026,
  title  = {MemoSim: an agent-based modeling studio},
  author = {Jalalimanesh, Ammar},
  year   = {2026},
  note   = {Version %s},
  url    = {https://memosim.com},
  license = {GPL-2.0-or-later}
}""" % VERSION

    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Research</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">Reproducible, and honest about where it stops</h1>
  <p class="lede">A claim about reproducibility is easy to make and easy to check. Here is what is pinned, what
  is not, and what to write in a methods section.</p>
  <div class="grid g2 mt3" style="align-items:start">
    <div class="card"><span class="kicker">Pinned</span><h3>What you can defend to a reviewer</h3>
      <ul class="clean">
        <li>The model file, including its code, widgets and world.</li>
        <li>The experiment definition: parameters, repetitions, time limit, recorded reporters.</li>
        <li>The version history, with one-click restore of any earlier version.</li>
        <li>The results table and the exact command that produced it.</li>
      </ul></div>
    <div class="card"><span class="kicker">Not pinned</span><h3>What the assistant cannot promise</h3>
      <ul class="clean">
        <li>The AI step is not reproducible: the same prompt can produce a different plan and different code.
        Version the result, not the conversation.</li>
        <li>These models fix no random seed, so a re-run gives the same distribution, not the same digits.</li>
        <li>The assistant does not validate results. It measures; you interpret.</li>
      </ul></div>
  </div>
</div></section>

<div id="cite" class="band band-surface"><div class="wrap">
  {sec_head("Citation", "Cite the release, not the chat", "Until a DOI exists, cite the version tag and the URL. We will not print a DOI that does not resolve.")}
  <div class="grid g2" style="align-items:start;gap:1.6rem">
    <div class="card"><span class="kicker">BibTeX</span>
      <pre class="code" id="bib">{esc(bib)}</pre>
      <p class="row mt1"><button class="btn btn-ghost btn-sm" type="button" data-copy="#bib">Copy</button>
      <a class="btn btn-ghost btn-sm" href="assets/CITATION.cff">CITATION.cff</a>
      <a class="btn btn-ghost btn-sm" href="assets/memosim.bib">.bib</a></p>
    </div>
    <div class="card"><span class="kicker">On the record</span><h3>Version {VERSION}</h3>
      <p>Released {RELEASED}. Source archive, SHA-256 and corresponding source are attached to the tag.</p>
      <p class="mono" style="font-size:.72rem;word-break:break-all">sha256 {SOURCE_SHA}</p>
      <p><a href="{REPO}/releases/tag/v{VERSION}">Release {VERSION} on GitHub →</a></p>
      <p class="note">A Zenodo DOI per release is the next step. When it resolves, it will be printed here and
      in CITATION.cff.</p></div>
  </div>
  <h3 class="mt4">Methods text you can adapt</h3>
  <div class="card">
    <p style="max-width:70ch">"The model was built in MemoSim {VERSION} (an agent-based modeling studio built on
    the NetLogo 7 engine) and is provided as Supplementary File 1. The model is described following the ODD
    protocol below. The experiment sweeps [parameter] over [values] with [n] repetitions of [ticks] ticks each;
    the results table and the model file are archived with the paper. The assistant was used to draft the model
    and its experiment; every change was reviewed and approved by the authors, and the reviewed version is the
    one archived."</p>
    <p class="note">That last sentence is the one reviewers ask for. Keep it, even when the assistant did most
    of the typing.</p>
  </div>
</div></div>

<div id="odd" class="band"><div class="wrap">
  {sec_head("ODD", "An ODD description template", "Overview, Design concepts, Details. Fill it in, paste it into the supplementary material, and a reviewer can rebuild the model without opening it.")}
  {table(["Section", "What to write", "Where it comes from in MemoSim"], [
    ("Purpose", "The question and the claim under test, in one sentence.", "The plan card's first line; the model's Info tab."),
    ("Entities and scales", "Agents, their attributes, the environment, spatial and temporal resolution.", "Agents, the world settings, the tick."),
    ("Process overview", "What happens in one tick, in order.", "The <code>go</code> procedure."),
    ("Design concepts", "Emergence, interaction, stochasticity, observation.", "Rules, the noise term, the reporters."),
    ("Initialisation", "Starting population, distribution, and what is random about it.", "<code>setup</code>, and whether a seed is fixed."),
    ("Input data", "Any parameters taken from literature, with the citation, or marked assumed.", "The parameter table and its source column."),
    ("Submodels", "Each rule, its equation or procedure, and its parameters.", "One row per procedure."),
    ("Observation", "What was recorded, at what interval, and over how many runs.", "The experiment definition and the CSV."),
  ])}
  <p class="note mt2">The library models carry their own Info tabs in this shape, and every Memo is written to
  fill this template. Where a field is empty, write "assumed" — reviewers trust that more than a silence.</p>
</div></div>

<div class="band band-surface"><div class="wrap">
  {sec_head("Published runs", "The archive behind the Memos", "Every figure on this site traces to one of these files.")}
  {table(["Memo", "Swept", "Runs", "Reps each", "Ticks", "Raw table"], runs_rows, num_cols=(2, 3, 4))}
  <p class="note mt2">Engine: MemoSim {VERSION}, NetLogo 7.1.0-alpha1, headless, macOS on Apple silicon, 2
  December 2026. No seed is fixed, so a repetition reproduces the distribution and not the digits; each table
  reports one standard deviation across repetitions.</p>
</div></div>

<section class="band"><div class="wrap">
  {sec_head("Teaching", "For a course, a lab, or a supervisor onboarding a student", None)}
  <div class="grid g3">
    {card("Read the plan before the code", "Students see agents, rules, measures and assumptions in plain language before they see NetLogo. The gate makes the model argue its case.", "Seminar")}
    {card("One model per session", f"{MODEL_COUNT} models across four fields, each with its question and limits in the Info tab. Segregation, rumour diffusion and vaccination are the three that run in a single session.", "Course")}
    {card("Offline by default", "The manual, the dictionary and the models are local files. A computer lab with no internet still works, and nothing is sent anywhere.", "Lab")}
  </div>
</div></section>"""
    return shell("research.html", "Research — reproducibility, citation, ODD",
                 "What MemoSim pins, what it does not, how to cite it, an ODD template, methods text and the published runs behind the Memos.",
                 body, active="research")


# ---------------------------------------------------------------- keys

def keys():
    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Keys, cost and privacy</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">Your key, your provider, your data</h1>
  <p class="lede">MemoSim has no account and no server of its own. The assistant talks to the endpoint you
  configure, from your machine. Everything else in the app works with no network at all.</p>
  <div class="grid g2 mt3" style="align-items:start">
    {kv([("Account", "None. There is nothing to sign in to."),
         ("Telemetry", "None in the app. Site analytics are privacy-friendly and aggregate."),
         ("Keys", "Stored under your user profile in the app's settings database."),
         ("Prompts", "Sent to the provider you configure, and to no one else."),
         ("Local models", "Any OpenAI-compatible local server works: Ollama, LM Studio, llama.cpp."),
         ("Works offline", "Yes, except the assistant. Models, runs, sweeps and the manual are local.")])}
    <div class="article" style="gap:.7rem">
      <h3>What leaves the machine</h3>
      <p>The prompt, the files the assistant reads at that step, and the tool results it needs. Nothing else.
      There is no MemoSim relay: the request goes from your install to your provider's endpoint.</p>
      <h3>What stays</h3>
      <p>Projects, the chat database, settings, API keys, model history and every experiment table. All of it is
      under your user profile, so a backup is a folder copy.</p>
      <p class="note">If your institution runs its own gateway, point MemoSim at it. That is the intended way to
      use this in a hospital or a university — and the reason the endpoint is a setting rather than a fixed URL.</p>
    </div>
  </div>
</div></section>

<div class="band band-surface"><div class="wrap">
  {sec_head("Cost", "What a model build costs", "We will not quote a number we have not measured on your provider. The app's work log shows the tokens each turn, and this form does the arithmetic with your own rates.")}
  <form class="card" data-calc style="max-width:760px" onsubmit="return false">
    <div class="grid g2" style="gap:.8rem">
      <label style="display:grid;gap:.3rem;font-size:.875rem;color:var(--muted)">Input tokens for one build
        <input name="tokensIn" type="number" min="0" step="1000" value="40000" style="font:inherit;padding:.45rem .6rem;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink)"></label>
      <label style="display:grid;gap:.3rem;font-size:.875rem;color:var(--muted)">Output tokens for one build
        <input name="tokensOut" type="number" min="0" step="1000" value="8000" style="font:inherit;padding:.45rem .6rem;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink)"></label>
      <label style="display:grid;gap:.3rem;font-size:.875rem;color:var(--muted)">Your input rate, $ per million tokens
        <input name="rateIn" type="number" min="0" step="0.01" value="0.15" style="font:inherit;padding:.45rem .6rem;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink)"></label>
      <label style="display:grid;gap:.3rem;font-size:.875rem;color:var(--muted)">Your output rate, $ per million tokens
        <input name="rateOut" type="number" min="0" step="0.01" value="0.60" style="font:inherit;padding:.45rem .6rem;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink)"></label>
    </div>
    <div class="row-between mt2" style="border-top:1px solid var(--line);padding-top:.8rem">
      <span class="label">Estimated cost of one build</span>
      <span class="mono" style="font-size:1.5rem;font-weight:500" data-calc-out>—</span>
    </div>
    <p class="note mt1">The token figures are placeholders you should replace with the numbers from your own
    work log; the rates are placeholders too. This page deliberately carries no price list: provider prices
    change and regional access differs.</p>
  </form>
  <p class="note mt3">Cheaper by design: a local model costs nothing per token, a reasoning model spends its
  output budget on thinking, and none of it is billed by us. If your provider charges for cached input, the
  work log's token counts are what you reconcile against.</p>
</div></div>

<section class="band"><div class="wrap">
  {sec_head("Diagnostics", "When the endpoint is the problem", None)}
  {table(["Symptom", "Likely cause", "Check"], [
    ("Rejected key", "Wrong key, wrong project, or a key not enabled for the model.", "Connection diagnostics → live test."),
    ("Wrong URL", "The base path lacks <code>/v1</code>, or points at a chat UI.", "The endpoint field wants the API base, not the web page."),
    ("Unsupported model", "The model name is not served at that endpoint.", "Ask the endpoint for its model list; the app shows it in diagnostics."),
    ("Rate limit", "Concurrent runs from a shared key.", "The app retries; long sweeps should use a key with headroom."),
    ("Context overflow", "A very large model plus a long chat.", "The app shortens the older part of the chat and retries once."),
  ])}
</div></section>"""
    return shell("keys.html", "Keys, cost and privacy — MemoSim",
                 "No account, no MemoSim server, keys stored locally. Where prompts go, what a build costs, and how to use a local model.",
                 body, active="keys")


# ---------------------------------------------------------------- netlogo

def netlogo():
    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Lineage and credits</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">Built on NetLogo 7, on purpose</h1>
  <p class="lede">MemoSim is a modified fork of NetLogo, the agent-based modeling environment developed at the
  Center for Connected Learning at Northwestern University. The engine, the language and the published models
  are the reason this software is worth building on.</p>
  <div class="grid g3 mt3">
    {card("Same engine", "The NetLogo 7 engine, the NetLogo language, BehaviorSpace, the model file format and the bundled Models Library all come from NetLogo.", "Kept")}
    {card("Added", "The plan gate, the work log, pinned experiments, version history, the assistant pane, the live dashboard and the System Dynamics modeler.", "MemoSim")}
    {card("Not claimed", "Not affiliated with, endorsed by, or supported by the NetLogo project, Uri Wilensky or Northwestern University. Not a replacement.", "Independence")}
  </div>
</div></section>

<div id="licence" class="band band-surface"><div class="wrap">
  {sec_head("Licence", "GPL-2.0-or-later, with the obligations met", "Every release ships the licence, the attribution, the corresponding source and a compliance report.")}
  <div class="grid g2" style="align-items:start;gap:1.6rem">
    <div class="article">
      <p>MemoSim is free software under the <b>GNU General Public License, version 2 or any later version</b>.
      You can use it, study it, change it and redistribute it under the same terms.</p>
      <ul>
        <li>Corresponding source is attached to every release (GPL-2.0 §3(a)).</li>
        <li>Modified NetLogo source files carry a change notice with the date (§2(a)).</li>
        <li><code>licenses/</code> ships inside the app: GPL-2.0, the project licence, third-party notices,
        and the NetLogo Web attribution.</li>
        <li>The adapted language reference derives from the NetLogo User Manual (© Uri Wilensky) and stays
        under CC BY-SA 3.0.</li>
        <li>The bundled Models Library mixes licences, including CC BY-NC-SA models. Redistribution free of
        charge is fine; selling a build that contains them is not.</li>
      </ul>
    </div>
    {kv([("Project licence", "GPL-2.0-or-later"),
         ("Upstream", "NetLogo 7 · GPL-2.0-or-later · © Uri Wilensky"),
         ("Documentation", "Adapted language reference · CC BY-SA 3.0"),
         ("Source", f'<a href="{REPO}">github.com/MemoSim/app</a>'),
         ("Compliance", f'<a href="{REPO}/releases/download/v{VERSION}/COMPLIANCE-REPORT.md">COMPLIANCE-REPORT.md</a>'),
         ("No endorsement", "The NetLogo name is used descriptively only.")])}
  </div>
</div></div>

<section class="band"><div class="wrap">
  {sec_head("Files", "One format, one caution", "Model files are ordinary .nlogox files. There is one incompatibility, and it is stated here rather than discovered later.")}
  <div class="grid g2" style="align-items:start">
    <div class="card"><span class="kicker">Portability</span><h3>MemoSim writes the NetLogo 7.1 format</h3>
      <p>The engine identifies itself as <code>NetLogo 7.1.0-alpha1</code> and stamps model files accordingly.
      Stock NetLogo 7.0.4 reads that version string and refuses the file. Restamping the
      <code>version</code> attribute in the XML header makes it openable; features MemoSim added, such as the
      System Dynamics section, will not survive the trip.</p>
      <p>Files you created in stock NetLogo open in MemoSim without changes.</p></div>
    <div class="card"><span class="kicker">Credits</span><h3>What this stands on</h3>
      <ul class="clean">
        <li>NetLogo — Uri Wilensky, Center for Connected Learning, Northwestern University.</li>
        <li>BehaviorSpace — the experiment engine inside NetLogo.</li>
        <li>NetLogo Web — the browser engine and its attribution.</li>
        <li>IBM Plex — the type family on this site and in the app (SIL OFL).</li>
        <li>The Models Library contributors, whose work is the reason a library of models is meaningful.</li>
      </ul></div>
  </div>
</div></section>

<div class="band band-surface"><div class="wrap">
  {sec_head("For the NetLogo community", "If you are happy in NetLogo, stay", None)}
  <p class="statement">Nothing here is an argument against NetLogo. MemoSim exists for the step before a model is
  good: the exploratory stage where the question is still moving and the assumptions are not settled. When a
  model is finished, it is a NetLogo model, and it goes wherever NetLogo models go.
  <a href="{REPO}/discussions">Discussion is on GitHub</a>, and corrections are welcome — including to the
  claims on this page.</p>
</div></div>"""
    return shell("netlogo.html", "NetLogo, licence and credits — MemoSim",
                 "MemoSim is a modified fork of NetLogo 7 under GPL-2.0-or-later: what is kept, what is added, what is not claimed, and the one file-format caution.",
                 body, active="netlogo")


# ---------------------------------------------------------------- changelog

def changelog():
    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Changelog</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">Release history</h1>
  <p class="lede">Every release has a tag, a source archive and a checksum. This page summarises; the release
  notes are authoritative.</p>
  <div class="article mt3" style="max-width:820px">
    <div class="row-between" style="border-top:2px solid var(--ink);padding-top:.8rem">
      <h2 style="margin:0">1.1.4 <span class="tag t-keep">current</span></h2>
      <span class="label">{RELEASED}</span>
    </div>
    <p>The conversation between the user and the model is the subject of this release: agree first, show the
    work, and report failures honestly.</p>
    <h3>Plan first</h3>
    <ul>
      <li><code>propose_plan</code> restates the request and describes how the model addresses it — agents,
      environment, rules, measured outputs, levers, assumptions and what will change.</li>
      <li>Nothing is written until <b>Approve &amp; build</b>; <b>Change something</b> re-plans.</li>
      <li>Policy per workspace: auto, always, off. Writing tools refuse to run while the gate is closed.</li>
    </ul>
    <h3>One work log per turn</h3>
    <ul>
      <li>Every tool call, notice, duration and diff in one collapsible block, with a live phase, action count,
      thinking tokens and elapsed time.</li>
      <li>Failures open with the error text.</li>
    </ul>
    <h3>The approved model cannot drift</h3>
    <ul>
      <li><code>define_experiment</code> pins the model; edits are refused until the run ends or you unlock.</li>
      <li><code>run_experiment</code> refuses if the model changed after the experiment was defined, and
      estimates the number of runs before starting.</li>
    </ul>
    <h3>Honest failures, reasoning models, versions</h3>
    <ul>
      <li>Classified provider failures, each with its own handling; stalled streams retried as timeouts;
      connection diagnostics in the header.</li>
      <li><code>reasoning_content</code> streams parsed and shown; output budget up to 128k with automatic
      step-down; reasoning asked to stay short.</li>
      <li>Every change stored as a version, restorable from <b>Model history</b>; <b>Finish step</b> stops
      gracefully.</li>
      <li>193 unit tests cover the loop, tools, plan gate, experiment pin, truncation, streaming and errors.</li>
    </ul>
    <p class="note">Known limitations: no code signing or notarisation; the Windows installer is built by GitHub
    Actions; reasoning control depends on the provider; the web edition has no experiments.</p>
    <p><a href="{REPO}/releases/tag/v{VERSION}">Release notes for 1.1.4 →</a></p>

    <div class="row-between mt4" style="border-top:1px solid var(--line);padding-top:.8rem">
      <h2 style="margin:0">1.0.4</h2><span class="label">20 November 2026</span>
    </div>
    <p>The first release with the assistant, the live dashboard and the System Dynamics modeler in one
    application.</p>
    <ul>
      <li>Concurrent simulation, controls and live analytics: the view keeps running while you edit and while the
      assistant works.</li>
      <li>Responsive control grid; widget coordinates preserved between sessions.</li>
      <li>Collapsible chat dock that keeps history, draft and running simulation.</li>
      <li>Info tab → export to Word; new offline help set (manual, printable PDF, dictionary, licences).</li>
      <li>Windows build published separately; both installers bundle their runtime.</li>
    </ul>
    <p><a href="{REPO}/releases/tag/v1.0.4">Release notes for 1.0.4 →</a></p>
  </div>
</div></section>"""
    return shell("changelog.html", "Changelog — MemoSim",
                 "MemoSim release history: 1.1.4 (plan gate, work log, pinned experiments, honest failures) and 1.0.4.",
                 body)


# ---------------------------------------------------------------- work with us

def work_with_us():
    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">Work with us</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">Paid help, no paywall</h1>
  <p class="lede">MemoSim is free and complete under the GPL. Nothing is held back for paying clients. The
  engagements below sell a person's time, not a feature.</p>
  <div class="grid g3 mt3">
    {card("Workshops", "One or two days for a lab, a department or a government team. Bring a question you actually care about; leave with a model, an experiment and a results table.", "Teaching")}
    {card("Model reviews", "A written review of a model's structure, assumptions, documentation and experiment design — against the ODD template on the research page.", "Method")}
    {card("Models built to order", "A model designed, built, documented and handed over, with its experiment and its limits stated. The handover is a MemoSim file, not a lock-in.", "Build")}
  </div>
</div></section>

<div class="band band-surface"><div class="wrap">
  {sec_head("How it works", "Scope first, quote after", "No price list, because a workshop for six people and a review of a 4,000-line model are not the same job.")}
  <ol class="clean" style="display:grid;gap:.8rem;max-width:70ch">
    <li><b>You write with the question.</b> What decision does the model inform, and who has to believe it?</li>
    <li><b>We answer with scope.</b> Deliverables, dates, what we will not do, and what it costs. One page.</li>
    <li><b>You get the work, and the method.</b> Models, experiments, results tables and the documentation a
    reviewer will ask for.</li>
    <li><b>With your permission, the result becomes public.</b> An engagement that produces an open model
    strengthens the library; one that cannot be published is still priced the same way.</li>
  </ol>
  <div class="grid g2 mt3" style="align-items:start">
    <div class="card"><span class="kicker">Get in touch</span><h3>Email</h3>
      <p>Describe the question and the deadline. A reply comes from a person, not a form.</p>
      <p><a class="btn btn-primary" href="mailto:{CONTACT}?subject=MemoSim%20engagement">Write to {CONTACT}</a></p>
    </div>
    <div class="card"><span class="kicker">Before you write</span><h3>You may not need us</h3>
      <p>The software, the library, the manual and the Memos are free. Many questions are answered by opening a
      model and changing one parameter. If that is enough, that is the correct outcome — and the
      <a href="{REPO}/discussions">Discussions</a> are there for the rest.</p>
    </div>
  </div>
</div></div>

<section class="band"><div class="wrap">
  <div class="row-between">
    <div>
      <h2>Or start where everyone starts</h2>
      <p class="lede mt1">Download the studio and open a model. It takes five minutes and costs nothing.</p>
    </div>
    <div class="row">
      <a class="btn btn-primary" href="download.html">Download {VERSION}</a>
      <a class="btn btn-ghost" href="library/">Browse the library</a>
    </div>
  </div>
</div></section>"""
    return shell("work-with-us.html", "Work with us — MemoSim",
                 "Workshops, model reviews and models built to order. The software stays free; engagements sell time and expertise, scoped and quoted after scope.",
                 body, active="services")


# ---------------------------------------------------------------- about

def about():
    body = f"""
<section class="band"><div class="wrap">
  <span class="eyebrow">About</span>
  <h1 style="margin:.5rem 0 .9rem;font-size:clamp(2rem,4vw,2.75rem)">A model is a memo you can run</h1>
  <p class="lede">A memo is how a professional puts an argument on paper: short, written for someone, and clear
  about what it assumes. A MemoSim model is that argument in motion.</p>
  <div class="grid g2 mt3" style="align-items:start;gap:2rem">
    <div class="article" style="gap:.9rem">
      <p class="story">It names its agents and their rules, exposes the levers, and lets a reader change them and
      watch what follows. When the result surprises you, you revise the memo and run it again.</p>
      <p>The software exists to make one thing normal: testing an idea about a complex system by running it,
      rather than asserting it in prose. That is why the assistant plans before it writes, why every change is
      logged, and why every published Memo shows its limits above its finding.</p>
      <h3>Who makes it</h3>
      <p>MemoSim is designed and maintained by <b>Ammar Jalalimanesh</b>, an industrial and systems engineer who
      works on agent-based modeling — including a PhD on agent-based simulation of radiotherapy — and on the
      unglamorous part: making a model someone else can read, run and challenge.</p>
      <p><a href="mailto:{CONTACT}">{CONTACT}</a> · <a href="{REPO}">GitHub</a></p>
      <h3>Why it is free</h3>
      <p>Because a method spreads by being used, not by being sold, and because a model someone cannot inspect is
      not evidence. MemoSim is GPL-2.0-or-later; the engagements on <a href="work-with-us.html">Work with us</a>
      fund the development without gating the software.</p>
    </div>
    <div style="display:grid;gap:1rem">
      {kv([("Name", "MemoSim — MEM-oh-sim, one word, capital M and S"),
           ("Category", "Agent-based modeling studio"),
           ("Engine", "NetLogo 7, GPL-2.0-or-later"),
           ("Platforms", "macOS 11+ (Apple silicon), Windows 10/11 x64"),
           ("Current version", f"{VERSION}, {RELEASED}"),
           ("Maintainer", "Ammar Jalalimanesh"),
           ("Project", f'<a href="{REPO}">github.com/MemoSim/app</a>')])}
      <div class="card"><span class="kicker">Press kit</span><h3>Marks and colours</h3>
        <p>The node-M mark, the wordmark and the one-colour versions, plus the palette.</p>
        <p class="row">
          <a class="btn btn-ghost btn-sm" href="assets/memosim-mark.svg" download>Mark (SVG)</a>
          <a class="btn btn-ghost btn-sm" href="assets/memosim-mark-1024.png" download>Mark (PNG)</a>
          <a class="btn btn-ghost btn-sm" href="assets/memosim-brand.md">Palette (MD)</a>
        </p>
      </div>
    </div>
  </div>
</div></section>

<div class="band band-surface"><div class="wrap">
  {sec_head("The name", "Two things called MemoSim, and a descriptor", "A research project at RWTH Aachen used the same name from 2016 to 2018 for memoized simulation. Pair the name with the category, and there is no ambiguity — for people, or for search.")}
  <div class="grid g2" style="align-items:start">
    <div class="card"><span class="kicker">Writing it</span><h3>MemoSim, always</h3>
      <p>One word, capital M and S. Not Memosim, MEMOSIM, Memo Sim or Memo-Sim. First mention: "MemoSim, the
      agent-based modeling studio".</p></div>
    <div class="card"><span class="kicker">Series</span><h3>Memos</h3>
      <p>The publications are Memos: one question, one model, one finding, with a runnable file. Product
      features keep plain names — Plan, Work log, Experiments, History.</p></div>
  </div>
</div></div>

<section class="band"><div class="wrap">
  {sec_head("Colophon", "What this site is made of", None)}
  <div class="grid g3">
    {card("Type", "IBM Plex Sans, Serif and Mono, self-hosted as WOFF2. One open-licensed family, because the product is open-licensed.", "SIL OFL")}
    {card("Colour", "Cream paper, midnight instrument, mint for a live model, amber where you act. Mint never carries text on cream: it measures 1.4:1.", "Palette")}
    {card("Built", "Static pages generated from a script, with every figure traceable to a published CSV. No trackers, no cookies, no consent banner.", "Plain HTML")}
  </div>
</div></section>"""
    return shell("about.html", "About — MemoSim",
                 "Why MemoSim exists, who maintains it, why it is free, the name story, and the colophon.",
                 body)




# ---------------------------------------------------------------- how it works

def how_it_works():
    seg = [ (float(v), r["metrics"]["mean-same-share"]["mean"], r["metrics"]["mean-same-share"]["sd"])
            for v, r in sorted(RUNS["01-segregation"]["results"].items(), key=lambda kv: float(kv[0])) ]
    at0, at03, at07 = seg[0][1], seg[3][1], seg[-1][1]
    rows = "".join(
        f"<tr data-mf='{v:.1f}' data-share='{m:.2f}'><td>{v:g}</td>"
        f"<td class='num'>{m:.2f}</td><td class='num'>{sd:.3f}</td></tr>"
        for v, m, sd in seg)
    chart = line_chart(seg, 0.5, 1.0, [0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
                       "min-fraction", "same-group neighbours", width=520, height=250)

    log_rows = [
        ("1", "read the request, restated the mechanism", "plan · awaiting approval"),
        ("2", "get_model → 1,089 residents, 2 sliders", "0.4 s"),
        ("3", "write_code → add mean-same-share reporter", "+6 lines"),
        ("4", "define_experiment → min-fraction 0–0.7, 12 reps", "model pinned"),
        ("5", "run_experiment → 96 runs, headless", "2 m 11 s"),
        ("6", "report → table, chart, methods text", "4 files"),
    ]
    log = "".join(
        f'<div class="log-row" data-anim style="animation-delay:{0.06 * i + 0.05:.2f}s">'
        f'<span class="n">{n}</span><span class="t">{t}</span><span class="d">{d}</span></div>'
        for i, (n, t, d) in enumerate(log_rows))

    panels = [
        ("Ask", "You type the question the way you would say it out loud.", [
            "No syntax, no widgets, no code — a sentence and the mechanism behind it.",
            "The assistant asks back when something is ambiguous: how many agents, what rule, measured how?",
            "Or you start from one of 62 library models, each with its assumptions already written down.",
        ]),
        ("Plan", "Before anything is written, it restates the request as a plan.", [
            "Agents, rules, what will be measured, what will be assumed, what will change.",
            "Writing tools refuse to run while this gate is open, and say why.",
            "Approve &amp; build opens the gate. <em>Change something</em> sends a correction and it re-plans.",
        ]),
        ("Build", "One work log per turn: every call, duration and diff.", [
            "Six actions in this turn, each timed, each inspectable, failures included.",
            "The change is one read-only reporter. The move rule was not touched.",
            "What it writes is ordinary NetLogo code you can edit by hand afterwards.",
        ]),
        ("Run", "Define the experiment, and the model is pinned.", [
            "min-fraction from 0 to 0.7, 12 repetitions, 150 ticks, 96 runs in total.",
            "Code and world edits are refused until the run finishes or you unlock it.",
            "It refuses to run an experiment on a model that changed since you approved it.",
        ]),
        ("Check", "The table is the artefact. The chart is a convenience.", [
            f"{at0:.0%} of neighbours already share a resident's group at a threshold of zero.",
            f"{at03:.0%} at 0.3, {at07:.0%} at 0.7 — and the standard deviation stays under two points.",
            "Every figure on this site traces back to a CSV like this one.",
        ]),
        ("Again", "The purpose of a model is the next question.", [
            "Change one assumption, re-run the same sweep, compare the two tables.",
            "Every version is restorable, so the earlier model is never lost.",
            "The panel on the right loads the actual .nlogox file, so you can drag a slider and run it.",
        ]),
    ]
    step_parts = []
    for i, (name, title, bullets) in enumerate(panels):
        items = "".join("<li>" + b + "</li>" for b in bullets)
        cls = " is-active" if i == 0 else ""
        aria = "false" if i == 0 else "true"
        step_parts.append(
            '<div class="tstep%s" data-panel="%d" aria-hidden="%s">'
            '<span class="label">Step %d — %s</span><h2>%s</h2><ul>%s</ul></div>'
            % (cls, i + 1, aria, i + 1, esc(name), esc(title), items))
    step_html = "".join(step_parts)

    rail_items = "".join(
        f'<li data-rail="{i + 1}" class="{"is-now" if i == 0 else ""}"><button type="button">'
        f'<span class="n">0{i + 1}</span><span class="t">{esc(p[0])}</span></button></li>'
        for i, p in enumerate(panels))

    scenes = f"""
<div class="scene is-active" data-scene="1" aria-hidden="false">
  <div class="msg msg-user" data-anim>Does a preference for a third of your neighbours turn a mixed
  neighbourhood into two?</div>
  <div class="msg msg-ai" data-anim style="animation-delay:.35s"><span class="who">assistant</span>
  I can model that with residents on a 33×33 grid who move when fewer than 30% of their occupied neighbours
  share their group. Before I build it, here is the plan.</div>
  <p class="scene-note" style="margin-top:auto">This is the first message of the session Memo 01 came from.</p>
</div>

<div class="scene" data-scene="2" aria-hidden="true">
  <div data-anim>{plan_card()}</div>
  <p class="scene-note">Nothing is written yet. The gate is closed until you approve.</p>
</div>

<div class="scene" data-scene="3" aria-hidden="true">
  <div class="log">{log}</div>
  <div data-anim style="animation-delay:.5s">{diff_block()}</div>
</div>

<div class="scene" data-scene="4" aria-hidden="true">
  <div class="exp" data-anim>
    <div class="row"><span>min-fraction</span><b>0 → 0.7, step 0.1</b></div>
    <div class="row"><span>repetitions</span><b>12 per value</b></div>
    <div class="row"><span>time limit</span><b>150 ticks</b></div>
    <div class="row"><span>recorded</span><b>mean-same-share</b></div>
    <div class="row"><span>status</span><b>model pinned · running headless</b></div>
  </div>
  <div class="bar-track"><div class="bar-fill" data-bar></div></div>
  <p class="scene-note" data-run-label>0 of 96 runs</p>
  <p class="scene-note" style="margin-top:auto">Edits are refused while this runs. The model cannot drift
  from the one you approved.</p>
</div>

<div class="scene" data-scene="5" aria-hidden="true">
  <div class="results">
    <div class="tablewrap"><table>
      <thead><tr><th>threshold</th><th class="num">same-group</th><th class="num">s.d.</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <div class="chart-wrap" data-chart-wrap>{chart}</div>
  </div>
  <p class="scene-note">Means of 12 runs per threshold. The full 96-row table ships with Memo 01.</p>
</div>

<div class="scene" data-scene="6" aria-hidden="true">
  <div class="slider-demo" data-anim>
    <div class="val"><span>same-neighbour preference</span><output data-slider-out>30%</output></div>
    <input type="range" min="0" max="70" step="5" value="30" data-slider>
    <div class="compare-mini">
      <div class="cm-row"><span>no preference · 0</span><i style="width:57%"></i><b>57%</b></div>
      <div class="cm-row is-now"><span data-cm-label>at 0.3</span><i data-cm-bar style="width:64%"></i><b data-cm-val>64%</b></div>
    </div>
    <p class="read" data-slider-read>measured mean same-group share</p>
  </div>
  <div class="cta-row">
    <button class="btn btn-primary" type="button" data-load-nlw>Load the model here (1.2 MB)</button>
    <a class="btn btn-ghost" href="memos/01-segregation.html">Read Memo 01</a>
  </div>
  <div data-nlw-holder style="margin-top:.4rem"></div>
  <p class="scene-note">The number moves because it was measured, not animated: each threshold in the table
  from step 5 is the mean of 12 runs.</p>
</div>"""

    body = f"""
<section class="tour"><div class="wrap" data-tour>
  <div class="tour-head">
    <span class="eyebrow">How it works</span>
    <h1>From a question to a finished model, in six steps</h1>
    <p class="lede">This is one real session, not a diagram: the question, the plan, the build, the run, the
    check, and the change that follows. Every number below comes from a published run you can download.</p>
    <ol class="rail" aria-label="The six steps">{rail_items}</ol>
  </div>

  <div class="tour-body">
    <div class="tour-copy">
      {step_html}
      <div class="tour-nav">
        <button class="btn btn-ghost btn-sm" type="button" data-prev hidden>Back</button>
        <button class="btn btn-primary btn-sm" type="button" data-next>Write the question</button>
        <span class="count" data-counter>Step 1 of 6</span>
      </div>
    </div>
    <div class="screen">
      <div class="screen-bar"><span class="dot"></span>memosim — residential-segregation.nlogox
        <span class="badge">session</span></div>
      <div class="screen-body">{scenes}</div>
    </div>
  </div>

  <p class="note mt3" style="max-width:70ch">The model in step six is the file Memo 01 ran, served from this
  site. NetLogo Web runs it in your browser; the sweeps themselves need the desktop edition, which is why the
  table in step 5 was produced headless and published as a CSV.</p>
</div></section>
<script src="assets/tour.js" defer></script>
"""
    return shell("how-it-works.html", "How MemoSim works — from question to finished model",
                 "A six-step walkthrough of one real MemoSim session: the question, the plan you approve, the build, the pinned run, the results table, and the next question.",
                 body, active="how")


# ---------------------------------------------------------------- try

def try_page(models):
    opts = "".join(
        f'<option value="{m["slug"]}"{" selected" if m["slug"] == "residential-segregation" else ""}>{esc(m["title"])} — {esc(m["sector"])}</option>'
        for m in sorted(models, key=lambda x: (x["sector"], x["title"])))
    body = f"""
<section class="band band-tight"><div class="wrap">
  <div class="row-between" style="align-items:flex-end;gap:1rem">
    <div>
      <span class="eyebrow">Run it now</span>
      <h1 style="margin:.4rem 0 .3rem;font-size:clamp(1.6rem,3vw,2.1rem)">A model in your browser</h1>
      <p class="note" style="max-width:62ch">NetLogo Web 2.15.3, served from this site — the real NetLogo engine,
      not a video. Pick a model, press <b>Setup</b>, then <b>Go</b>. Nothing is uploaded and nothing is installed.
      All 62 library models were run here and all 62 work; each one is also downloadable as a
      <code>.nlogox</code> file. First visit downloads about 1.2 MB (the engine is 4.6 MB uncompressed);
      after that your browser caches it.</p>
    </div>
    <label class="search" style="flex:0 1 320px"><span class="mono" style="font-size:.7rem;color:var(--muted)">MODEL</span>
      <select id="model-pick" style="border:0;background:transparent;font:inherit;font-size:.9rem;color:var(--ink);width:100%">{opts}</select>
    </label>
  </div>
</div></section>
<section class="band" style="padding-top:0">
  <div class="wrap" style="max-width:1400px">
    <div class="figure" style="padding:0;overflow:hidden">
      <div class="figure-bar"><span class="dot"></span>nlw · 2.15.3<span class="badge">browser</span></div>
      <iframe id="nlw" title="NetLogo Web" src="../nlw/index.html?url=/library/files/residential-segregation.nlogox"
        style="display:block;width:100%;height:min(78vh,900px);border:0;background:var(--paper)"></iframe>
    </div>
    <p class="note mt2">Engine: NetLogo Web 2.15.3 — the browser edition of the NetLogo engine. It supports the
    NetLogo 6.4 language; MemoSim's desktop engine is NetLogo 7. Experiments and BehaviorSpace runs are
    desktop-only. <a href="../library/">Back to the library →</a></p>
  </div>
</section>
"""
    return shell("try/index.html", "Run a model in your browser — MemoSim",
                 "NetLogo Web 2.15.3 running MemoSim library models in the page: pick a model, press Setup, then Go.",
                 body, depth=1, active="try",
                 extra_body='<script src="../assets/try.js" defer></script>')


# ---------------------------------------------------------------- 404

def notfound():
    body = f"""
<section class="band"><div class="wrap" style="padding-block:3rem">
  <span class="eyebrow">404</span>
  <h1 style="margin:.6rem 0 .9rem">This page is not in the model</h1>
  <p class="lede">The link is broken, or the page moved. The library, the Memos and the download page are all
  one click away.</p>
  <div class="row mt2">
    <a class="btn btn-primary" href="download.html">Download {VERSION}</a>
    <a class="btn btn-ghost" href="library/">Library</a>
    <a class="btn btn-ghost" href="memos/">Memos</a>
    <a class="btn btn-ghost" href="docs.html">Docs</a>
  </div>
</div></section>"""
    return shell("404.html", "Page not found — MemoSim",
                 "That page does not exist. Download MemoSim, browse the library or read a Memo.",
                 body)
