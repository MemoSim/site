# memosim.com

The site generator, the model library and the Memos behind **https://memosim.com**.

The site is static: `build.py` renders every page from `data/models.json`, `data/runs/*.json` and the
model files in `models/`, then writes `build/`. GitHub Pages serves the `gh-pages` branch, which is
exactly the contents of `build/` plus `CNAME` and `.nojekyll`.

## Build

```bash
python3 build.py            # writes build/ and checks every local link
./deploy.sh --dry-run       # build only
./deploy.sh                 # build, then push build/ to gh-pages
```

No dependencies beyond the Python standard library.

## Layout

| Path | What it is |
|---|---|
| `build.py` | renders the site; also the link checker |
| `infra.py` | shell, components, charts, brand tokens |
| `pages_a.py`, `pages_b.py` | page content |
| `data/models.json` | the 62-model library, extracted from each model's Info tab |
| `data/runs/*.json`, `*.csv` | the headless run results the Memos quote |
| `models/library/*.nlogox` | the model files published in the library |
| `models/memos/*.nlogox` | the exact model copies each Memo ran |
| `tools/extract_models.py` | rebuilds `data/models.json` from a MemoSim `Models` folder |
| `tools/run_experiments.py` | reruns the three Memo sweeps headless, writes `data/runs/` |
| `assets/` | stylesheet, scripts, self-hosted IBM Plex, manual PDF, marks |

## Running models in the browser

`nlw/index.html` is NetLogo Web 2.15.3 (one self-contained file, redistributed under its own licence — see
`nlw/NOTICE.txt`). `/try/` wraps it in a picker; every model page links into it. The compatibility check
lives in `data/nlw-compat.json`: all 62 models were loaded, set up and run on 3 December 2026, ticks
advancing in every case. Experiments and sweeps remain desktop-only.

## Hosting

The records to paste into Cloudflare, and the registrar step, are in [`dns/README.md`](./dns/README.md).

- **GitHub Pages**, source = `gh-pages` branch (root), custom domain `memosim.com`.
- **Cloudflare in front** (proxied, SSL mode Full, Always Use HTTPS on): TLS terminates at the edge with a
  Cloudflare Universal certificate for `memosim.com`. GitHub's own certificate stays unissued while the proxy
  is on — that is the trade-off accepted on 3 December 2026, recorded in `dns/README.md`.
- **DNS**: point the domain at Pages — `A` records `185.199.108.153`–`185.199.111.153`, `AAAA`
  `2606:50c0:8000::153`–`::156`, and `CNAME www → memosim.github.io`.
- Installers (368 MB) stay on GitHub Releases; they are never copied into this repository.

## Numbers on the site

Every figure traces to `data/runs/`. If you change a Memo, rerun `tools/run_experiments.py` first, then
`build.py`, and the prose picks up the new values.

Engine for the published runs: MemoSim 1.1.4, NetLogo 7.1.0-alpha1, headless, 2 December 2026.
