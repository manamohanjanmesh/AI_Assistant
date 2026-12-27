"""Centralized configuration for the On-Device AI Syllabus Assistant."""

import os
from pathlib import Path

# Prevent OpenBLAS/OMP multi-thread buffer over-allocation on 8GB RAM laptops
for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_blas_var, "1")

# Disable HF Xet CAS transport (often blocked/flaky behind proxies) & Windows symlink noise
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import ollama

# Ensure local Ollama traffic never routes through corporate/system HTTP proxies
for _env_key in ("NO_PROXY", "no_proxy"):
    _existing = os.environ.get(_env_key, "")
    _hosts = {h.strip() for h in _existing.split(",") if h.strip()} | {"127.0.0.1", "localhost"}
    os.environ[_env_key] = ",".join(sorted(_hosts))

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INDEX_DIR = DATA_DIR / "index"
EVAL_DIR = DATA_DIR / "eval"
MODELS_CACHE_DIR = DATA_DIR / "models"

DEFAULT_PDF_PATH = BASE_DIR / "CS (AIDS).pdf"

# Local LLM (Ollama holds ONLY phi4-mini; 3.8B parameters, MIT License)
LLM_MODEL = "phi4-mini"
OLLAMA_HOST = "http://127.0.0.1:11434"
LLM_KEEP_ALIVE = "15m"

# Local ONNX Embedding & Cross-Encoder Reranker (via fastembed, CPU-fast, no PyTorch)
FASTEMBED_EMBED_MODEL = "BAAI/bge-small-en-v1.5"
FASTEMBED_RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"


def get_ollama_client(host: str = OLLAMA_HOST) -> ollama.Client:
    """Create a local Ollama client that bypasses HTTP proxy settings."""
    return ollama.Client(host=host, trust_env=False)


# Inference parameters tuned for 8 GB RAM CPU-only laptops
LLM_OPTIONS = {
    "temperature": 0.0,
    "num_ctx": 2560,
    "num_predict": 400,
    "top_p": 0.9,
}

# Chunking & Two-Stage Retrieval defaults
DEFAULT_CHUNK_SIZE = 950
DEFAULT_CHUNK_OVERLAP = 150
STAGE1_TOP_K = 25
DEFAULT_TOP_K = 5
MIN_PAGE_TEXT_CHARS = 40

# Consistent boilerplate header in the AICTE PDF
PDF_BOILERPLATE_PREFIX = (
    "AICTE Model Curriculum for UG Degree Course in Computer Science and "
    "Engineering (Artificial Intelligence and Data Science (AI&DS))"
)
