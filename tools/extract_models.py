#!/usr/bin/env python3
"""Extract a real, public library dataset from the MemoSim model folder.

Reads every .nlogox under ~/Documents/MemoSim Models, pulls the title, the
markdown Info tab, sliders, procedures and experiments, and writes
data/models.json plus copies the model files into build/library/files/.
"""
import html
import json
import os
import re
import shutil
import unicodedata
from pathlib import Path

SRC = Path.home() / "Documents" / "MemoSim Models"
SITE = Path(__file__).resolve().parent.parent
OUT_DATA = SITE / "data" / "models.json"
OUT_FILES = SITE / "build" / "library" / "files"

SECTORS = {
    "Health-and-Life-Sciences-fbb0ae": ("Health and life sciences", "health"),
    "Natural-and-Environmental-Sciences-d835aa": ("Natural and environmental sciences", "environment"),
    "Social-Sciences-0d4d80": ("Social sciences", "social"),
    "Economics-and-Finance-e0673f": ("Economics and finance", "economics"),
    "Business-and-Operations-d0df1e": ("Business and operations", "business"),
    "Digital-Systems-69a9cd": ("Digital systems", "digital"),
    "Engineering-and-Infrastructure-0e0905": ("Engineering and infrastructure", "engineering"),
    "Government-and-Public-Policy-e16018": ("Government and public policy", "policy"),
}

DEMO = {"001 Species Competition", "New Style"}


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return re.sub(r"-[0-9a-f]{12}$", "", text)


def md_to_html(md):
    """Tiny markdown renderer for the Info tabs: headings, lists, bold, code."""
    out, in_list, para = [], False, []

    def inline(s):
        s = (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
        return s

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush()
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            flush()
            if in_list:
                out.append("</ul>")
                in_list = False
            level = min(len(m.group(1)) + 1, 5)
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            continue
        m = re.match(r"^[-*]\s+(.*)$", line)
        if m:
            flush()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(m.group(1))}</li>")
            continue
        para.append(line.strip())
    flush()
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def first_sentence(text):
    text = re.sub(r"[*`#]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+", text)
    s = parts[0] if parts else text
    return s


META_LINE = re.compile(r"^\s*(?:>\s*)?\**\s*(?:category|status|field|type)\s*:.*$", re.I)


def clean_summary(text):
    """Strip the metadata banner some Info tabs start with, keep the first real sentence."""
    lines = []
    for line in text.splitlines():
        if META_LINE.match(line):
            continue
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"^\s*>\s*", "", text, flags=re.M)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"^[\s*>·—-]+", "", text)
    return text.strip()


def info_sections(md):
    """Split the Info markdown into {heading: [lines]}."""
    sections, current = {}, "_intro"
    for raw in md.splitlines():
        m = re.match(r"^##\s+(.*)$", raw)
        if m:
            current = m.group(1).strip()
            sections[current] = []
        else:
            sections.setdefault(current, []).append(raw)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def main():
    models = []
    for path in sorted(SRC.rglob("*.nlogox")):
        rel = path.relative_to(SRC)
        if len(rel.parts) == 1:          # root-level demo files, not library models
            continue
        folder = rel.parts[0]
        if folder in DEMO:
            continue
        sector, key = SECTORS.get(folder, ("Uncategorised", "other"))
        xml = path.read_text(encoding="utf8", errors="replace")
        title = path.stem
        title = re.sub(r"-[0-9a-f]{12}$", "", title)
        title = title.replace("-", " ").strip()
        m = re.search(r"<code><!\[CDATA\[(.*?)\]\]></code>", xml, re.S)
        code = m.group(1) if m else ""
        m = re.search(r"<info><!\[CDATA\[(.*?)\]\]></info>", xml, re.S)
        if not m:                      # some builds store the Info tab as plain text
            m = re.search(r"<info>(.*?)</info>", xml, re.S)
        md = html.unescape(m.group(1)) if m else ""
        md = re.sub(r"^\s*#\s+.*$", "", md, count=1, flags=re.M).strip()
        secs = info_sections(md)
        overview = secs.get("Overview", "")
        candidate = ""
        for key in ("Overview", "What it does", "Purpose", "The question", "Mechanism", "_intro"):
            body = clean_summary(secs.get(key, ""))
            body = re.sub(r"^\d+\.\s", "", body)
            if len(body.split()) >= 8 and not body.lower().startswith(("the model simulates", "this model")):
                candidate = body
                break
        if not candidate:
            for key, body in secs.items():
                body = clean_summary(body)
                if len(body.split()) >= 8:
                    candidate = body
                    break
        question = first_sentence(candidate) if candidate else ""
        question = re.sub(r"\s+\d+\.\s*$", "", question).strip()
        if question.endswith(":"):
            question = question[:-1] + "."
        sliders = re.findall(r'<slider[^>]*variable="([^"]+)"', xml)
        experiments = re.findall(r'<experiment name="([^"]+)"', xml)
        procs = re.findall(r"^to(?:-report)? ([a-z0-9?!-]+)", code, re.M)
        reporters = re.findall(r"^to-report ([a-z0-9?!-]+)", code, re.M)
        words = len(re.findall(r"\w+", md))
        slug = slugify(title)
        # documentation score, same spirit as the Atlas: question + mechanism + controls + metrics
        score = 0
        score += 1 if "Overview" in secs or overview else 0
        score += 1 if "Mechanism" in secs else 0
        score += 1 if "Controls" in secs else 0
        score += 1 if ("Monitors" in " ".join(secs) or "Plots" in " ".join(secs)) else 0
        score += 1 if words > 150 else 0
        score += 1 if sliders else 0
        score += 1 if experiments else 0
        models.append({
            "slug": slug,
            "title": title,
            "sector": sector,
            "sector_key": key,
            "source_folder": folder,
            "file": path.name,
            "size": path.stat().st_size,
            "question": question,
            "info_html": md_to_html(md),
            "overview": md_to_html(overview),
            "mechanism": md_to_html(secs.get("Mechanism", "")),
            "controls_html": md_to_html(secs.get("Controls", "")),
            "metrics_html": md_to_html(secs.get("Monitors and Plots", secs.get("Monitors", ""))),
            "sliders": sliders,
            "experiments": experiments,
            "reporters": reporters,
            "procedures": procs,
            "doc_words": words,
            "doc_score": score,
        })

    OUT_DATA.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILES.mkdir(parents=True, exist_ok=True)
    for m in models:
        src = next(SRC.rglob(m["file"]))
        shutil.copy2(src, OUT_FILES / f"{m['slug']}.nlogox")
    OUT_DATA.write_text(json.dumps(models, indent=1, ensure_ascii=False), encoding="utf8")

    by_sector = {}
    for m in models:
        by_sector[m["sector"]] = by_sector.get(m["sector"], 0) + 1
    print(f"{len(models)} models -> {OUT_DATA}")
    for k, v in sorted(by_sector.items(), key=lambda kv: -kv[1]):
        print(f"  {v:3d}  {k}")
    print("  experiments defined:", sum(1 for m in models if m["experiments"]))
    print("  mean doc score:", round(sum(m["doc_score"] for m in models) / len(models), 2))
    print("  total library size:", round(sum(m["size"] for m in models) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
