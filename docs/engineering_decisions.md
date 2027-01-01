# Engineering Decisions

## 1. Context
CW2 requires meaningful enhancement beyond deployment. The first security enhancement is an IOC (Indicator of Compromise) extractor, intended to turn unstructured Fortis output or incident text into structured, actionable indicators.

## 2. Decision: standalone wrapper vs. core integration

### Option A: modify Fortis core (`/chat`, UI, report pipeline)
- Add `extract_iocs()` directly into `/chat` response or report rendering.
- Pros: automatic use for all users.
- Cons:
  - touches core server/router code, increasing regression risk.
  - requires retesting chat, report generation, UI behaviour.
  - mixes enhancement logic with upstream Fortis code, harder to isolate or review.

### Option B: standalone wrapper CLI (chosen)
- Add `enhancements/threat_intel/ioc_extractor.py` and `enhancements/threat_intel/enrich_cli.py`.
- Fortis core remains unchanged.
- Pros:
  - minimal intrusion: no changes to `core/`, `server/`, `desktop/`.
  - independently testable (`tests/test_ioc_extractor.py`, `tests/test_enrich_cli.py`).
  - reproducible and local-only: no cloud calls, no new dependencies.
  - can process either raw documents or Fortis `reply` JSON.
- Cons:
  - not automatic: a user or script must invoke the CLI.
  - not visible in the Fortis UI.

### Rationale
For CW2, the priority is to demonstrate a measurable security improvement while preserving a stable, deployable Fortis instance. A wrapper provides the same structured IOC output with lower engineering risk, and the before/after evidence (`docs/ioc_extraction_evaluation.md`) shows its value without modifying upstream code.

## 3. Validation evidence
- Unit tests: `pytest tests/test_ioc_extractor.py -q`, `pytest tests/test_enrich_cli.py -q` (pass).
- Before/after evaluation: `docs/ioc_extraction_evaluation.md` and `docs/evidence/` show that running the wrapper on raw incident text recovers IOCs omitted by the Fortis reply (CVE, email, full URL).
- Comparison table demonstrates the wrapper correctly extracts IOCs from both the raw text and the Fortis reply.

## 4. Limitations
- Regex-based extraction may miss obfuscated indicators (e.g. `hxxp://`, defanged domains).
- Domains embedded in URLs/emails are removed from the `domains` list by the current dedupe policy.
- The wrapper is not automatically triggered by Fortis UI or `/chat`.
- No CVE enrichment or ATT&CK mapping yet; only extraction.

## 5. Future work
Future integration is intentionally deferred until the wrapper has been validated and regression tests exist, so that modifying `/chat` does not compromise the stable baseline established.
- Integrate `extract_iocs()` as a post-processing step in `/chat` so every reply includes an `iocs` field.
- Run extraction during document upload so raw documents yield IOCs before chat.
- Add CVE/ATT&CK enrichment on top of extracted indicators.
- Add a UI panel or report appendix listing structured IOCs.

## 6. Evidence
- `enhancements/threat_intel/ioc_extractor.py`
- `enhancements/threat_intel/enrich_cli.py`
- `tests/test_ioc_extractor.py`, `tests/test_enrich_cli.py`
- `docs/ioc_extraction_evaluation.md`
- `docs/evidence/incident_note_sample.txt`
- `docs/evidence/before_fortis_answer.json`
- `docs/evidence/after_iocs.json` (direct extractor output)
- `docs/evidence/after_iocs_2.json` (wrapper output on raw note)
- `docs/evidence/enriched_answer.json` (wrapper output on Fortis reply)


Note: For the full before/after comparison and reproducibility commands, see `docs/ioc_extraction_evaluation.md`.