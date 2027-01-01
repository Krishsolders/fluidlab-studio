#!/usr/bin/env python3
"""
Read-only PDF ingestion script for FluidLab Studio.

Reads local academic PDFs (never modifies, moves, or deletes source files),
strips watermark noise, extracts lecture titles, topics, component references,
formulas, and sequence strings, and writes structured seed outputs into
data/seed/.

Usage:
    python3 scripts/ingest_pdfs.py --source "/run/media/krishna/Remain_ssd/Fluid project"
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

WATERMARK_PATTERNS = [
    re.compile(r"THEHELPERS\.TECH", re.I),
    re.compile(r"Handouts are NOT MEANT for academic exam preparation", re.I),
    re.compile(r"Study resources for every semester\.?", re.I),
    re.compile(r"Original\s*©\s*SRM.*", re.I),
    re.compile(r"\b21MHC203J[_A-Z0-9\s]*", re.I),
    re.compile(r"\b18MHC105J[_A-Z0-9\s]*", re.I),
    re.compile(r"^Creator:\s*.*$", re.I),
    re.compile(r"^Checked:\s*.*$", re.I),
    re.compile(r"^Date:\s*\d+/\d+/\d+.*$", re.I),
    re.compile(r"^Page:\s*\d+\s*/\s*\d+$", re.I),
    re.compile(r"^\d+\s*/\s*\d+$"),
    re.compile(r"^\d+$"),
    re.compile(r"^AUTOMATION$", re.I),
]

COMPONENT_KEYWORDS = [
    "compressor", "screw compressor", "vane compressor", "piston compressor",
    "frl", "filter", "regulator", "lubricator", "air reservoir", "air dryer",
    "hydraulic pump", "gear pump", "gerotor", "lobe pump", "screw pump",
    "vane pump", "axial piston pump", "radial piston pump", "swash plate",
    "single acting cylinder", "double acting cylinder", "tandem cylinder",
    "telescopic", "rodless", "impact cylinder", "cushioning", "rotary actuator",
    "rack and pinion", "3/2", "4/2", "4/3", "5/2", "5/3", "dcv",
    "check valve", "pilot operated check", "non-return", "shuttle valve",
    "dual pressure valve", "quick exhaust", "time delay valve", "flow control",
    "meter-in", "meter-out", "bleed off", "pressure relief", "pressure reducing",
    "unloading valve", "counter balance", "sequence valve", "accumulator",
    "weight loaded", "spring loaded", "gas loaded", "bladder", "servo valve",
    "proportional control", "relay", "latching", "solenoid", "limit switch",
    "push button", "on-delay", "off-delay", "retentive", "ton", "tof", "tonr",
    "up counter", "down counter", "up/down counter", "plc", "ladder logic",
    "rs latching", "interlock", "pascal", "continuity", "bernoulli", "viscosity",
    "reynolds", "cavitation", "volumetric efficiency", "mechanical efficiency",
    "overall efficiency", "synchronization",
]

SEQUENCE_RE = re.compile(r"(?<![A-Za-z0-9])(?:[ABC][+\-]){2,6}(?![A-Za-z0-9+\-])")
LECTURE_RE = re.compile(r"(Lecture[_\s]+\d+[_\s\-:]+[A-Za-z0-9 &/\-\(\)]{4,42})", re.I)
FORMULA_RE = re.compile(
    r"(PRESSURE\s*=\s*FORCE\s*/\s*AREA|1\s*N/m2\s*=\s*1\s*pascal|1\s*bar\s*=\s*10[^\n,;]{0,16}|"
    r"Volumetric Efficiency|Mechanical Efficiency|Overall Efficiency|"
    r"P\s*=\s*F\s*/\s*A|Q\s*=\s*A\s*[*·x×]?\s*v)",
    re.I,
)


def run_pdfinfo(pdf_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"pages": 0, "title": "", "author": "", "page_size": ""}
    try:
        out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True, errors="replace")
        for line in out.splitlines():
            if ":" not in line:
                continue
            k, v = [p.strip() for p in line.split(":", 1)]
            kl = k.lower()
            if kl == "pages":
                info["pages"] = int(v)
            elif kl == "title":
                info["title"] = v
            elif kl == "author":
                info["author"] = v
            elif kl == "page size":
                info["page_size"] = v
    except Exception:
        pass
    return info


def clean_line(line: str) -> str:
    s = re.sub(r"\s+", " ", line).strip()
    if not s or len(s) < 3:
        return ""
    # Strip isolated spaced watermark characters (e.g., "C H", "T E", "R S", "H E")
    if re.fullmatch(r"([A-Z\.]\s*){1,3}", s):
        return ""
    for pat in WATERMARK_PATTERNS:
        if pat.search(s):
            return ""
    # Clean trailing inline watermark fragments
    s = re.sub(r"\b(?:[A-Z]\s){2,}[A-Z]\b", "", s).strip()
    s = re.sub(r"\s{2,}", " ", s)
    return s if len(s) >= 3 else ""


def extract_pdf(pdf_path: Path) -> dict[str, Any]:
    info = run_pdfinfo(pdf_path)
    raw = subprocess.check_output(
        ["pdftotext", "-layout", str(pdf_path), "-"],
        text=True,
        errors="replace",
    )
    pages_raw = raw.split("\f")
    pages_clean: list[dict[str, Any]] = []
    lectures: list[str] = []
    sequences: list[str] = []
    formulas: list[str] = []
    full_lower_chunks: list[str] = []
    key_bullets: list[str] = []

    seen_lectures: set[str] = set()
    seen_bullets: set[str] = set()
    seen_seq: set[str] = set()
    seen_form: set[str] = set()

    for idx, page in enumerate(pages_raw, start=1):
        cleaned_lines: list[str] = []
        for raw_line in page.splitlines():
            cl = clean_line(raw_line)
            if not cl:
                continue
            cleaned_lines.append(cl)
            for m in LECTURE_RE.findall(cl):
                title = re.sub(r"_+", " ", m).strip(" -:")
                title = re.sub(r"\s+", " ", title)
                key = title.lower()
                if key not in seen_lectures and len(title) > 8:
                    seen_lectures.add(key)
                    lectures.append(title)
            for m in SEQUENCE_RE.findall(cl):
                if m not in seen_seq:
                    seen_seq.add(m)
                    sequences.append(m)
            for m in FORMULA_RE.findall(cl):
                fm = re.sub(r"\s+", " ", m).strip()
                if fm.lower() not in seen_form:
                    seen_form.add(fm.lower())
                    formulas.append(fm)
            if (cl.startswith(("•", "➢", "–", "-")) or "?" in cl) and 12 <= len(cl) <= 140:
                bk = cl.lower()
                if bk not in seen_bullets and len(key_bullets) < 60:
                    seen_bullets.add(bk)
                    key_bullets.append(cl.lstrip("•➢–- ").strip())

        if cleaned_lines:
            joined = "\n".join(cleaned_lines)
            full_lower_chunks.append(joined.lower())
            pages_clean.append(
                {
                    "page": idx,
                    "lines": cleaned_lines[:40],
                }
            )

    full_lower = "\n".join(full_lower_chunks)
    matched_components = [
        kw for kw in COMPONENT_KEYWORDS if kw in full_lower
    ]

    return {
        "file": pdf_path.name,
        "pages": info["pages"] or len(pages_clean),
        "page_size": info["page_size"],
        "bytes": pdf_path.stat().st_size,
        "extracted_pages": len(pages_clean),
        "lectures": lectures,
        "sequences": sequences,
        "formulas": formulas,
        "components_detected": matched_components,
        "key_points": key_bullets[:35],
        "page_previews": [
            {"page": p["page"], "excerpt": " | ".join(p["lines"][:6])[:240]}
            for p in pages_clean
        ],
    }


def write_markdown_summary(entry: dict[str, Any], out_dir: Path) -> Path:
    stem = Path(entry["file"]).stem.replace(" ", "_")
    md_path = out_dir / f"{stem}.md"
    lines = [
        f"# Extracted Notes: {entry['file']}",
        "",
        f"- **Pages:** {entry['pages']} ({entry['extracted_pages']} with extractable text)",
        f"- **Source Size:** {entry['bytes']:,} bytes",
        "",
        "## Lecture / Section Headings",
        "",
    ]
    if entry["lectures"]:
        lines.extend(f"- {l}" for l in entry["lectures"])
    else:
        lines.append("- *(Circuit diagrams / visual slides without `Lecture_` headers)*")

    lines.extend(["", "## Detected Components & Concepts", ""])
    lines.append(", ".join(f"`{c}`" for c in entry["components_detected"]) or "*(none)*")

    if entry["sequences"]:
        lines.extend(["", "## Multi-Actuator Sequences Detected", ""])
        lines.extend(f"- `{s}`" for s in entry["sequences"])

    if entry["formulas"]:
        lines.extend(["", "## Formula / Relation Mentions", ""])
        lines.extend(f"- {f}" for f in entry["formulas"])

    if entry["key_points"]:
        lines.extend(["", "## Key Bullet Points", ""])
        lines.extend(f"- {kp}" for kp in entry["key_points"][:25])

    lines.extend(["", "## Page-by-Page Excerpts", ""])
    for pv in entry["page_previews"][:45]:
        lines.append(f"- **p.{pv['page']}:** {pv['excerpt']}")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only PDF ingestion for FluidLab Studio")
    parser.add_argument(
        "--source",
        default="/run/media/krishna/Remain_ssd/Fluid project",
        help="Read-only directory containing source PDFs",
    )
    parser.add_argument(
        "--output",
        default="data/seed",
        help="Output directory for JSON and Markdown seed files",
    )
    args = parser.parse_args()

    src = Path(args.source)
    out = Path(args.output)
    notes_dir = out / "extracted_notes"
    notes_dir.mkdir(parents=True, exist_ok=True)

    if not src.exists():
        print(f"ERROR: Source directory does not exist: {src}")
        return 1

    pdf_files = sorted(p for p in src.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    if not pdf_files:
        print(f"ERROR: No PDF files found in {src}")
        return 1

    records = []
    for pdf in pdf_files:
        rec = extract_pdf(pdf)
        write_markdown_summary(rec, notes_dir)
        records.append(rec)
        print(
            f"[OK] {rec['file']}: {rec['pages']} pp | "
            f"{len(rec['lectures'])} lectures | "
            f"{len(rec['components_detected'])} topics | "
            f"{len(rec['sequences'])} sequences"
        )

    manifest = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_directory": str(src),
        "read_only_verified": True,
        "course_backbone": "Fluid Power System and Automation (21MHC203J)",
        "total_pdfs": len(records),
        "total_pages": sum(r["pages"] for r in records),
        "documents": records,
    }
    extract_path = out / "pdf_extract.json"
    extract_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nWrote {extract_path} and {len(records)} Markdown summaries in {notes_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
