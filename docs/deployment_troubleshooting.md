# Deployment & Troubleshooting (Stage 1)

## 1. Environment (current machine)
- OS: Microsoft Windows 10 Pro 64-bit (10.0.19045)
- CPU: 12th Gen Intel Core i5-12400 (6 cores / 12 threads)
- GPU: NVIDIA GeForce RTX 4060
- RAM: 31.80 GB
- Python: 3.12.10 (virtual environment `.venv`)
- Key packages:
  - llama-cpp-python 0.4.12+cu132
  - chromadb 1.5.9
  - numpy 2.3.2
  - torch 2.16.0
  - sentence-transformers 6.3.0
  - pymupdf 2.3
- Models present:
  - Llama-3.1-8B-Instruct-Q3_K_M.gguf (active)
  - Qwen3.5-4B-Q4_K_M.gguf

## 2. Deployment Goal
Deploy Fortis from the forked repository, make the system operational, validate core RAG chat functionality, and document failures and resolutions.

## 3. Deployment Steps
1. Clone the forked repository and enter `Fortis-cw2`.
2. Create the virtual environment with Python 3.12 and activate:
   - `py -V:3.12 -m venv .venv`
   - `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
   - `.\.venv\Scripts\Activate.ps1`
3. Install project dependencies:
   - `pip install -r requirements.txt`
4. Install a compatible `llama-cpp-python` wheel manually. On this machine (RTX 4060, Python 3.12), the CUDA build `llama_cpp_python-0.4.12+cu132-cp312-cp312-win_amd64.whl` was downloaded from the JamePeng llama-cpp-python GitHub releases page and installed locally:
   - `pip install "C:\Users\Tidus\Downloads\llama_cpp_python-0.4.12+cu132-cp312-cp312-win_amd64.whl"`
   - Rationale: matches Python 3.12 (`cp312`), Windows 64-bit (`win_amd64`), and CUDA 13.2 (`cu132`) for the RTX 4060.
5. Launch Fortis:
   - `python -m desktop.app`
6. In the app, select a model tier, wait for the GGUF download, and verify chat + RAG.

## 4. Issues Encountered and Resolutions

### Issue 1: Python 3.15 incompatible with numpy<2.0.0
- **Symptom**: `pip install -r requirements.txt` failed while building numpy 1.26.4 from source; Meson reported `Unknown compiler(s)`.
- **Root cause**: numpy 1.26.x has no prebuilt wheel for Python 3.15 on Windows.
- **Resolution**: installed Python 3.12.10 via Python Install Manager (`py install 3.12`), recreated `.venv` with `py -V:3.12 -m venv .venv`.
- **Verification**: `python --version` returned 3.12.10; pip used prebuilt wheels.

### Issue 2: llama-cpp-python illegal instruction (0xc000001d) on earlier machine
- **Symptom**: loading GGUF model raised `OSError: [WinError -1073741795] Windows Error 0xc000001d` in `llama_cpp.llama_backend_init()`.
- **Root cause**: prebuilt wheel used CPU instructions unsupported by that machine (no GPU, older CPU).
- **Resolution**: installed a CPU-compatible prebuilt wheel for Python 3.12 instead of the default wheel.
- **Verification**: `from llama_cpp import Llama` loaded successfully; model loaded and chat worked.

### Issue 3: Chat returned "network error" (new machine)
- **Symptom**: UI displayed "network error" after sending a message.
- **Root cause**: backend crashed while loading the llama model; the frontend error was a symptom, not an actual network failure.
- **Resolution**: on the new machine (RTX 4060, Python 3.12.10), installed the CUDA-enabled wheel `llama_cpp_python-0.4.12+cu132-cp312-cp312-win_amd64.whl` from JamePeng GitHub releases, then restarted Fortis.
- **Verification**: model loaded and chat + RAG answered correctly.

## 5. Evidence
- `docs/evidence/01_numpy_build_failure.png` — Earlier machine: numpy 1.26.4 source build failed (Meson "Unknown compiler(s)") under Python 3.15.
- `docs/evidence/02_launch_no_engagement.png` — Fortis launched; no engagement selected.
- `docs/evidence/03_model_manager_gpu_detected.png` — Model manager detected RTX 4060 (8 GB VRAM) and 31.8 GB RAM; `Llama 3.1 8B Q3` marked active/downloaded.
- `docs/evidence/04_network_error.png` — Chat returned "network error" when the llama model failed to load.
- `docs/evidence/05_chat_rag_owasp_response.png` — Successful RAG response to OWASP Top 10 question, with framework/CWE/CIS/NIST references.

## 6. Reproducibility
All commands and versions are recorded above. Inference is local using open-source GGUF models; no cloud API is used.