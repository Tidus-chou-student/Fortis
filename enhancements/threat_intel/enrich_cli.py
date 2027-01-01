"""CLI wrapper to enrich Fortis chat output with structured IOCs.

Usage:
    python -m enhancements.threat_intel.enrich_cli \
        --input docs/evidence/before_fortis_answer.json \
        --out docs/evidence/enriched_answer.json

    # or read raw text
    python -m enhancements.threat_intel.enrich_cli \
        --input docs/evidence/incident_note_sample.txt \
        --out docs/evidence/after_iocs_2.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from enhancements.threat_intel.ioc_extractor import extract_iocs


def load_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return raw
    if isinstance(data, dict):
        for key in ("reply", "answer", "content", "response"):
            if isinstance(data.get(key), str):
                return data[key]
    return raw


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Enrich Fortis output with IOCs")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)

    text = load_text(args.input)
    iocs = extract_iocs(text)
    payload = {"iocs": iocs}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())