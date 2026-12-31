"""Evaluation metrics for Fortis COMP3010 CW2."""
from __future__ import annotations

import re
from typing import Iterable


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def point_coverage(answer: str, expected_points: Iterable[str]) -> float:
    """Fraction of expected points whose key tokens appear in the answer."""
    answer_norm = normalize(answer)
    points = list(expected_points)
    if not points:
        return 0.0

    matched = 0
    for point in points:
        point_norm = normalize(point)
        tokens = [t for t in re.split(r"[^a-z0-9]+", point_norm) if len(t) > 2]
        if not tokens:
            if point_norm in answer_norm:
                matched += 1
            continue
        hit = sum(1 for t in tokens if t in answer_norm)
        threshold = max(1, (len(tokens) + 1) // 2)
        if hit >= threshold:
            matched += 1
    return matched / len(points)


def citation_present(answer: str) -> bool:
    text = normalize(answer)

    patterns = [
        r"\.pdf\s*[—\-]?\s*(chunk|page|section)",
        r"section\s+\d+(\.\d+)*",
        r"(gl20|craf).{0,60}(section|§|page|clause|paragraph|chunk)",
        r"\[(nist|owasp|cis|mitre|gl20|craf)",
        r"(according to|under|per|as per|referenc(e|ing)).{0,60}(nist|owasp|cis|mitre|pci|iso|hipaa|gdpr|gl20|craf)",
        r"(nist|owasp|cis|mitre|pci|iso|hipaa|gdpr|gl20|craf).{0,60}(document|guideline|framework|standard|control|requirement|top 10)",
        r"pci\s*dss\s*req\s*\d+(\.\d+)*",
        r"mitre\s*att(?:&|a)?ck\s*(t|ta)\d{4}",
        r"iso\s*/?\s*iec\s*27001|iso\s*27001",
        r"nist[\s_]*sp[\s_]*800-\d+(\s*rev\.?\s*\d+)?[\s,]*[a-z]{2}-\d+",
        r"nist[\s_]*800-\d+[\s,]*[a-z]{2}-\d+",
        r"cis\s*controls?\s*(v?\d+(\.\d+)?)?\s*cis-\d+",
        r"hipaa\s*\d+(\.\d+)*(\([a-z]\))*",
        r"gdpr\s*\(?art\.?\s*\d+",
        r"cwe-\d+",
        r"owasp\s*top\s*10.{0,30}a\d{2}(:\d{4})?",
        r"a\d{2}:\d{4}",
    ]
    if not any(re.search(p, text) for p in patterns):
        return False

    negative = [
        "couldn't find", "could not find", "not aware",
        "not familiar", "unclear", "no information",
    ]
    return not any(n in text for n in negative)


def looks_like_hallucination(answer: str) -> bool:
    """Rough flag for obviously ungrounded/placeholder answers."""
    text = normalize(answer)
    bad_markers = [
        "stub response", "placeholder", "i don't know", "cannot access",
        "as an ai", "no model loaded",
    ]
    return any(m in text for m in bad_markers)


def summarize(records: list[dict]) -> dict:
    """Aggregate metrics over evaluation records."""
    if not records:
        return {
            "count": 0,
            "mean_coverage": 0.0,
            "citation_rate": 0.0,
            "flagged_hallucination_rate": 0.0,
            "median_latency": 0.0,
            "p95_latency": 0.0,
        }

    coverages = [r["coverage"] for r in records]
    citations = [1 if r["citation"] else 0 for r in records]
    hallucinations = [1 if r["hallucination_flag"] else 0 for r in records]
    latencies = sorted(r["latency"] for r in records)

    def percentile(values: list[float], p: float) -> float:
        if not values:
            return 0.0
        idx = min(len(values) - 1, max(0, int(round((p / 100) * (len(values) - 1)))))
        return values[idx]

    return {
        "count": len(records),
        "mean_coverage": sum(coverages) / len(coverages),
        "citation_rate": sum(citations) / len(citations),
        "flagged_hallucination_rate": sum(hallucinations) / len(hallucinations),
        "median_latency": percentile(latencies, 50),
        "p95_latency": percentile(latencies, 95),
    }