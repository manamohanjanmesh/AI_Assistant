"""FastAPI 3-Panel UI Server & One-Command Cross-Platform Launcher."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
import webbrowser
from functools import lru_cache
from pathlib import Path
from typing import Any

# Auto-delegate to project .venv if launched from a stale venv missing dependencies
_DOT_VENV_PY = Path(__file__).resolve().parent / (
    ".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python"
)
if (
    __name__ == "__main__"
    and _DOT_VENV_PY.exists()
    and Path(sys.executable).resolve() != _DOT_VENV_PY.resolve()
    and (
        importlib.util.find_spec("ollama") is None
        or importlib.util.find_spec("fastembed") is None
        or importlib.util.find_spec("fastapi") is None
    )
):
    raise SystemExit(subprocess.call([str(_DOT_VENV_PY), __file__, *sys.argv[1:]]))

import pymupdf
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel

from src.config import (
    BASE_DIR,
    DEFAULT_PDF_PATH,
    DEFAULT_TOP_K,
    LLM_KEEP_ALIVE,
    LLM_MODEL,
    LLM_OPTIONS,
    OLLAMA_HOST,
)
from src.metrics import get_total_memory_snapshot
from src.rag_engine import (
    BASIC_SYSTEM_PROMPT,
    STRICT_SYSTEM_PROMPT,
    LocalHybridRetriever,
    LocalSyllabusAssistant,
    RetrievalMode,
    _detect_abstention,
    _extract_cited_pages,
    _format_context,
)

STATIC_DIR = BASE_DIR / "static"
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000

# In-memory session stores (restarting run.py always starts fresh)
CHAT_STORE: dict[str, dict[str, Any]] = {}
HIGHLIGHT_STORE: dict[str, dict[int, list[str]]] = {}
_ASSISTANT: LocalSyllabusAssistant | None = None
_INDEX_STATS: dict[str, Any] = {}
_PDF_META_CACHE: dict[str, Any] | None = None


def _ollama_tags(host: str = OLLAMA_HOST) -> list[str] | None:
    url = f"{host.rstrip('/')}/api/tags"
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(url, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return [m.get("name", "") for m in data.get("models", [])]
    except Exception:
        return None


def ensure_ollama_running() -> None:
    if _ollama_tags() is not None:
        print("[1/4] Ollama server is already running.")
        return

    ollama_bin = shutil.which("ollama")
    if not ollama_bin:
        print(
            "ERROR: 'ollama' CLI not found on PATH.\n"
            "Install Ollama from https://ollama.com/download, then re-run: python run.py"
        )
        sys.exit(1)

    print("[1/4] Starting Ollama server in the background...")
    kwargs: dict[str, Any] = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
    else:
        kwargs["start_new_session"] = True
    subprocess.Popen([ollama_bin, "serve"], **kwargs)

    for _ in range(15):
        time.sleep(1)
        if _ollama_tags() is not None:
            print("      Ollama server started.")
            return

    print("ERROR: Timed out waiting for Ollama server. Start it manually with `ollama serve`.")
    sys.exit(1)


def ensure_models_pulled() -> None:
    models = _ollama_tags() or []
    has_llm = any(m == LLM_MODEL or m.startswith(f"{LLM_MODEL}:") for m in models)
    if has_llm:
        print(f"[2/4] Model '{LLM_MODEL}' is already pulled locally (Ollama holds LLM only).")
    else:
        print(f"[2/4] Pulling '{LLM_MODEL}' (~2.5 GB) via Ollama...")
        subprocess.run(["ollama", "pull", LLM_MODEL], check=True)


def ensure_index_built() -> tuple[LocalSyllabusAssistant, dict[str, Any]]:
    global _ASSISTANT, _INDEX_STATS
    if _ASSISTANT is not None:
        return _ASSISTANT, _INDEX_STATS
    if not DEFAULT_PDF_PATH.exists():
        print(f"ERROR: Expected syllabus PDF at {DEFAULT_PDF_PATH}")
        sys.exit(1)

    print(f"[3/4] Preparing local fastembed index for '{DEFAULT_PDF_PATH.name}'...")
    t0 = time.perf_counter()
    retriever = LocalHybridRetriever(pdf_path=DEFAULT_PDF_PATH)
    stats = retriever.load_or_build()
    assistant = LocalSyllabusAssistant(retriever=retriever, llm_model=LLM_MODEL)
    dt = time.perf_counter() - t0
    status = "loaded from disk cache" if stats.get("cache_hit") else "built & cached"
    print(
        f"      Index {status} in {dt:.2f}s "
        f"({stats.get('total_chunks', 0)} chunks, "
        f"{stats.get('indexed_pages', 0)}/{stats.get('total_pdf_pages', 0)} pages, "
        f"embedder={stats.get('embed_backend')})."
    )
    _ASSISTANT = assistant
    _INDEX_STATS = stats
    return assistant, stats


def _get_assistant() -> LocalSyllabusAssistant:
    if _ASSISTANT is None:
        assistant, _ = ensure_index_built()
        return assistant
    return _ASSISTANT


def _auto_chat_title(question: str) -> str:
    """Deterministic <1ms 3-5 word chat title without calling an LLM."""
    cleaned = re.sub(
        r"^(?:what\s+(?:is|are|was|were)\s+(?:the\s+)?|can\s+you\s+|please\s+|"
        r"tell\s+me\s+(?:about\s+)?|summarize\s+(?:the\s+)?|explain\s+(?:the\s+)?|"
        r"describe\s+(?:the\s+)?|give\s+me\s+(?:the\s+)?|list\s+(?:the\s+)?)",
        "",
        question.strip(),
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"[?!.,;:]+$", "", cleaned).strip()
    words = [w for w in cleaned.split() if w][:5]
    if not words:
        words = question.strip().split()[:4]
    keep_upper = {"AI&DS", "AICTE", "FR", "CGPA", "SGPA", "B.TECH", "NPTEL", "SWAYAM", "UHV"}
    titled = [
        w if (w.upper() in keep_upper or re.match(r"^[A-Z]{2,4}\d{2,3}$", w.upper())) else w.capitalize()
        for w in words
    ]
    return " ".join(titled) or "Curriculum Query"


def _extract_highlight_phrases(chunk_text: str, query: str) -> list[str]:
    """Select short verbatim phrases from a retrieved chunk for in-memory PDF highlighting."""
    lines = [ln.strip() for ln in chunk_text.splitlines() if ln.strip()]
    # Skip prepended context line "[PDF p.X | ...]"
    body_lines = [ln for ln in lines if not (ln.startswith("[PDF p.") and ln.endswith("]"))]

    q_terms = {
        t.lower()
        for t in re.findall(r"[A-Za-z0-9]{3,}", query)
        if t.lower() not in {"what", "which", "where", "when", "with", "from", "about", "summarize", "syllabus"}
    }
    scored: list[tuple[int, str]] = []
    for ln in body_lines:
        clean = ln.strip("| -*")
        if len(clean) < 12 or clean.startswith("---"):
            continue
        # For Markdown table rows, take individual informative cells
        if "|" in ln:
            for cell in [c.strip() for c in ln.split("|") if len(c.strip()) >= 4]:
                score = sum(1 for t in q_terms if t in cell.lower())
                if score > 0 or re.match(r"^[A-Z]{2,4}\d{3}$", cell):
                    scored.append((score + 2, cell[:60]))
        else:
            score = sum(1 for t in q_terms if t in clean.lower())
            snippet = clean[:64].rsplit(" ", 1)[0] if len(clean) > 64 else clean
            if len(snippet) >= 10:
                scored.append((score, snippet))

    scored.sort(key=lambda x: x[0], reverse=True)
    phrases: list[str] = []
    for _, ph in scored:
        if ph not in phrases:
            phrases.append(ph)
        if len(phrases) >= 6:
            break
    return phrases


@lru_cache(maxsize=24)
def _render_pdf_jpeg(page_num: int, scale: float, quality: int, hl_key: str) -> bytes:
    """Render a PDF page to lightweight JPEG bytes with optional translucent amber highlights."""
    doc = pymupdf.open(str(DEFAULT_PDF_PATH))
    idx = max(0, min(len(doc) - 1, page_num - 1))
    page = doc[idx]

    if hl_key and hl_key in HIGHLIGHT_STORE:
        phrases = HIGHLIGHT_STORE[hl_key].get(page_num, [])
        shape = page.new_shape()
        drawn = 0
        for phrase in phrases:
            try:
                rects = page.search_for(phrase)
            except Exception:
                rects = []
            for rect in rects[:4]:
                shape.draw_rect(rect)
                drawn += 1
        if drawn:
            shape.finish(
                color=(0.96, 0.62, 0.04),
                fill=(0.96, 0.62, 0.04),
                fill_opacity=0.30,
                width=0.8,
            )
            shape.commit(overlay=True)

    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality, optimize=True)
    doc.close()
    return buf.getvalue()


@lru_cache(maxsize=32)
def _render_thumb_jpeg(page_num: int, hl_key: str) -> bytes:
    return _render_pdf_jpeg(page_num, 0.34, 70, hl_key)


# ---------------- FastAPI App ----------------
app = FastAPI(title="Local RAG Assistant")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class RenameChatBody(BaseModel):
    title: str


class AskBody(BaseModel):
    question: str
    retrieval_mode: RetrievalMode = "hybrid"
    grounding: bool = True


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    _get_assistant()
    mem = get_total_memory_snapshot()
    return {
        "status": "ok",
        "model": f"{LLM_MODEL} (3.8B)",
        "total_chunks": _INDEX_STATS.get("total_chunks", 0),
        "ram_gb": round(mem["combined_mb"] / 1024.0, 2),
    }


@app.get("/api/pdf/meta")
def api_pdf_meta() -> dict[str, Any]:
    global _PDF_META_CACHE
    if _PDF_META_CACHE is not None:
        return _PDF_META_CACHE
    doc = pymupdf.open(str(DEFAULT_PDF_PATH))
    pages = [
        {"page": i + 1, "width": round(doc[i].rect.width, 1), "height": round(doc[i].rect.height, 1)}
        for i in range(len(doc))
    ]
    total = len(doc)
    doc.close()
    _PDF_META_CACHE = {"filename": DEFAULT_PDF_PATH.name, "total_pages": total, "pages": pages}
    return _PDF_META_CACHE


@app.get("/api/pdf/page/{page_num}")
def api_pdf_page(page_num: int, hl: str = Query(default="")) -> Response:
    jpeg = _render_pdf_jpeg(page_num, 1.25, 80, hl)
    return Response(content=jpeg, media_type="image/jpeg")


@app.get("/api/pdf/thumb/{page_num}")
def api_pdf_thumb(page_num: int, hl: str = Query(default="")) -> Response:
    jpeg = _render_thumb_jpeg(page_num, hl)
    return Response(content=jpeg, media_type="image/jpeg")


@app.get("/api/chats")
def api_list_chats() -> list[dict[str, Any]]:
    return sorted(CHAT_STORE.values(), key=lambda c: c["updated_at"], reverse=True)


@app.post("/api/chats")
def api_create_chat() -> dict[str, Any]:
    cid = uuid.uuid4().hex[:10]
    now = time.time()
    chat = {
        "id": cid,
        "title": "New Chat",
        "messages": [],
        "created_at": now,
        "updated_at": now,
    }
    CHAT_STORE[cid] = chat
    return chat


@app.patch("/api/chats/{chat_id}")
def api_rename_chat(chat_id: str, body: RenameChatBody) -> dict[str, Any]:
    chat = CHAT_STORE.get(chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    chat["title"] = body.title.strip() or chat["title"]
    chat["updated_at"] = time.time()
    return chat


@app.delete("/api/chats/{chat_id}")
def api_delete_chat(chat_id: str) -> dict[str, bool]:
    if chat_id not in CHAT_STORE:
        raise HTTPException(status_code=404, detail="Chat not found")
    del CHAT_STORE[chat_id]
    return {"deleted": True}


@app.post("/api/chats/{chat_id}/summary")
def api_summarize_chat(chat_id: str) -> dict[str, str]:
    chat = CHAT_STORE.get(chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if not chat["messages"]:
        return {"summary": "- No messages in this chat yet."}

    assistant = _get_assistant()
    transcript = "\n".join(
        f"{m['role'].upper()}: {m['content'][:500]}" for m in chat["messages"][-12:]
    )
    resp = assistant.client.chat(
        model=assistant.llm_model,
        messages=[
            {
                "role": "system",
                "content": "Summarize the conversation in 3 to 5 concise bullet points using only facts discussed.",
            },
            {"role": "user", "content": f"CONVERSATION:\n{transcript}\n\nProvide 3-5 bullet summary:"},
        ],
        options={**LLM_OPTIONS, "num_predict": 220},
        keep_alive=LLM_KEEP_ALIVE,
    )
    return {"summary": resp["message"]["content"].strip()}


def _sse_event(name: str, payload: dict[str, Any]) -> str:
    return f"event: {name}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.post("/api/chats/{chat_id}/ask")
def api_ask_sse(chat_id: str, body: AskBody) -> StreamingResponse:
    chat = CHAT_STORE.get(chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    assistant = _get_assistant()
    prev_user = next(
        (m["content"] for m in reversed(chat["messages"]) if m["role"] == "user"),
        None,
    )
    if len(chat["messages"]) == 0 and chat["title"] == "New Chat":
        chat["title"] = _auto_chat_title(question)

    chat["messages"].append({"role": "user", "content": question})
    chat["updated_at"] = time.time()

    def event_stream():
        t0 = time.perf_counter()
        effective_query = (
            f"{prev_user.strip()} {question}"
            if prev_user and len(question.split()) < 12
            else question
        )

        try:
            passages = assistant.retriever.retrieve(
                effective_query,
                top_k=DEFAULT_TOP_K,
                mode=body.retrieval_mode,
                use_rerank=(body.retrieval_mode == "hybrid"),
            )
            t1 = time.perf_counter()

            # Preserve ranked order without duplicate page numbers for crisp PDF display
            ordered_pages: list[int] = []
            hl_map: dict[int, list[str]] = {}
            for p in passages:
                pg = p.chunk.pdf_page
                if pg not in ordered_pages:
                    ordered_pages.append(pg)
                hl_map.setdefault(pg, []).extend(_extract_highlight_phrases(p.chunk.text, question))

            hl_id = uuid.uuid4().hex[:8]
            HIGHLIGHT_STORE[hl_id] = {pg: list(dict.fromkeys(phs))[:6] for pg, phs in hl_map.items()}
            if len(HIGHLIGHT_STORE) > 24:
                oldest = next(iter(HIGHLIGHT_STORE))
                del HIGHLIGHT_STORE[oldest]

            # Stream citations immediately (~1s) BEFORE phi4-mini starts generating
            yield _sse_event(
                "citations",
                {
                    "pages": ordered_pages,
                    "hl_id": hl_id,
                    "chat_title": chat["title"],
                    "retrieval_time_s": round(t1 - t0, 2),
                },
            )

            context = _format_context(passages)
            system_prompt = STRICT_SYSTEM_PROMPT if body.grounding else BASIC_SYSTEM_PROMPT
            user_prompt = (
                f"DOCUMENT EXCERPTS:\n{context}\n\n"
                f"QUESTION: {question}\n\n"
                "Provide a clear, accurate answer citing [PDF p.X (Doc p.Y)]:"
            )

            full_answer_parts: list[str] = []
            stream = assistant.client.chat(
                model=assistant.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                options={**LLM_OPTIONS, "num_predict": 280},
                keep_alive=LLM_KEEP_ALIVE,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.get("message", {}).get("content", "")
                if delta:
                    full_answer_parts.append(delta)
                    yield _sse_event("token", {"delta": delta})

            t2 = time.perf_counter()
            answer_text = "".join(full_answer_parts).strip()
            abstained = body.grounding and _detect_abstention(answer_text)
            cited_pages = _extract_cited_pages(answer_text)
            mem = get_total_memory_snapshot()
            peak_ram_gb = round(mem["combined_mb"] / 1024.0, 2)
            latency_s = round(t2 - t0, 2)

            chat["messages"].append(
                {
                    "role": "assistant",
                    "content": answer_text,
                    "citations": ordered_pages,
                    "hl_id": hl_id,
                    "abstained": abstained,
                    "latency_s": latency_s,
                    "peak_ram_gb": peak_ram_gb,
                }
            )
            chat["updated_at"] = time.time()

            yield _sse_event(
                "done",
                {
                    "pages": ordered_pages,
                    "cited_pages": cited_pages,
                    "abstained": abstained,
                    "latency_s": latency_s,
                    "peak_ram_gb": peak_ram_gb,
                },
            )
        except Exception as exc:
            yield _sse_event("error", {"detail": str(exc)})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


def main() -> None:
    ensure_ollama_running()
    ensure_models_pulled()
    ensure_index_built()

    url = f"http://{SERVER_HOST}:{SERVER_PORT}"
    print(f"[4/4] Starting FastAPI server at {url} ...")
    if "--no-browser" not in sys.argv:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host=SERVER_HOST, port=SERVER_PORT, log_level="warning")


if __name__ == "__main__":
    main()
