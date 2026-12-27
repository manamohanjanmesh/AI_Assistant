"""Streamlit UI for the On-Device AI Syllabus Assistant with Two-Stage Retrieval & Right PDF Inspector."""

from __future__ import annotations

from pathlib import Path

import pymupdf
import streamlit as st

from src.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_PDF_PATH,
    DEFAULT_TOP_K,
    LLM_MODEL,
)
from src.metrics import get_total_memory_snapshot
from src.rag_engine import LocalHybridRetriever, LocalSyllabusAssistant, PromptStyle, RetrievalMode

st.set_page_config(
    page_title="On-Device AI Campus Assistant",
    page_icon="🎓",
    layout="wide",
)

SAMPLE_QUESTIONS = [
    ("Easy", "What is the total number of credits proposed for the four-year B.Tech in AI&DS?"),
    ("Easy", "What are the passing criteria and weightage for theory courses?"),
    ("Hard", "Summarize semester 4 syllabus and credit breakdown."),
    ("Hard", "Compare the credit distribution of Program Core vs. Professional Electives and Open Electives."),
    ("Unanswerable", "What minimum attendance percentage is required to avoid FR?"),
]


@st.cache_resource(show_spinner="Loading local fastembed BGE + Cross-Encoder index...")
def load_assistant(pdf_path_str: str) -> tuple[LocalSyllabusAssistant, dict]:
    retriever = LocalHybridRetriever(
        pdf_path=Path(pdf_path_str),
        chunk_size=DEFAULT_CHUNK_SIZE,
        chunk_overlap=DEFAULT_CHUNK_OVERLAP,
    )
    stats = retriever.load_or_build()
    assistant = LocalSyllabusAssistant(retriever=retriever, llm_model=LLM_MODEL)
    return assistant, stats


@st.cache_data(show_spinner=False)
def render_pdf_page_png(pdf_path_str: str, pdf_page_num: int) -> bytes:
    """Render a 1-indexed PDF page to PNG bytes for the right-hand source preview panel."""
    doc = pymupdf.open(pdf_path_str)
    page = doc[max(0, min(len(doc) - 1, pdf_page_num - 1))]
    pix = page.get_pixmap(dpi=130)
    data = pix.tobytes("png")
    doc.close()
    return data


def _render_evidence(meta: dict) -> None:
    retrieved_str = ", ".join(f"PDF p.{p}" for p in meta.get("retrieved_pages", []))
    cited_str = ", ".join(f"PDF p.{p}" for p in meta.get("cited_pages", [])) or "None"
    status = "Abstained (Not in Doc)" if meta["abstained"] else "Grounded Answer"
    rerank_tag = "Hybrid + Cross-Encoder" if meta.get("reranked") else meta.get("retrieval_mode", "hybrid")
    st.caption(
        f"**{status}**  |  Mode: `{rerank_tag}`  |  Total: `{meta['total_time_s']}s` "
        f"(Retrieval: `{meta['retrieval_time_s']}s`, LLM: `{meta['generation_time_s']}s`)  |  "
        f"Cited: `{cited_str}`  |  Retrieved: `{retrieved_str}`"
    )
    with st.expander("Source Passages & Rerank Scores", expanded=False):
        for i, p in enumerate(meta["passages"], start=1):
            rr = f" | rerank: `{p['rerank_score']}`" if p.get("rerank_score") is not None else ""
            st.markdown(
                f"**{i}. {p['page_label']}** — *{p['section']}* (stage1: `{p['score']}`{rr})"
            )
            st.code(p["text"], language=None)


def main() -> None:
    st.title("On-Device AI Syllabus Assistant")
    st.caption(
        "100% Local & Offline  |  LLM: **Phi-4-mini-instruct (3.8B, Ollama)**  |  "
        "Retrieval: **BGE-small + BM25 RRF + MiniLM Cross-Encoder (fastembed ONNX)**"
    )

    if not DEFAULT_PDF_PATH.exists():
        st.error(f"Default syllabus PDF not found at `{DEFAULT_PDF_PATH}`.")
        st.stop()

    assistant, index_stats = load_assistant(str(DEFAULT_PDF_PATH))

    with st.sidebar:
        st.header("Configuration")
        retrieval_mode: RetrievalMode = st.selectbox(
            "Stage-1 Retrieval Mode",
            options=["hybrid", "dense", "bm25"],
            index=0,
            help="Hybrid fuses Top-25 Dense (BGE) + Top-25 BM25 via RRF.",
        )
        use_rerank = st.toggle(
            "Stage-2 Cross-Encoder Reranker",
            value=True,
            disabled=(retrieval_mode != "hybrid"),
            help="Reranks Top-25 hybrid candidates to Top-5 with ms-marco-MiniLM-L-6-v2.",
        )
        top_k = st.slider("Final Passages (Top-K)", min_value=3, max_value=8, value=DEFAULT_TOP_K)
        strict_mode = st.toggle(
            "Strict Grounding (Abstain if Missing)",
            value=True,
            help="Prevents guessing when the exact requested fact is missing.",
        )
        prompt_style: PromptStyle = "strict" if strict_mode else "basic"
        show_pdf_panel = st.toggle("Show Right PDF Panel", value=True)

        st.divider()
        st.subheader("Document Index")
        st.markdown(
            f"- **File:** `{DEFAULT_PDF_PATH.name}`\n"
            f"- **Pages:** `{index_stats.get('indexed_pages', '?')}/{index_stats.get('total_pdf_pages', '?')}` active\n"
            f"- **Tables:** `{index_stats.get('tables_extracted', 0)}` summary tables\n"
            f"- **Chunks:** `{index_stats.get('total_chunks', 0)}`\n"
            f"- **Embedder:** `{index_stats.get('embed_backend', 'fastembed')}`"
        )

        st.divider()
        st.subheader("Live Local Memory")
        mem = get_total_memory_snapshot()
        col1, col2 = st.columns(2)
        col1.metric("App RSS", f"{mem['app_rss_mb']:.0f} MB")
        col2.metric("Ollama LLM", f"{mem['ollama_total_mb']:.0f} MB")
        st.caption(f"Combined Footprint: **{mem['combined_mb']:.0f} MB**")

        st.divider()
        st.subheader("Quick Demo Questions")
        for tag, q_text in SAMPLE_QUESTIONS:
            if st.button(f"[{tag}] {q_text[:44]}...", key=f"sample_{q_text}", use_container_width=True):
                st.session_state["prefill_question"] = q_text

    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    if "active_pdf_page" not in st.session_state:
        st.session_state["active_pdf_page"] = 1

    if show_pdf_panel:
        chat_col, pdf_col = st.columns([3, 2], gap="large")
    else:
        chat_col = st.container()
        pdf_col = None

    with chat_col:
        for msg in st.session_state["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg["role"] == "assistant" and "meta" in msg:
                    _render_evidence(msg["meta"])

        prefill = st.session_state.pop("prefill_question", None)
        user_query = st.chat_input("Ask any question about the AICTE B.Tech AI&DS curriculum...")
        query = prefill or user_query

        if query:
            prev_user_qs = [m["content"] for m in st.session_state["messages"] if m["role"] == "user"]
            previous_q = prev_user_qs[-1] if prev_user_qs else None

            st.session_state["messages"].append({"role": "user", "content": query})
            with st.chat_message("user"):
                st.markdown(query)

            with st.chat_message("assistant"):
                with st.spinner("Running Two-Stage Retrieval + Phi-4-mini (3.8B)..."):
                    try:
                        resp = assistant.answer(
                            query,
                            top_k=top_k,
                            retrieval_mode=retrieval_mode,
                            use_rerank=use_rerank,
                            prompt_style=prompt_style,
                            previous_question=previous_q,
                        )
                    except Exception as exc:
                        st.error(
                            f"Local inference error: {exc}\n\n"
                            "Ensure Ollama is running (`ollama serve`) and `phi4-mini` is pulled (`ollama pull phi4-mini`)."
                        )
                        st.stop()

                st.markdown(resp.answer)
                meta = {
                    "retrieval_time_s": resp.retrieval_time_s,
                    "generation_time_s": resp.generation_time_s,
                    "total_time_s": resp.total_time_s,
                    "retrieved_pages": resp.retrieved_pages,
                    "cited_pages": resp.cited_pages,
                    "abstained": resp.abstained,
                    "retrieval_mode": resp.retrieval_mode,
                    "reranked": resp.reranked,
                    "passages": [
                        {
                            "pdf_page": p.chunk.pdf_page,
                            "page_label": p.chunk.page_label(),
                            "section": p.chunk.section,
                            "score": round(p.score, 4),
                            "rerank_score": round(p.rerank_score, 4) if p.rerank_score is not None else None,
                            "text": p.chunk.text,
                        }
                        for p in resp.passages
                    ],
                }
                _render_evidence(meta)
                st.session_state["messages"].append(
                    {"role": "assistant", "content": resp.answer, "meta": meta}
                )
                if resp.cited_pages:
                    st.session_state["active_pdf_page"] = resp.cited_pages[0]
                elif resp.retrieved_pages:
                    st.session_state["active_pdf_page"] = resp.retrieved_pages[0]

    if pdf_col is not None:
        with pdf_col:
            st.subheader("PDF Page Inspector")
            total_pages = int(index_stats.get("total_pdf_pages", 157))
            last_assistant = next(
                (m for m in reversed(st.session_state["messages"]) if m["role"] == "assistant"),
                None,
            )
            if last_assistant and last_assistant.get("meta", {}).get("retrieved_pages"):
                quick_pages = last_assistant["meta"]["retrieved_pages"]
                btn_cols = st.columns(min(len(quick_pages), 5))
                for idx, pg in enumerate(quick_pages[:5]):
                    if btn_cols[idx].button(f"p.{pg}", key=f"jump_p_{pg}", use_container_width=True):
                        st.session_state["active_pdf_page"] = pg

            selected_page = st.number_input(
                "PDF Page (1-indexed)",
                min_value=1,
                max_value=total_pages,
                value=int(st.session_state.get("active_pdf_page", 1)),
                step=1,
            )
            st.session_state["active_pdf_page"] = int(selected_page)
            png_bytes = render_pdf_page_png(str(DEFAULT_PDF_PATH), int(selected_page))
            st.image(
                png_bytes,
                caption=f"PDF p.{selected_page} (Doc p.{selected_page - 1})" if selected_page > 1 else "PDF p.1 (Cover)",
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
