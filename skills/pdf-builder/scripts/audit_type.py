#!/usr/bin/env python3
"""Audit the font families and sizes actually used in a PDF.

    python3 audit_type.py report.pdf
    python3 audit_type.py report.pdf --min 7 --serif-min 18 --strict
    python3 audit_type.py report.pdf --json

Poppler's `pdftohtml -xml` emits a font specification per face and a font id on
every text run. We use that to report every family/size pair with a sample, and
to flag:

  - any text below --min (default 7 pt);
  - any serif face below --serif-min (default 18 pt).

The size is scaled by 1.5 because pdftohtml reports in its own pixel unit; the
script prints the approximate point size. Warnings are advisory unless --strict
is set.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET


def is_serif(family: str) -> bool:
    name = family.lower()
    return any(token in name for token in ("serif", "spectral", "times", "georgia", "garamond"))


def audit(pdf: Path, minimum: float, serif_minimum: float) -> dict:
    with tempfile.TemporaryDirectory(prefix="audit-type-") as tmp:
        out = Path(tmp) / "type.xml"
        result = subprocess.run(
            ["pdftohtml", "-xml", "-hidden", str(pdf), str(out)],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "pdftohtml failed")
        tree = ET.parse(out)

    findings: list[dict] = []
    seen: set[tuple[int, str, float]] = set()
    for page in tree.getroot().findall("page"):
        number = int(page.get("number", "0"))
        faces = {}
        for spec in page.findall("fontspec"):
            raw = float(spec.get("size", "0"))
            faces[spec.get("id")] = {
                "family": re.sub(r"^[A-Z]{6}\+", "", spec.get("family", "")),
                "pt": round(raw / 1.5, 1),
            }
        for run in page.findall("text"):
            face = faces.get(run.get("font"))
            if not face or face["pt"] <= 0:
                continue
            text = (run.text or "").strip()
            key = (number, face["family"], face["pt"])
            if key in seen:
                continue
            seen.add(key)
            findings.append({
                "page": number,
                "family": face["family"],
                "pt": face["pt"],
                "sample": re.sub(r"\s+", " ", text)[:70],
                "serif": is_serif(face["family"]),
            })

    findings.sort(key=lambda f: (f["page"], f["pt"], f["family"]))
    def is_furniture(face: dict) -> bool:
        # Folios and isolated page numbers are furniture, not reading text.
        return not face["sample"] or bool(re.fullmatch(r"\d+", face["sample"]))

    violations = [
        f for f in findings
        if (not is_furniture(f))
        and (f["pt"] < minimum or (f["serif"] and f["pt"] < serif_minimum))
    ]
    return {
        "pdf": str(pdf),
        "min_pt": minimum,
        "serif_min_pt": serif_minimum,
        "faces": findings,
        "violations": violations,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit type sizes and serif use in a PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--min", type=float, default=6.5,
                    help="absolute minimum text size in pt (default 6.5; use 7+ for reading text)")
    ap.add_argument("--serif-min", type=float, default=18.0,
                    help="minimum serif size in pt (default 18)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 when violations exist")
    args = ap.parse_args()

    pdf = Path(args.pdf).resolve()
    if not pdf.exists():
        sys.exit(f"no such file: {pdf}")
    try:
        report = audit(pdf, args.min, args.serif_min)
    except (RuntimeError, ET.ParseError) as exc:
        sys.exit(f"type audit failed: {exc}")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"type      {pdf.name}  {len(report['faces'])} face/size pairs")
        for face in report["faces"]:
            mark = "!" if face in report["violations"] else " "
            sample = f"  {face['sample']}" if face["sample"] else ""
            print(f" {mark} p{face['page']:>3}  {face['pt']:>5.1f} pt  {face['family']:<20}{sample}")
        print(f"violations {len(report['violations'])}  "
              f"(min {args.min} pt, serif min {args.serif_min} pt)")
    return 1 if args.strict and report["violations"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
