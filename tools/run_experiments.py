#!/usr/bin/env python3
"""Run the three MemoSim Memos as real headless BehaviorSpace experiments.

For every Memo:
  1. copy the library model,
  2. append read-only reporters used by the Memo,
  3. pin the swept slider and the held-constant sliders,
  4. insert a BehaviorSpace experiment,
  5. run it in the MemoSim headless engine, one process per parameter value,
  6. aggregate the CSV into data/runs/<memo>.json and publish the runnable model.

Nothing here simulates results: every number the site prints comes from these CSVs.
"""
import concurrent.futures as cf
import csv
import json
import re
import statistics
import subprocess
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
LIB = SITE / "build" / "library" / "files"
OUT_MODELS = SITE / "build" / "memos" / "files"
OUT_RUNS = SITE / "data" / "runs"
JAVA = "/Applications/MemoSim.app/Contents/runtime/Contents/Home/bin/java"
CP = "/Applications/MemoSim.app/Contents/app"

MEMOS = [
    {
        "id": "01-segregation",
        "model": "residential-segregation",
        "experiment": "segregation-threshold-sweep",
        "sweep": {"variable": "min-fraction", "values": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]},
        "fixed": {"move-prob": 1.0},
        "reps": 12,
        "time_limit": 150,
        "reporters": {
            "mean-same-share": """
to-report mean-same-share
  if not any? residents [ report 0 ]
  let tot 0
  let cnt 0
  ask residents [
    let myg group
    let nbs neighbors with [ any? residents-here ]
    if any? nbs [
      set tot tot + (count nbs with [ any? residents-here with [ group = myg ] ]) / (count nbs)
      set cnt cnt + 1
    ]
  ]
  if cnt = 0 [ report 0 ]
  report tot / cnt
end
""",
            "same-group-at-zero": """
to-report same-group-at-zero
  if not any? residents [ report 0 ]
  report mean [ (count (neighbors with [ any? residents-here with [ group = [group] of myself ] ])) / (max (list 1 (count (neighbors with [ occupied? ])))) ] of residents
end
""",
        },
        "metrics": ["mean-same-share"],
    },
    {
        "id": "02-polarization",
        "model": "opinion-polarization",
        "experiment": "noise-sweep",
        "sweep": {"variable": "noise", "values": [0.0, 0.02, 0.05, 0.1, 0.2, 0.4]},
        "fixed": {"confidence": 0.3, "influence": 0.5},
        "reps": 20,
        "time_limit": 300,
        "reporters": {
            "share-with-neighbour": """
to-report share-with-neighbour
  if not any? people [ report 0 ]
  report count people with [ any? other people-on neighbors ] / count people
end
""",
            "cluster-count": """
to-report cluster-count
  ; count opinion clusters: residents whose opinion is within 0.1 of nobody further than 0.1
  if not any? people [ report 0 ]
  let ops sort [ opinion ] of people
  let clusters 0
  let anchor first ops
  foreach ops [
    o -> if (o - anchor) > 0.1 [
      set clusters clusters + 1
      set anchor o
    ]
  ]
  report clusters + 1
end
""",
        },
        "metrics": ["polarization", "spread", "mean-opinion", "cluster-count", "share-with-neighbour"],
    },
    {
        "id": "03-rumor-debunk",
        "model": "rumor-and-misinformation-diffusion",
        "experiment": "debunk-rate-sweep",
        "sweep": {"variable": "debunk-rate", "values": [0.0, 0.02, 0.05, 0.1, 0.2, 0.4]},
        "fixed": {"population": 300, "spread-rate": 0.2, "skepticism-resist": 0.5},
        "reps": 20,
        "time_limit": 400,
        "reporters": {},
        "metrics": ["pct-believe", "pct-debunked", "pct-unaware"],
    },
]


def set_slider(xml, variable, value):
    pat = re.compile(r'<slider\b[^>]*\bvariable="%s"[^>]*>' % re.escape(variable))

    def repl(m):
        tag = re.sub(r'default="[^"]*"', 'default="%s"' % value, m.group(0))
        return tag

    new, n = pat.subn(repl, xml)
    if n == 0:
        raise SystemExit(f"slider {variable} not found")
    return new


def build_model(memo, value):
    src = LIB / f"{memo['model']}.nlogox"
    xml = src.read_text(encoding="utf8")
    for name, code in memo["reporters"].items():
        if f"to-report {name}" not in xml:
            xml = xml.replace("]]></code>", code.rstrip() + "\n]]></code>")
    for var, val in memo["fixed"].items():
        xml = set_slider(xml, var, val)
    xml = set_slider(xml, memo["sweep"]["variable"], value)
    metrics = "".join(f"<metric>{m}</metric>" for m in memo["metrics"])
    exp = (
        f'<experiments>\n    <experiment name="{memo["experiment"]}" '
        f'repetitions="{memo["reps"]}" sequentialRunOrder="true" '
        f'runMetricsEveryStep="false" timeLimit="{memo["time_limit"]}">\n'
        f"      <setup>setup</setup>\n      <go>go</go>\n"
        f"      <metrics>{metrics}</metrics>\n    </experiment>\n  </experiments>\n  "
    )
    if "<experiments>" in xml:
        xml = re.sub(r"<experiments>.*?</experiments>", exp.strip(), xml, flags=re.S)
    else:
        xml = xml.replace("<turtleShapes>", exp + "<turtleShapes>")
    OUT_MODELS.mkdir(parents=True, exist_ok=True)
    tag = str(value).replace(".", "p")
    path = OUT_MODELS / f"{memo['id']}-{tag}.nlogox"
    path.write_text(xml, encoding="utf8")
    return path


def run_one(memo, model_path):
    cmd = [JAVA, "-Xmx2g", "-cp", "*",
           "org.nlogo.headless.Main",
           "--model", str(model_path),
           "--experiment", memo["experiment"], "--table", "-"]
    out = subprocess.run(cmd, cwd=CP, capture_output=True, text=True, timeout=3600)
    if out.returncode != 0:
        raise RuntimeError(f"{model_path.name}: {out.stderr[-800:]}")
    lines = out.stdout.splitlines()
    rows, header = [], None
    for line in lines:
        if not line.startswith('"'):
            continue
        cells = [c.strip('"') for c in line.split('","')]
        cells[0] = cells[0].lstrip('"')
        cells[-1] = cells[-1].rstrip('"')
        if header is None:
            if "[run number]" in cells:
                header = cells
            continue
        if len(cells) == len(header):
            rows.append(dict(zip(header, cells)))
    return rows, lines


def main():
    OUT_MODELS.mkdir(parents=True, exist_ok=True)
    OUT_RUNS.mkdir(parents=True, exist_ok=True)
    summary = {}
    for memo in MEMOS:
        print(f"\n=== {memo['id']}")
        results = {}
        csv_rows = []
        jobs = []
        with cf.ThreadPoolExecutor(max_workers=6) as pool:
            for value in memo["sweep"]["values"]:
                path = build_model(memo, value)
                jobs.append((value, path, pool.submit(run_one, memo, path)))
            for value, path, fut in jobs:
                try:
                    rows, raw_lines = fut.result()
                except Exception as exc:  # noqa: BLE001
                    print(f"  FAILED {value}: {exc}")
                    continue
                if not rows:
                    print(f"  no rows for {value}")
                    continue
                # last recorded step of each run = the settled state
                last = {}
                for r in rows:
                    last[r["[run number]"]] = r
                finals = list(last.values())
                metrics = {}
                for m in memo["metrics"]:
                    vals = [float(r[m]) for r in finals if r.get(m) not in (None, "")]
                    if not vals:
                        continue
                    metrics[m] = {
                        "mean": round(statistics.mean(vals), 4),
                        "sd": round(statistics.pstdev(vals), 4) if len(vals) > 1 else 0.0,
                        "min": round(min(vals), 4),
                        "max": round(max(vals), 4),
                        "n": len(vals),
                    }
                steps = [int(r["[step]"]) for r in finals]
                results[str(value)] = {
                    "value": value,
                    "runs": len(finals),
                    "steps_mean": round(statistics.mean(steps), 1),
                    "metrics": metrics,
                }
                line = " ".join(f"{k}={v['mean']}±{v['sd']}" for k, v in metrics.items())
                print(f"  {memo['sweep']['variable']}={value}: {line}")
                for line in raw_lines:
                    if line.startswith('"') and "[run number]" not in line and "Table version" not in line \
                            and "BehaviorSpace results" not in line and line.count('","') == len(memo["metrics"]) + 1:
                        csv_rows.append(f'"{value}",' + line)
        if csv_rows:
            header = f'"swept_{memo["sweep"]["variable"]}","[run number]","[step]",' + ",".join(f'"{m}"' for m in memo["metrics"])
            (OUT_RUNS / f"{memo['id']}.csv").write_text(header + "\n" + "\n".join(csv_rows) + "\n", encoding="utf8")
        payload = {
            "memo": memo["id"],
            "model": memo["model"],
            "experiment": memo["experiment"],
            "swept": memo["sweep"]["variable"],
            "fixed": memo["fixed"],
            "reps": memo["reps"],
            "time_limit": memo["time_limit"],
            "engine": "MemoSim 1.1.4 headless (NetLogo 7.1.0-alpha1)",
            "results": results,
        }
        (OUT_RUNS / f"{memo['id']}.json").write_text(json.dumps(payload, indent=1), encoding="utf8")
        summary[memo["id"]] = payload
    print("\ndone:", ", ".join(summary))


if __name__ == "__main__":
    main()
