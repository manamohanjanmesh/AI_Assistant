"""Two-Stage Retrieval (fastembed BGE + BM25 RRF -> MiniLM Cross-Encoder) and Phi-4-mini QA Engine."""

from __future__ import annotations

import gc
import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from src.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_PDF_PATH,
    DEFAULT_TOP_K,
    FASTEMBED_EMBED_MODEL,
    FASTEMBED_RERANK_MODEL,
    INDEX_DIR,
    LLM_KEEP_ALIVE,
    LLM_MODEL,
    LLM_OPTIONS,
    MODELS_CACHE_DIR,
    OLLAMA_HOST,
    STAGE1_TOP_K,
    get_ollama_client,
)

import numpy as np
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder
from rank_bm25 import BM25Okapi

from src.pdf_ingest import TextChunk, compute_file_sha256, extract_pdf_chunks

RetrievalMode = Literal["hybrid", "dense", "bm25"]
PromptStyle = Literal["strict", "basic"]

_ARABIC_TO_ROMAN = {
    "1": "I",
    "2": "II",
    "3": "III",
    "4": "IV",
    "5": "V",
    "6": "VI",
    "7": "VII",
    "8": "VIII",
}
_ROMAN_TO_ARABIC = {v: k for k, v in _ARABIC_TO_ROMAN.items()}

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how",
    "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "was",
    "were", "what", "which", "who", "with",
}

STRICT_SYSTEM_PROMPT = """You are a precise academic curriculum assistant answering questions ONLY using the provided excerpts from the AICTE B.Tech CSE (Artificial Intelligence & Data Science) Model Curriculum PDF.

STRICT GROUNDING RULES:
1. Check the `[PDF p.X | Doc p.Y | Semester | Course]` header on each excerpt and ignore any excerpt from a different semester than the one asked about.
2. Use ONLY facts explicitly stated in the provided excerpts. Do NOT invent numbers, fees, stipends, attendance percentages, CGPA scales, software/GPU specs, or outside knowledge.
3. NEVER extrapolate missing cutoffs or policies from near-miss passages (e.g., if attendance is mentioned without a percentage, do NOT guess one).
4. Always cite the exact bracketed page tag from the excerpt header after each bullet or sentence, e.g., [PDF p.26 (Doc p.25)].
5. When the excerpts contain relevant tables or courses that answer the question, summarize them concisely with citations and DO NOT write "Not found in the document".
6. ONLY when the exact requested information is completely absent from all excerpts, reply solely: "Not found in the document." """

BASIC_SYSTEM_PROMPT = """You are a helpful academic assistant answering questions about the AICTE B.Tech CSE (AI&DS) curriculum from the provided excerpts. Always cite `[PDF p.X (Doc p.Y)]`."""

ABSTENTION_MARKERS = (
    "not found in the document",
    "not found in the provided document",
    "not mentioned in the document",
    "not mentioned in the provided document",
    "not specified in the document",
    "not specified in the provided document",
    "does not contain",
    "cannot find this in the",
    "no information in the",
)


@dataclass
class RetrievedPassage:
    """Retrieved passage carrying Stage-1 and optional Stage-2 rerank scores."""

    chunk: TextChunk
    score: float
    method: str
    rerank_score: float | None = None


@dataclass
class QAResponse:
    """Structured QA response with citations, passages, and timing."""

    question: str
    effective_query: str
    answer: str
    passages: list[RetrievedPassage]
    retrieved_pages: list[int]
    cited_pages: list[int]
    retrieval_time_s: float
    generation_time_s: float
    total_time_s: float
    abstained: bool
    retrieval_mode: str
    reranked: bool
    prompt_style: str


def _tokenize_for_bm25(text: str) -> list[str]:
    """Keep alphanumeric codes & multi-digit numbers; drop stopwords & standalone single digits 1-9."""
    raw_tokens = re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", text.lower())
    tokens: list[str] = []
    for tok in raw_tokens:
        parts = [tok]
        if "-" in tok or "_" in tok:
            parts.extend(p for p in re.split(r"[-_]+", tok) if p)
        for p in parts:
            if p in _STOPWORDS:
                continue
            if len(p) == 1 and p.isdigit():
                continue
            tokens.append(p)
    return tokens


def _expand_query(query: str) -> str:
    """Append Roman/Arabic equivalents for semester/unit numbers 1-8 once before search."""
    extras: list[str] = []

    for m in re.finditer(r"\b(semester|sem|unit|module|appendix)\s*[-–]?\s*([1-8])\b", query, flags=re.I):
        kind, num = m.group(1), m.group(2)
        rom = _ARABIC_TO_ROMAN[num]
        extras.append(f"{kind} {rom}")

    for m in re.finditer(r"\b([1-8])(?:st|nd|rd|th)\s*(semester|sem)\b", query, flags=re.I):
        num, kind = m.group(1), m.group(2)
        rom = _ARABIC_TO_ROMAN[num]
        extras.append(f"{kind} {rom} {kind} {num}")

    for m in re.finditer(r"\b(semester|sem|unit|module|appendix)\s*[-–]?\s*(VIII|VII|VI|IV|V|III|II|I)\b", query, flags=re.I):
        kind, rom = m.group(1), m.group(2).upper()
        num = _ROMAN_TO_ARABIC.get(rom, "")
        if num:
            extras.append(f"{kind} {num}")

    if not extras:
        return query
    return f"{query} {' '.join(dict.fromkeys(extras))}"


def _normalize_rows(mat: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return (mat / norms).astype(np.float32)


def _extract_cited_pages(answer: str) -> list[int]:
    pages = {int(m) for m in re.findall(r"PDF\s*p\.?\s*(\d+)", answer, flags=re.IGNORECASE)}
    return sorted(pages)


def _detect_abstention(answer: str) -> bool:
    lower = answer.lower()
    return any(marker in lower for marker in ABSTENTION_MARKERS)


def _format_context(passages: list[RetrievedPassage]) -> str:
    blocks: list[str] = []
    for idx, item in enumerate(passages, start=1):
        blocks.append(f"[Excerpt {idx}]\n{item.chunk.text}")
    return "\n\n---\n\n".join(blocks)


class LocalHybridRetriever:
    """Two-stage local retriever: fastembed BGE + BM25 RRF -> MiniLM Cross-Encoder."""

    def __init__(
        self,
        pdf_path: Path = DEFAULT_PDF_PATH,
        index_dir: Path = INDEX_DIR,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
        embed_model_name: str = FASTEMBED_EMBED_MODEL,
        rerank_model_name: str = FASTEMBED_RERANK_MODEL,
    ) -> None:
        self.pdf_path = Path(pdf_path)
        self.index_dir = Path(index_dir)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embed_model_name = embed_model_name
        self.rerank_model_name = rerank_model_name

        self.chunks: list[TextChunk] = []
        self.bm25: BM25Okapi | None = None
        self.dense_matrix: np.ndarray | None = None
        self.embed_backend: str = f"fastembed:{embed_model_name}"
        self.ingest_stats: dict = {}

        self._embedder: TextEmbedding | None = None
        self._reranker: TextCrossEncoder | None = None

    def _get_embedder(self) -> TextEmbedding:
        if self._embedder is None:
            MODELS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            self._embedder = TextEmbedding(
                model_name=self.embed_model_name,
                cache_dir=str(MODELS_CACHE_DIR),
                threads=1,
            )
        return self._embedder

    def _get_reranker(self) -> TextCrossEncoder:
        if self._reranker is None:
            MODELS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            self._reranker = TextCrossEncoder(
                model_name=self.rerank_model_name,
                cache_dir=str(MODELS_CACHE_DIR),
                threads=1,
            )
        return self._reranker

    def _cache_dir(self) -> Path:
        return self.index_dir / f"bge_cs{self.chunk_size}_co{self.chunk_overlap}_v4"

    def load_or_build(self, force_rebuild: bool = False) -> dict:
        """Load persisted fastembed BGE index from disk or build and cache it."""
        cache_dir = self._cache_dir()
        cache_dir.mkdir(parents=True, exist_ok=True)
        meta_file = cache_dir / "meta.json"
        chunks_file = cache_dir / "chunks.json"
        emb_file = cache_dir / "dense_embeddings.npy"

        pdf_hash = compute_file_sha256(self.pdf_path)

        if not force_rebuild and meta_file.exists() and chunks_file.exists() and emb_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                if (
                    meta.get("pdf_sha256") == pdf_hash
                    and meta.get("chunk_size") == self.chunk_size
                    and meta.get("chunk_overlap") == self.chunk_overlap
                    and meta.get("embed_backend") == self.embed_backend
                ):
                    raw_chunks = json.loads(chunks_file.read_text(encoding="utf-8"))
                    self.chunks = [TextChunk(**c) for c in raw_chunks]
                    self.dense_matrix = np.load(emb_file)
                    self.ingest_stats = meta.get("ingest_stats", {})
                    self._build_bm25()
                    return {**self.ingest_stats, "cache_hit": True, "embed_backend": self.embed_backend}
            except Exception:
                pass

        self.chunks, self.ingest_stats = extract_pdf_chunks(
            self.pdf_path, chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap
        )
        self._build_bm25()
        self._build_dense_embeddings()
        self._embedder = None
        gc.collect()

        chunks_file.write_text(
            json.dumps([c.to_dict() for c in self.chunks], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        if self.dense_matrix is not None:
            np.save(emb_file, self.dense_matrix)

        meta_file.write_text(
            json.dumps(
                {
                    "pdf_name": self.pdf_path.name,
                    "pdf_sha256": pdf_hash,
                    "chunk_size": self.chunk_size,
                    "chunk_overlap": self.chunk_overlap,
                    "embed_backend": self.embed_backend,
                    "rerank_model": self.rerank_model_name,
                    "ingest_stats": self.ingest_stats,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return {**self.ingest_stats, "cache_hit": False, "embed_backend": self.embed_backend}

    def _build_bm25(self) -> None:
        corpus = [_tokenize_for_bm25(c.text) for c in self.chunks]
        self.bm25 = BM25Okapi(corpus)

    def _build_dense_embeddings(self) -> None:
        embedder = self._get_embedder()
        texts = [c.text for c in self.chunks]
        vectors = list(embedder.embed(texts, batch_size=32))
        self.dense_matrix = _normalize_rows(np.asarray(vectors, dtype=np.float32))

    def _dense_scores(self, query: str) -> np.ndarray:
        if self.dense_matrix is None:
            return np.zeros(len(self.chunks), dtype=np.float32)
        embedder = self._get_embedder()
        q_vec = next(iter(embedder.query_embed([query])))
        q_norm = _normalize_rows(np.asarray([q_vec], dtype=np.float32))[0]
        return self.dense_matrix @ q_norm

    def _bm25_scores(self, query: str) -> np.ndarray:
        if self.bm25 is None:
            return np.zeros(len(self.chunks), dtype=np.float32)
        return np.asarray(self.bm25.get_scores(_tokenize_for_bm25(query)), dtype=np.float32)

    def retrieve(
        self,
        query: str,
        top_k: int = DEFAULT_TOP_K,
        mode: RetrievalMode = "hybrid",
        use_rerank: bool = True,
        stage1_k: int = STAGE1_TOP_K,
    ) -> list[RetrievedPassage]:
        """Stage 1 wide recall (Top 25) + Stage 2 cross-encoder rerank (Top 5)."""
        if not self.chunks:
            raise RuntimeError("Retriever index is empty. Call load_or_build() first.")

        n = len(self.chunks)
        expanded = _expand_query(query)
        wide_k = min(stage1_k, n)
        final_k = min(top_k, n)

        if mode == "dense":
            scores = self._dense_scores(expanded)
            top_indices = np.argsort(-scores)[:wide_k]
            return [
                RetrievedPassage(chunk=self.chunks[int(i)], score=float(scores[int(i)]), method="dense")
                for i in top_indices[:final_k]
            ]

        if mode == "bm25":
            scores = self._bm25_scores(expanded)
            top_indices = np.argsort(-scores)[:wide_k]
            return [
                RetrievedPassage(chunk=self.chunks[int(i)], score=float(scores[int(i)]), method="bm25")
                for i in top_indices[:final_k]
            ]

        # Hybrid Stage 1: Top-25 Dense + Top-25 BM25 -> RRF (1 / (60 + rank)) -> Top-25 unique
        dense_scores = self._dense_scores(expanded)
        bm25_scores = self._bm25_scores(expanded)

        dense_top = np.argsort(-dense_scores)[:wide_k]
        bm25_top = np.argsort(-bm25_scores)[:wide_k]

        rrf_k = 60.0
        chunk_by_id: dict[str, TextChunk] = {}
        rrf_by_id: dict[str, float] = {}

        for rank, idx in enumerate(dense_top):
            c = self.chunks[int(idx)]
            chunk_by_id[c.chunk_id] = c
            rrf_by_id[c.chunk_id] = rrf_by_id.get(c.chunk_id, 0.0) + 1.0 / (rrf_k + rank + 1)

        for rank, idx in enumerate(bm25_top):
            c = self.chunks[int(idx)]
            chunk_by_id[c.chunk_id] = c
            rrf_by_id[c.chunk_id] = rrf_by_id.get(c.chunk_id, 0.0) + 1.0 / (rrf_k + rank + 1)

        stage1_ranked = sorted(rrf_by_id.items(), key=lambda kv: kv[1], reverse=True)[:wide_k]
        candidates = [
            RetrievedPassage(chunk=chunk_by_id[cid], score=float(score), method="hybrid")
            for cid, score in stage1_ranked
        ]

        if not use_rerank or not candidates:
            return candidates[:final_k]

        # Stage 2 Neural Precision: Cross-Encoder reranking over Top-25 -> Top-5 (small batch for 8GB RAM)
        reranker = self._get_reranker()
        docs = [p.chunk.text for p in candidates]
        try:
            rerank_scores = list(reranker.rerank(expanded, docs, batch_size=4))
        except Exception:
            try:
                rerank_scores = list(reranker.rerank(expanded, docs, batch_size=1))
            except Exception:
                return candidates[:final_k]
        for passage, r_score in zip(candidates, rerank_scores):
            passage.rerank_score = float(r_score)
            passage.method = "hybrid+rerank"

        candidates.sort(key=lambda p: p.rerank_score if p.rerank_score is not None else -1e9, reverse=True)
        return candidates[:final_k]


class LocalSyllabusAssistant:
    """End-to-end Two-Stage RAG assistant powered by Phi-4-mini-instruct via Ollama."""

    def __init__(
        self,
        retriever: LocalHybridRetriever,
        llm_model: str = LLM_MODEL,
        ollama_host: str = OLLAMA_HOST,
    ) -> None:
        self.retriever = retriever
        self.llm_model = llm_model
        self.ollama_host = ollama_host
        self.client = get_ollama_client(ollama_host)

    def warmup(self) -> None:
        """Pre-load phi4-mini into Ollama memory before loading ONNX retrieval models."""
        self.client.chat(
            model=self.llm_model,
            messages=[{"role": "user", "content": "OK"}],
            options={**LLM_OPTIONS, "num_predict": 4},
            keep_alive=LLM_KEEP_ALIVE,
        )

    def answer(
        self,
        question: str,
        top_k: int = DEFAULT_TOP_K,
        retrieval_mode: RetrievalMode = "hybrid",
        use_rerank: bool = True,
        prompt_style: PromptStyle = "strict",
        previous_question: str | None = None,
    ) -> QAResponse:
        """Retrieve Top-5 passages (with follow-up expansion) and generate a grounded answer."""
        if previous_question and len(question.split()) < 12:
            effective_query = f"{previous_question.strip()} {question.strip()}"
        else:
            effective_query = question

        t0 = time.perf_counter()
        passages = self.retriever.retrieve(
            effective_query,
            top_k=top_k,
            mode=retrieval_mode,
            use_rerank=use_rerank,
        )
        t1 = time.perf_counter()

        context = _format_context(passages)
        system_prompt = STRICT_SYSTEM_PROMPT if prompt_style == "strict" else BASIC_SYSTEM_PROMPT
        user_prompt = (
            f"DOCUMENT EXCERPTS:\n{context}\n\n"
            f"QUESTION: {question}\n\n"
            "Provide a clear, accurate answer citing [PDF p.X (Doc p.Y)]:"
        )

        resp = self.client.chat(
            model=self.llm_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            options=LLM_OPTIONS,
            keep_alive=LLM_KEEP_ALIVE,
        )
        t2 = time.perf_counter()

        answer_text = resp["message"]["content"].strip()
        retrieved_pages = sorted({p.chunk.pdf_page for p in passages})
        cited_pages = _extract_cited_pages(answer_text)

        return QAResponse(
            question=question,
            effective_query=effective_query,
            answer=answer_text,
            passages=passages,
            retrieved_pages=retrieved_pages,
            cited_pages=cited_pages,
            retrieval_time_s=round(t1 - t0, 3),
            generation_time_s=round(t2 - t1, 3),
            total_time_s=round(t2 - t0, 3),
            abstained=_detect_abstention(answer_text),
            retrieval_mode=retrieval_mode,
            reranked=(retrieval_mode == "hybrid" and use_rerank),
            prompt_style=prompt_style,
        )
