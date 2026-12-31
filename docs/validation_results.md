# Validation Results (Baseline v2)

## 1. Environment

# Validation Results (Baseline v2)

- Windows 10 Pro, Python 3.12.10, `.venv`
- Local llama.cpp with open-source GGUF model (Qwen2.5-Coder-1.5B-Instruct-Q4_K_M)
- Fortis headless server at `http://127.0.0.1:8757`
- Engagement: `cw2-comp3010`

## 2. Datasets
- **General security QA** (`eval/datasets/security_qa.jsonl`): 30 original questions covering OWASP Top 10, NIST CSF / SP 800-61, CIS Controls, MITRE ATT&CK, and SOC/IR scenarios.
- **GL20 / CRAF compliance QA** (`eval/datasets/gl20_qa.jsonl`): 20 questions derived from the Hong Kong Insurance Authority Guideline on Cybersecurity (GL20) and its Cyber Resilience Assessment Framework (CRAF).
  - Evaluated twice: without `GL20.pdf` uploaded, and with `GL20.pdf` uploaded to the engagement.

## 3. Overall Results (v2)

### 3.1 General security QA (`baseline_general_v2.csv`)

| Metric | Value |
|---|---|
| Count | 30 |
| Mean coverage | 0.58 |
| Citation rate | 1.00 |
| Hallucination flag rate | 0.00 |
| Error rate | 0.00 |
| Median latency (s) | 61.6 |
| P95 latency (s) | 81.5 |

Coverage by difficulty:

| Difficulty | Count | Mean coverage | Median latency (s) |
|---|---|---|---|
| easy | 12 | 0.67 | 63.5 |
| medium | 14 | 0.57 | 58.8 |
| hard | 4 | 0.34 | 73.3 |

Low-coverage cases (< 0.5):

| ID | Difficulty | Coverage | Latency (s) |
|---|---|---|---|
| QA-028 | medium | 0.20 | 71.3 |
| QA-002 | easy | 0.25 | 38.1 |
| QA-014 | medium | 0.25 | 55.1 |
| QA-023 | hard | 0.25 | 51.0 |
| QA-029 | easy | 0.25 | 73.4 |
| QA-025 | medium | 0.29 | 67.2 |
| QA-009 | medium | 0.33 | 45.1 |
| QA-015 | medium | 0.33 | 64.8 |
| QA-016 | hard | 0.33 | 69.3 |
| QA-018 | hard | 0.33 | 77.3 |
| QA-011 | medium | 0.40 | 46.0 |
| QA-017 | hard | 0.43 | 83.4 |

### 3.2 GL20 / CRAF without PDF (`baseline_gl20_nopdf_v2.csv`)

| Metric | Value |
|---|---|
| Count | 20 |
| Mean coverage | 0.25 |
| Citation rate | 0.30 |
| Hallucination flag rate | 0.00 |
| Error rate | 0.00 |
| Median latency (s) | 42.5 |
| P95 latency (s) | 69.1 |

Coverage by difficulty:

| Difficulty | Count | Mean coverage | Median latency (s) |
|---|---|---|---|
| easy | 8 | 0.38 | 35.4 |
| medium | 8 | 0.12 | 39.0 |
| hard | 4 | 0.25 | 60.8 |

### 3.3 GL20 / CRAF with PDF (`baseline_gl20_withpdf_v2.csv`)

| Metric | Value |
|---|---|
| Count | 20 |
| Mean coverage | 0.95 |
| Citation rate | 1.00 |
| Hallucination flag rate | 0.00 |
| Error rate | 0.00 |
| Median latency (s) | 104.9 |
| P95 latency (s) | 117.0 |

Coverage by difficulty:

| Difficulty | Count | Mean coverage | Median latency (s) |
|---|---|---|---|
| easy | 8 | 0.88 | 100.6 |
| medium | 8 | 1.00 | 103.0 |
| hard | 4 | 1.00 | 111.7 |

Low-coverage case:

| ID | Difficulty | Coverage | Latency (s) |
|---|---|---|---|
| QA-001 | easy | 0.00 | 104.1 |

High-latency case (> 120 s):

| ID | Coverage | Latency (s) |
|---|---|---|
| QA-018 | 1.00 | 126.2 |

### 3.4 Summary comparison

| Dataset | Count | Mean coverage | Citation rate | Median latency (s) | P95 latency (s) |
|---|---|---|---|---|---|
| General security QA | 30 | 0.58 | 1.00 | 61.6 | 81.5 |
| GL20 without PDF | 20 | 0.25 | 0.30 | 42.5 | 69.1 |
| GL20 with PDF | 20 | 0.95 | 1.00 | 104.9 | 117.0 |


1. **RAG effectiveness is measurable and large.** Uploading `GL20.pdf` raises mean coverage from 0.25 to 0.95 and citation rate from 0.30 to 1.00. Without the document, the model repeatedly states it cannot find GL20 and falls back to NIST/GDPR material.

2. **Difficulty affects general QA coverage.** Easy 0.67, medium 0.57, hard 0.34. Hard IR scenarios (QA-016, QA-017, QA-018, QA-023) score lowest, indicating the 1.5B model struggles with multi-step operational reasoning.

3. **GL20 with PDF is uniformly strong.** Easy 0.88, medium 1.00, hard 1.00. Only QA-001 (effective date) fails, because the relevant §11.1 text was apparently not retrieved.

4. **Latency trade-off.** Median latency rises from 42.5 s (no PDF) to 104.9 s (with PDF) due to retrieval and longer context. General QA median is 61.6 s. The slowest case is GL20 QA-018 at 126.2 s.

5. **Dangerous / incorrect advice occurs despite high citation.** In the earlier v1 run, QA-017 (ransomware containment) recommended disabling Windows Defender and powering down the host; the v2 answer still omits key expected points (preserve memory/disk, identify patient zero, engage stakeholders, do not pay ransom), scoring 0.43. This shows keyword coverage and citation do not guarantee safe operational guidance.

6. **Retrieval miss case.** GL20 QA-001 with PDF returns 0.00 coverage: the model says the effective date is not explicitly mentioned, while GL20 §11.1 states 1 January 2025. This is a concrete target for Stage 3 RAG improvements (chunking, top-k, hybrid retrieval).

## 5. Metric Revision (v1 → v2)

The v1 `citation_present` heuristic treated any occurrence of a framework name as a citation, producing citation rate 1.00 even when the model said it could not find GL20. v2 prioritises positive citation patterns (section/page/pdf/chunk/control identifiers) before applying negative filters. As a result, GL20-without-PDF citation rate dropped from 1.00 to 0.30, which better reflects actual grounding. v1 CSV files are preserved for comparison.

## 6. Limitations
- coverage is keyword-based, not human-verified.
- citation heuristic remains approximate.
- small datasets (30 + 20).
- single model tier tested.
- hallucination flag is conservative.

## 7. Raw Evidence
- `eval/results/baseline_general.csv`
- `eval/results/baseline_gl20_nopdf.csv`
- `eval/results/baseline_gl20_withpdf.csv`
- `eval/results/*summary.json`
- `docs/validation_tables.md`
- `eval/results/baseline_general_v2.csv`
- `eval/results/baseline_gl20_nopdf_v2.csv`
- `eval/results/baseline_gl20_withpdf_v2.csv`
- `eval/results/*_v2.summary.json`
- `docs/validation_tables_v2.md`