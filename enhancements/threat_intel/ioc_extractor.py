"""IOC (Indicator of Compromise) extractor for Fortis COMP3010 CW2.

Extracts common indicators from unstructured text: IPv4 addresses, domains,
URLs, MD5/SHA1/SHA256 hashes, CVE IDs, and email addresses.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Iterable

IPV4_RE = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}"
    r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\b"
)
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"(?:com|net|org|io|gov|edu|info|biz|co|uk|hk|cn|ru|de|fr|jp|au|ca|us)\b",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
MD5_RE = re.compile(r"\b[a-fA-F0-9]{32}\b")
SHA1_RE = re.compile(r"\b[a-fA-F0-9]{40}\b")
SHA256_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")
CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def _dedupe(items: Iterable[str]) -> list[str]:
    seen = set()
    out = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def extract_iocs(text: str) -> dict[str, list[str]]:
    urls = _dedupe(URL_RE.findall(text))
    emails = _dedupe(EMAIL_RE.findall(text))
    domains = _dedupe(DOMAIN_RE.findall(text))
    ips = _dedupe(IPV4_RE.findall(text))
    md5 = _dedupe(MD5_RE.findall(text))
    sha1 = _dedupe(SHA1_RE.findall(text))
    sha256 = _dedupe(SHA256_RE.findall(text))
    cves = _dedupe(CVE_RE.findall(text))

    domain_set = {d.lower() for d in domains}
    for url in urls:
        for d in DOMAIN_RE.findall(url):
            domain_set.discard(d.lower())

    return {
        "ipv4": sorted(ips),
        "domains": sorted(domain_set),
        "urls": sorted(urls),
        "emails": sorted(emails),
        "md5": sorted(md5),
        "sha1": sorted(sha1),
        "sha256": sorted(sha256),
        "cve": sorted(cves),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract IOCs from text")
    parser.add_argument("path", type=Path, nargs="?", help="Text file (default: stdin)")
    args = parser.parse_args(argv)

    if args.path:
        text = args.path.read_text(encoding="utf-8", errors="ignore")
    else:
        import sys
        text = sys.stdin.read()

    print(json.dumps(extract_iocs(text), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())