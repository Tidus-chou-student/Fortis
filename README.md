# Fortis — COMP3010 CW2 Enhancement Project

Forked from: https://github.com/kenobicjj/Fortis

A fully local cybersecurity advisory desktop app, extended for COMP3010 Security Operations & Incident Management Coursework 2.

- **Environment**: Windows 10 Pro (64-bit, 10.0.19045), Intel Core i5-12400 (6C/12T), 32 GB RAM, NVIDIA GeForce RTX 4060
- **Python**: Python 3.12.10 (project virtual environment `.venv`)
- **Inference**: local llama.cpp with open-source GGUF models (Qwen2.5-Coder / Llama / Qwen3.5 tiers)
- **Data**: all models, documents, reports and chat history stay under `%APPDATA%\Fortis`
- **Coursework**: COMP3010 CW2 (70%), focusing on deployment troubleshooting, validation, and meaningful enhancements

---

## Quick Start (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

If you encounter `llama-cpp-python` illegal instruction (`0xc000001d`) or numpy build failures on older CPUs, see `docs/deployment_troubleshooting.md`.

Alternatively, run manually:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m desktop.app
```

## Deployment Status (Stage 1)

- **Deployed**: Fortis runs locally on Windows 10 Pro with Python 3.12.10.
- **Hardware**: Intel Core i5-12400, 32 GB RAM, NVIDIA GeForce RTX 4060.
- **Model**: Qwen2.5-Coder-1.5B-Instruct-Q4_K_M.gguf verified; higher tiers can be evaluated on this hardware.
- **Resolved issues**:
  - Python 3.15 → 3.12 because `numpy<2.0.0` and `chromadb` lacked compatible wheels.
  - `llama-cpp-python` `0xc000001d` illegal instruction → installed a compatible prebuilt wheel.
  - Model loading and RAG question-answering verified.

Full troubleshooting record: `docs/deployment_troubleshooting.md`.

## Project Structure (CW2)

```
Fortis-cw2/
├── README.md
├── docs/
│   ├── deployment_troubleshooting.md
│   ├── evaluation_methodology.md
│   ├── validation_results.md
│   ├── engineering_decisions.md
│   └── evidence/
├── eval/
│   ├── datasets/security_qa.jsonl
│   ├── run_eval.py
│   ├── metrics.py
│   └── results/
├── enhancements/
│   ├── threat_intel/ioc_extractor.py
│   ├── threat_intel/cve_enricher.py
│   └── agents/threat_enrichment_agent.py
├── tests/
└── (original Fortis: core/ engine/ server/ desktop/ training/)
```

## Roadmap

- [x] Stage 1: Deploy Fortis, troubleshoot environment, load local model, validate basic chat + RAG.
- [ ] Stage 2: Build original security QA dataset (30 questions) and run baseline evaluation.
- [ ] Stage 3: Implement enhancements (evaluation harness, IOC extraction, threat enrichment agent, RAG/metadata improvements).
- [ ] Produce `report.pdf`, YouTube demo (≤10 min), and AI Engineering Reflection.

## Deliverables

- Forked public GitHub repository with self-contained application, enhancements, evaluation scripts and commit history.
- `report.pdf` (≤2500 words, excluding references/appendices).
- YouTube demonstration (≤10 min) linked in this README.
- AI Engineering Reflection appendix in `report.pdf`.

## Notes

- All AI inference is local and uses open-source models.
- Generative AI was used as partnered work per COMP3010 AI policy; see AI Declaration and reflection in the report.