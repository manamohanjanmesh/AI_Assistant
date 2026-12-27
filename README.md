# On-Device AI Campus Syllabus Assistant

A 100% local, offline Two-Stage Retrieval-Augmented Generation (RAG) assistant built for the **AICTE Model Curriculum for UG CSE (Artificial Intelligence & Data Science), 2021** (`CS (AIDS).pdf`, 157 pages).

- **Local LLM (< 4B parameters):** Microsoft `Phi-4-mini-instruct` (**3.8B parameters**, MIT License) running locally via Ollama (`phi4-mini` — Ollama holds ONLY the LLM).
- **Two-Stage Retrieval (`fastembed` ONNX, zero PyTorch):**
  1. **Stage 1 (Wide Recall — Top 25):** `BAAI/bge-small-en-v1.5` Dense Cosine + `BM25Okapi` fused via Reciprocal Rank Fusion (`1 / (60 + rank)`).
  2. **Stage 2 (Neural Precision — Top 5):** `Xenova/ms-marco-MiniLM-L-6-v2` Cross-Encoder reranking.
- **Zero Cloud APIs:** Runs completely offline once models are cached.
- **UI + Right PDF Inspector:** Displays inline `[PDF p.X (Doc p.Y)]` citations, expandable source passages with Stage-1 & Rerank scores, and a live right-hand PDF page viewer.

---

## Quick Start (Under 10 Minutes)

**Prerequisites:** Python **3.10 – 3.13** and [Ollama](https://ollama.com/download) installed.

```bash
# 1. Clone the repository & enter directory
git clone https://github.com/manamohanjanmesh/AI_Assistant.git
cd "AI Assistant"

# 2. Create virtual environment & install dependencies
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# 3. Run the one-command launcher (starts Ollama, pulls phi4-mini, builds index, opens UI)
python run.py
```

The FastAPI 3-panel dark UI opens automatically in your browser at `http://127.0.0.1:8000`.

---

## Running the Part B Evaluation & A/B Experiment

Place your 25-question benchmark at `questions.md` or `data/eval/questions.json`, then run:

```bash
# Default A/B experiment: Dense-Only vs. Two-Stage Hybrid + Rerank
python run_eval.py --experiment retrieval

# Reranker ablation: Hybrid (No Rerank) vs. Hybrid + Cross-Encoder
python run_eval.py --experiment rerank

# Disable reranker on any hybrid run:
python run_eval.py --mode hybrid --no-rerank
```

Outputs are saved to `data/eval/evaluation_results.csv`, `data/eval/results_ab.json`, and `data/eval/evaluation_report.md`.
