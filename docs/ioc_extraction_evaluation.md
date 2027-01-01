# IOC Extraction Evaluation (Before vs After)

## 1. Purpose
Demonstrate the measurable value of the IOC extractor added. The comparison shows how unstructured Fortis output or raw incident text is converted into structured, actionable indicators.

## 2. Input sources
- Raw incident note: `docs/evidence/incident_note_sample.txt`
- Fortis reply: `docs/evidence/before_fortis_answer.json` (contains a `reply` field)
- Outputs:
  - `docs/evidence/after_iocs.json` — direct `ioc_extractor.py` output on the raw incident note
  - `docs/evidence/after_iocs_2.json` — `enrich_cli.py` wrapper output on the raw incident note
  - `docs/evidence/enriched_answer.json` — `enrich_cli.py` wrapper output on the Fortis reply

Note: `after_iocs.json` is the direct extractor output; `after_iocs_2.json` is the wrapper output for the same raw note.
Both produce equivalent structured IOCs and confirm reproducibility across invocation paths.

## 3. Before: Fortis original reply
- Output: `docs/evidence/before_fortis_answer.json`
- IOC appear only as prose inside the reply.
- Observed gaps:
  - IP `198.51.100.23`, domain `evil-c2.net` and SHA256 are mentioned but not categorised.
  - URL is only partially referenced (`stage2.bin`), not as a full structured URL.
  - `CVE-2024-12345` and `analyst@evil-c2.net` are not mentioned in the reply at all.

## 4. After: Fortis reply + IOC extractor
- Output: `docs/evidence/enriched_answer.json`
- Structured categories produced from the reply:
  - `ipv4`: `198.51.100.23`
  - `domains`: `evil-c2.net`
  - `sha256`: `9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08`
- Missing categories: `urls`, `emails`, `cve` (not present in the reply).

## 4.1 After: raw incident note + IOC extractor
- Output: `docs/evidence/after_iocs_2.json`
- Structured categories produced from the raw note:
  - `ipv4`: `198.51.100.23`
  - `urls`: `https://evil-c2.net/stage2.bin`
  - `emails`: `analyst@evil-c2.net`
  - `sha256`: `9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08`
  - `cve`: `CVE-2024-12345`
- `domains` is empty because `evil-c2.net` appears only inside the URL and email and is deduplicated by design.

## 5. Comparison

| Input source | IPv4 | Domain | URL | Email | SHA256 | CVE |
|---|---|---|---|---|---|---|
| Raw incident note (`after_iocs_2.json`) | ✅ | ⚠️ empty* | ✅ | ✅ | ✅ | ✅ |
| Fortis reply (`enriched_answer.json`) | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |

*Domain `evil-c2.net` appears only inside the URL and email and is deduplicated out of the `domains` list by design.

## 6. Value to security operations
- Before: an analyst must scan prose and manually copy indicators; risk of missing CVE/email/URL.
- After: one command yields machine-readable JSON, suitable for:
  - blocklist generation
  - CVE enrichment
  - report appendix / evidence
  - downstream ATT&CK mapping (future work)
- Comparing raw input vs reply highlights that Fortis replies may omit indicators; running the extractor on the original document recovers them.

## 7. Limitations
- Regex-based extraction; obfuscated or descriptive indicators may be missed.
- Domains embedded in URLs/emails are removed from the `domains` list by the current dedupe policy.
- Only common TLDs are matched for standalone domains.
- The extractor is a standalone wrapper (no automatic integration into Fortis UI/chat).

## 8. Reproducibility
```powershell
# Before: obtain Fortis original reply
$sample = Get-Content -Raw -Encoding utf8 docs\evidence\incident_note_sample.txt

$body = @{
    engagement_id = "cw2-comp3010"
    message = $sample
} | ConvertTo-Json -Depth 5

$resp = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8757/chat" `
    -ContentType "application/json" `
    -Body $body

$resp | ConvertTo-Json -Depth 5 | Out-File -Encoding utf8 docs\evidence\before_fortis_answer.json

# After: direct extractor on raw incident note
python -m enhancements.threat_intel.ioc_extractor docs/evidence/incident_note_sample.txt > docs/evidence/after_iocs.json

# After: wrapper on Fortis reply
python -m enhancements.threat_intel.enrich_cli --input docs/evidence/before_fortis_answer.json --out docs/evidence/enriched_answer.json

# After: wrapper on raw incident note
python -m enhancements.threat_intel.enrich_cli --input docs/evidence/incident_note_sample.txt --out docs/evidence/after_iocs_2.json
```

## 9. Conclusion
The IOC extractor provides a measurable improvement: it converts scattered prose indicators into structured, reproducible JSON. 
Running it on the raw incident note recovers indicators that the original Fortis reply omitted (CVE, email, full URL), while running it on the reply still structures the indicators the reply does contain.
This supports the Security enhancement requirement and provides evidence for the standalone wrapper design.

Note: The rationale for implementing this as a standalone wrapper (rather than modifying Fortis core) is documented in `docs/engineering_decisions.md`.