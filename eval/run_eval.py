"""Run Fortis evaluation against a JSONL QA dataset.

Usage:
    python -m eval.run_eval \
        --dataset eval/datasets/security_qa.jsonl \
        --base-url http://127.0.0.1:8757 \
        --engagement-id <your_engagement_id> \
        --out eval/results/baseline_general.csv

    python -m eval.run_eval \
        --dataset eval/datasets/gl20_qa.jsonl \
        --base-url http://127.0.0.1:8757 \
        --engagement-id <your_engagement_id> \
        --out eval/results/baseline_gl20.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import httpx

from eval.metrics import (
    citation_present,
    looks_like_hallucination,
    point_coverage,
    summarize,
)


def load_dataset(path: Path) -> list[dict]:
    items = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            items.append(json.loads(line))
    return items


def list_engagements(base_url: str, timeout: float = 30.0) -> list[dict]:
    """Fetch engagements from Fortis /engagements."""
    url = f"{base_url.rstrip('/')}/engagements"
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                for key in ("engagements", "items", "data"):
                    if isinstance(data.get(key), list):
                        return data[key]
    except Exception:  # noqa: BLE001
        pass
    return []


def resolve_engagement_id(base_url: str, explicit_id: str | None) -> str:
    if explicit_id:
        return explicit_id
    engagements = list_engagements(base_url)
    if engagements:
        first = engagements[0]
        for key in ("id", "engagement_id", "engagementId"):
            if isinstance(first.get(key), str):
                print(f"Using engagement id from API: {first[key]}")
                return first[key]
    raise SystemExit(
        "No engagement id provided and could not discover one via API. "
        "Create an engagement in Fortis UI and pass --engagement-id."
    )


def ask_fortis(
    base_url: str,
    question: str,
    engagement_id: str,
    timeout: float = 240.0,
) -> tuple[str, float]:
    """Send a chat request to Fortis /chat and return (reply, latency)."""
    url = f"{base_url.rstrip('/')}/chat"
    payload = {
        "engagement_id": engagement_id,
        "message": question,
    }
    start = time.perf_counter()
    with httpx.Client(timeout=timeout) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    latency = time.perf_counter() - start

    if isinstance(data, dict):
        for key in ("reply", "answer", "content", "response"):
            if isinstance(data.get(key), str):
                return data[key], latency
    return json.dumps(data, ensure_ascii=False), latency


def evaluate(
    dataset_path: Path,
    base_url: str,
    engagement_id: str,
    out_path: Path,
) -> dict:
    items = load_dataset(dataset_path)
    records = []

    for item in items:
        question = item["question"]
        try:
            answer, latency = ask_fortis(base_url, question, engagement_id)
            coverage = point_coverage(answer, item.get("expected_points", []))
            citation = citation_present(answer)
            hallu = looks_like_hallucination(answer)
            error = ""
        except Exception as exc:  # noqa: BLE001
            answer = ""
            latency = 0.0
            coverage = 0.0
            citation = False
            hallu = True
            error = str(exc)

        record = {
            "id": item.get("id", ""),
            "question": question,
            "difficulty": item.get("difficulty", ""),
            "source": item.get("source", ""),
            "answer": answer,
            "latency": latency,
            "coverage": coverage,
            "citation": citation,
            "hallucination_flag": hallu,
            "error": error,
        }
        records.append(record)
        print(
            f"[{record['id']}] coverage={coverage:.2f} "
            f"citation={citation} latency={latency:.2f}s "
            f"error={error or '-'}"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    summary = summarize(records)
    summary_path = out_path.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\nSummary:")
    print(json.dumps(summary, indent=2))
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate Fortis on security QA dataset")
    parser.add_argument(
        "--dataset",
        type=Path,
        required=True,
        help="Path to JSONL dataset",
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8757",
        help="Fortis server base URL",
    )
    parser.add_argument(
        "--engagement-id",
        default=None,
        help="Fortis engagement id (if omitted, tries API discovery)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="Output CSV path",
    )
    args = parser.parse_args(argv)

    if not args.dataset.exists():
        print(f"Dataset not found: {args.dataset}", file=sys.stderr)
        return 2

    engagement_id = resolve_engagement_id(args.base_url, args.engagement_id)
    evaluate(args.dataset, args.base_url, engagement_id, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())