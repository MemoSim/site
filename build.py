#!/usr/bin/env python3
"""Build memosim.com into ./build.

    python3 build.py

Writes every page, copies assets, packages the Memo files, then checks that every
local link and asset reference resolves.
"""
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

import pages_a
import pages_b
from infra import ASSETS, BUILD, CONTACT, MODEL_COUNT, MODELS, REPO, RELEASED, RUNS, SITE, SITE_URL, VERSION

PAGES = {}


def emit(rel, html):
    PAGES[rel] = html


def write_all():
    for rel, html in PAGES.items():
        path = BUILD / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf8")


def seed_models():
    """Copy the committed model files into build/ so a fresh clone can build."""
    for src_dir, dst_dir in ((SITE / "models" / "library", BUILD / "library" / "files"),
                             (SITE / "models" / "memos", BUILD / "memos" / "files")):
        dst_dir.mkdir(parents=True, exist_ok=True)
        for f in sorted(src_dir.glob("*.nlogox")):
            target = dst_dir / f.name
            if not target.exists() or f.stat().st_mtime > target.stat().st_mtime:
                shutil.copy2(f, target)


def copy_assets():
    dst = BUILD / "assets"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(SITE / "assets", dst)
    (dst / "img").mkdir(parents=True, exist_ok=True)


def publish_nlw():
    """NetLogo Web is a single self-contained HTML file; copy it in so models run in the browser."""
    src = SITE / "nlw"
    if not src.exists():
        return
    dst = BUILD / "nlw"
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.iterdir()):
        if f.is_file():
            shutil.copy2(f, dst / f.name)
    print(f"  nlw  build/nlw/index.html · {(dst / 'index.html').stat().st_size / 1e6:.1f} MB")


def publish_data():
    out = BUILD / "data"
    out.mkdir(parents=True, exist_ok=True)
    for memo in ("01-segregation", "02-polarization", "03-rumor-debunk"):
        src = SITE / "data" / "runs" / f"{memo}.csv"
        shutil.copy2(src, out / f"memo-{memo.split('-')[0]}-runs.csv")


def package_memos():
    files_dir = BUILD / "memos" / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    readme = """MemoSim Memo 01 — files and how to repeat the runs
=================================================

Each .nlogox file is one threshold. The experiment is inside the file; this engine's
experiment format does not accept a value set in a single file, so a sweep is written
as one copy per value.

Open any file in MemoSim and press the experiment's Run button, or run it headless:

  java -cp '*' org.nlogo.headless.Main \\
    --model 01-segregation-0p3.nlogox \\
    --experiment segregation-threshold-sweep --table -

The engine lives in the app bundle:
  macOS   /Applications/MemoSim.app/Contents/{app,runtime/Contents/Home/bin/java}
  Windows C:\\Program Files\\MemoSim\\

Values in this folder: 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7
Repetitions: 12 · Time limit: 150 ticks · Metric: mean-same-share

The raw table is memo-01-runs.csv at the root of this site (/data/), with the swept
value prepended to each row.

No seed is fixed in the model, so a re-run reproduces the distribution, not the digits.
"""
    specs = [
        ("01-segregation", "MemoSim Memo 01 — Residential segregation", "segregation-threshold-sweep", 0.3),
        ("02-polarization", "MemoSim Memo 02 — Opinion polarisation", "noise-sweep", 0.05),
        ("03-rumor-debunk", "MemoSim Memo 03 — Rumour and debunking", "debunk-rate-sweep", 0.1),
    ]
    memo_readme = {
        "01-segregation": readme,
        "02-polarization": readme.replace("01-segregation", "02-polarization").replace(
            "01-segregation — files", "02-polarization — files").replace(
            "segregation-threshold-sweep", "noise-sweep").replace(
            "Values in this folder: 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7",
            "Values in this folder: 0, 0.02, 0.05, 0.1, 0.2, 0.4").replace(
            "Repetitions: 12 · Time limit: 150 ticks · Metric: mean-same-share",
            "Repetitions: 20 · Time limit: 300 ticks · Metrics: polarization, spread, mean-opinion, cluster-count, share-with-neighbour").replace(
            "memo-01-runs.csv", "memo-02-runs.csv").replace(
            "MemoSim Memo 01 — files", "MemoSim Memo 02 — files").replace(
            "one threshold", "one noise level"),
        "03-rumor-debunk": readme.replace("01-segregation", "03-rumor-debunk").replace(
            "01-segregation — files", "03-rumor-debunk — files").replace(
            "segregation-threshold-sweep", "debunk-rate-sweep").replace(
            "Values in this folder: 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7",
            "Values in this folder: 0, 0.02, 0.05, 0.1, 0.2, 0.4").replace(
            "Repetitions: 12 · Time limit: 150 ticks · Metric: mean-same-share",
            "Repetitions: 20 · Time limit: 400 ticks · Metrics: pct-believe, pct-debunked, pct-unaware").replace(
            "memo-01-runs.csv", "memo-03-runs.csv").replace(
            "MemoSim Memo 01 — files", "MemoSim Memo 03 — files").replace(
            "one threshold", "one debunk rate"),
    }
    for memo_id, title, experiment, baseline in specs:
        tag = str(baseline).replace(".", "p")
        prefix = memo_id.split("-")[0]
        models = sorted(files_dir.glob(f"{memo_id}-*.nlogox"))
        # keep both the sweep copies and one representative file
        zpath = files_dir / f"{memo_id}-files.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("README.txt", memo_readme[memo_id])
            for m in models:
                if m.name.endswith("-files.zip"):
                    continue
                z.write(m, m.name)
            csv = SITE / "data" / "runs" / f"{memo_id}.csv"
            z.write(csv, f"memo-{prefix}-runs.csv")
        print(f"  zip  {zpath.relative_to(BUILD)} · {zpath.stat().st_size / 1024:.0f} KB · {len(models)} models")


def extras():
    # machine-readable citation
    cff = f"""cff-version: 1.2.0
message: "Citation metadata for MemoSim. A DOI per release is not yet minted; cite the version tag."
title: "MemoSim: an agent-based modeling studio"
abstract: >-
  A free, open-source agent-based modeling studio built on the NetLogo 7 engine.
  A model is proposed as a plan, approved, built, pinned and run, with every change logged.
  This is an independent project, not affiliated with or endorsed by the NetLogo project.
authors:
  - family-names: "Jalalimanesh"
    given-names: "Ammar"
type: software
license: GPL-2.0-or-later
repository-code: "{REPO}"
url: "{SITE_URL}"
version: "{VERSION}"
date-released: "2026-11-22"
keywords:
  - agent-based modeling
  - simulation
  - NetLogo
  - reproducibility
"""
    (BUILD / "assets" / "CITATION.cff").write_text(cff, encoding="utf8")

    bib = f"""@software{{memosim2026,
  title   = {{MemoSim: an agent-based modeling studio}},
  author  = {{Jalalimanesh, Ammar}},
  year    = {{2026}},
  version = {{{VERSION}}},
  url     = {{{SITE_URL}}},
  note    = {{GPL-2.0-or-later. Independent project built on the NetLogo 7 engine.}},
  license = {{GPL-2.0-or-later}}
}}
"""
    (BUILD / "assets" / "memosim.bib").write_text(bib, encoding="utf8")

    brand = """# MemoSim brand sheet

## Marks
- `memosim-mark.svg`, `memosim-mark-1024.png` — the node-M on midnight.
- One-colour use: midnight on cream, or cream on midnight. Do not tint the nodes.
- At 32 px and below use `favicon.svg` (the two lower nodes removed).

## Colour roles
| Token | Hex | Job |
|---|---|---|
| Midnight | `#102C3A` | the instrument: text, dark bands, app frame |
| Cream | `#F4F1E8` | the paper: the dominant background |
| Mint | `#60E0C3` | the live model: agents, running state. On midnight only (9.0:1) |
| Amber | `#F4BE69` | where you act, or where the evidence is. Never decorative |
| Deep teal | `#08735F` | links and structure on cream (5.1:1) |
| Amber ink | `#8A5300` | amber as text on cream (5.6:1) |
| Stop | `#A13A2E` | structural warning only |

Mint on cream measures 1.4:1 and never carries text on a light ground.

## Type
IBM Plex Sans (headings, interface), IBM Plex Serif (Memos, long reading), IBM Plex Mono
(code, parameters, figure labels). One family, SIL OFL.

## Voice
Exact beats impressive. Say "run 1,200 simulations across three parameters", not
"unlock powerful insights". Never: predict, guarantee, seamless, unlock, revolutionary,
insights, platform, effortless, AI-powered, copilot, no-code.
"""
    (BUILD / "assets" / "memosim-brand.md").write_text(brand, encoding="utf8")

    logo = SITE.parent / "MemoSim-logo-1024.png"
    if logo.exists():
        shutil.copy2(logo, BUILD / "assets" / "memosim-mark-1024.png")

    (BUILD / "CNAME").write_text("memosim.com\n", encoding="utf8")
    (BUILD / ".nojekyll").write_text("", encoding="utf8")
    (BUILD / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://memosim.com/sitemap.xml\n", encoding="utf8")

    urls = []
    for rel in PAGES:
        if rel.endswith("404.html"):
            continue
        u = rel[:-len("index.html")] if rel.endswith("index.html") else rel
        urls.append(f"  <url><loc>{SITE_URL}/{u}</loc></url>")
    (BUILD / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(sorted(urls)) + "\n</urlset>\n", encoding="utf8")


def check_links():
    """Every local href/src must resolve to a file in build/."""
    missing = []
    for rel, html in PAGES.items():
        base = (BUILD / rel).parent
        for attr in re.findall(r'(?:href|src)="([^"]+)"', html):
            if attr.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            target = attr.split("#")[0].split("?")[0]
            if not target:
                continue
            path = (base / target).resolve()
            if not path.exists():
                missing.append(f"{rel} -> {attr}")
    # assets referenced from pages but written later (og.png, touch-icon.png) are made in a separate step
    ignore = ("assets/img/og.png", "assets/img/touch-icon.png")
    missing = [m for m in missing if not any(i in m for i in ignore)]
    return missing


def main():
    emit("index.html", pages_a.home())
    emit("download.html", pages_a.download())
    emit("library/index.html", pages_a.library_index())
    for m in MODELS:
        emit(f"library/{m['slug']}.html", pages_a.model_page(m))
    emit("memos/index.html", pages_a.memos_index())
    emit("memos/01-segregation.html", pages_a.memo01())
    emit("memos/02-polarization.html", pages_a.memo02())
    emit("memos/03-rumor-debunk.html", pages_a.memo03())
    emit("how-it-works.html", pages_b.how_it_works())
    emit("try/index.html", pages_b.try_page(MODELS))
    emit("docs.html", pages_b.docs())
    emit("research.html", pages_b.research())
    emit("keys.html", pages_b.keys())
    emit("netlogo.html", pages_b.netlogo())
    emit("changelog.html", pages_b.changelog())
    emit("work-with-us.html", pages_b.work_with_us())
    emit("about.html", pages_b.about())
    emit("404.html", pages_b.notfound())

    seed_models()
    copy_assets()
    publish_data()
    publish_nlw()
    print("packaging Memo files…")
    package_memos()
    write_all()
    extras()

    total = sum(len(h) for h in PAGES.values())
    print(f"\n{len(PAGES)} pages · {total / 1024:.0f} KB of HTML · build at {BUILD}")
    missing = check_links()
    if missing:
        print(f"\n{len(missing)} broken local references:")
        for m in missing[:40]:
            print("  ", m)
        return 1
    print("all local links and assets resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
