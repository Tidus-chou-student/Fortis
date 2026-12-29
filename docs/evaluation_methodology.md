# Evaluation Methodology

## 1. Purpose
This document defines how Fortis is evaluated for COMP3010 Coursework 2. The goal is to measure whether the system provides accurate, grounded, and useful security-operations answers, and to establish a reproducible baseline before enhancements.

## 2. Datasets

### 2.1 General security QA (`eval/datasets/security_qa.jsonl`)
- Size: 30 original questions (easy/medium/hard)
- Domains: OWASP Top 10, NIST CSF / SP 800-61, CIS Controls, MITRE ATT&CK, SOC / IR scenarios
- Fields: `id`, `question`, `expected_points`, `source`, `difficulty`
- Rationale: Tests broad framework knowledge and practical incident-response reasoning.

### 2.2 GL20 compliance QA (`eval/datasets/gl20_qa.jsonl`)
- Size: 20 original questions derived from the Hong Kong Insurance Authority Guideline on Cybersecurity (GL20).
- Domains: governance, strategy, risk assessment, continuous monitoring, incident response, reporting timelines, assessor/validator qualifications, submission protocol.
- Source references: GL20 sections.
- Rationale: Provides a local, regulated-industry compliance scenario that tests retrieval, citation quality and regulatory reasoning .

## 3. Test Procedure
1. Activate `.venv`, start Fortis (`python -m desktop.app` or headless `python -m server.app --port 8757`).
2. Ensure the selected model is loaded and RAG corpus seeded.
3. Run `eval/run_eval.py`, which:
   - Reads `security_qa.jsonl`, `gl20_qa.jsonl`
   - Sends each `question` to Fortis chat API
   - Captures answer text, latency, and citation presence
   - Saves raw outputs to `eval/results/`
4. For each answer, score whether expected points are covered (manual or rule-based keyword matching for baseline).
5. Record failure cases and note hallucination/unsupported claims.

## 4. Metrics
- **Accuracy / coverage**: proportion of expected points present in the answer.
- **Citation quality**: whether the answer cites the uploaded/reference document or framework source.
- **Hallucination rate**: proportion of answers with clearly unsupported or fabricated claims (manual review on sample).
- **Latency**: request-to-full-response time (median, p95).
- **Retrieval quality** (optional): whether relevant framework chunks were retrieved.

## 5. Baseline vs Enhanced
- Baseline: original Fortis with selected small model, no enhancements.
- Enhanced: after Stage 3 changes.
- Compare same datasets and metrics; document measurable improvement.

## 6. Limitations
- Small datasets (30 + 20 questions) limit statistical confidence.
- Keyword scoring may miss paraphrased correct answers.
- Local small models may vary output; repeated runs recommended.
- Manual review required for hallucination judgement.
- GL20 dataset is a single regulatory document; results may not generalise to other jurisdictions.

## 7. Reproducibility
- Environment and troubleshooting recorded in `docs/deployment_troubleshooting.md`.
- Results stored in `eval/results/` with timestamps.