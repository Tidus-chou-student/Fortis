"""Summarize Fortis evaluation CSV files into Markdown tables."""
from __future__ import annotations

import argparse
import csv
import statistics
from pathlib import Path


def load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    values = sorted(values)
    idx = min(len(values) - 1, max(0, int(round((p / 100) * (len(values) - 1)))))
    return values[idx]


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    if n == 0:
        return {
            "count": 0,
            "mean_coverage": 0.0,
            "citation_rate": 0.0,
            "hallucination_rate": 0.0,
            "error_rate": 0.0,
            "median_latency": 0.0,
            "p95_latency": 0.0,
        }

    coverages = [float(r["coverage"]) for r in rows]
    citations = [1 if str(r["citation"]).lower() == "true" else 0 for r in rows]
    hallucinations = [1 if str(r["hallucination_flag"]).lower() == "true" else 0 for r in rows]
    errors = [1 if (r.get("error") or "").strip() else 0 for r in rows]
    latencies = [float(r["latency"]) for r in rows]

    return {
        "count": n,
        "mean_coverage": sum(coverages) / n,
        "citation_rate": sum(citations) / n,
        "hallucination_rate": sum(hallucinations) / n,
        "error_rate": sum(errors) / n,
        "median_latency": statistics.median(latencies),
        "p95_latency": percentile(latencies, 95),
    }


def group_by_difficulty(rows: list[dict]) -> dict[str, dict]:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        diff = (r.get("difficulty") or "unknown").strip().lower()
        groups.setdefault(diff, []).append(r)
    return {k: summarize(v) for k, v in sorted(groups.items())}


def low_coverage(rows: list[dict], threshold: float = 0.5) -> list[dict]:
    return sorted(
        [r for r in rows if float(r["coverage"]) < threshold],
        key=lambda r: float(r["coverage"]),
    )


def high_latency(rows: list[dict], threshold: float = 120.0) -> list[dict]:
    return sorted(
        [r for r in rows if float(r["latency"]) > threshold],
        key=lambda r: float(r["latency"]),
        reverse=True,
    )


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def render_report(name: str, rows: list[dict]) -> str:
    s = summarize(rows)
    out = [f"## {name}", ""]
    out.append(md_table(
        ["Metric", "Value"],
        [
            ["Count", str(s["count"])],
            ["Mean coverage", f"{s['mean_coverage']:.2f}"],
            ["Citation rate", f"{s['citation_rate']:.2f}"],
            ["Hallucination flag rate", f"{s['hallucination_rate']:.2f}"],
            ["Error rate", f"{s['error_rate']:.2f}"],
            ["Median latency (s)", f"{s['median_latency']:.1f}"],
            ["P95 latency (s)", f"{s['p95_latency']:.1f}"],
        ],
    ))
    out.append("")

    diff = group_by_difficulty(rows)
    if diff:
        out.append("### Coverage by difficulty")
        out.append("")
        out.append(md_table(
            ["Difficulty", "Count", "Mean coverage", "Median latency (s)"],
            [
                [k, str(v["count"]), f"{v['mean_coverage']:.2f}", f"{v['median_latency']:.1f}"]
                for k, v in diff.items()
            ],
        ))
        out.append("")

    lows = low_coverage(rows, 0.5)
    if lows:
        out.append("### Low-coverage cases (< 0.5)")
        out.append("")
        out.append(md_table(
            ["ID", "Difficulty", "Coverage", "Latency (s)", "Error"],
            [
                [r["id"], r.get("difficulty", ""), f"{float(r['coverage']):.2f}",
                 f"{float(r['latency']):.1f}", (r.get("error") or "-")[:40]]
                for r in lows[:15]
            ],
        ))
        out.append("")

    highs = high_latency(rows, 120.0)
    if highs:
        out.append("### High-latency cases (> 120 s)")
        out.append("")
        out.append(md_table(
            ["ID", "Coverage", "Latency (s)"],
            [
                [r["id"], f"{float(r['coverage']):.2f}", f"{float(r['latency']):.1f}"]
                for r in highs[:15]
            ],
        ))
        out.append("")

    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize Fortis evaluation CSVs")
    parser.add_argument("--csv", nargs="+", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=Path("docs/validation_tables.md"))
    args = parser.parse_args(argv)

    sections = []
    for path in args.csv:
        if not path.exists():
            print(f"Missing: {path}")
            continue
        rows = load_csv(path)
        sections.append(render_report(path.stem, rows))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n\n".join(sections), encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())