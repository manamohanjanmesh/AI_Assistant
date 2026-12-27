"""Part B Automated Evaluation Harness & Single-Variable A/B Experiment Runner."""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from pathlib import Path

from src.config import BASE_DIR, DEFAULT_CHUNK_OVERLAP, DEFAULT_CHUNK_SIZE, DEFAULT_PDF_PATH, DEFAULT_TOP_K, EVAL_DIR
from src.metrics import get_total_memory_snapshot
from src.rag_engine import LocalHybridRetriever, LocalSyllabusAssistant, PromptStyle, RetrievalMode


def _parse_pages_field(raw: str | list) -> list[int]:
    if isinstance(raw, list):
        pages: list[int] = []
        for item in raw:
            pages.extend(_parse_pages_field(str(item)))
        return sorted(set(pages))
    text = str(raw or "").strip()
    if not text or text.upper() in {"N/A", "NONE", "-"} or text.lower().startswith("none"):
        return []
    cleaned = re.sub(r"\((?:printed|doc)[^)]*\)", "", text, flags=re.IGNORECASE)
    return sorted({int(n) for n in re.findall(r"\d+", cleaned)})


def load_questions(path: Path) -> list[dict]:
    """Load evaluation questions from JSON, a Markdown file with a JSON block, or a Markdown table."""
    raw_text = path.read_text(encoding="utf-8")

    if path.suffix.lower() == ".json":
        data = json.loads(raw_text)
        for item in data:
            item["pdf_pages"] = _parse_pages_field(item.get("pdf_pages", []))
        return data

    json_match = re.search(r"```json\s*(\[.*?\])\s*```", raw_text, flags=re.DOTALL | re.IGNORECASE)
    if json_match:
        data = json.loads(json_match.group(1))
        for item in data:
            item["id"] = str(item.get("id", "")).strip("* ")
            item["pdf_pages"] = _parse_pages_field(item.get("pdf_pages", []))
        return data

    lines = raw_text.splitlines()
    rows: list[list[str]] = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        rows.append(cells)

    if len(rows) < 2:
        raise ValueError(f"Could not find a Markdown table or JSON block in {path}")

    headers = [h.lower() for h in rows[0]]
    questions: list[dict] = []
    for row in rows[1:]:
        if len(row) < 4:
            continue
        record = dict(zip(headers, row))
        pages_raw = next((v for k, v in record.items() if "page" in k), "")
        questions.append(
            {
                "id": record.get("id", f"Q{len(questions) + 1}").strip("* "),
                "category": record.get("category", "Easy").strip("* "),
                "question": record.get("question", ""),
                "gold_answer": record.get("gold answer", record.get("gold_answer", "")),
                "pdf_pages": _parse_pages_field(pages_raw),
                "evidence_quote": next(
                    (v for k, v in record.items() if "evidence" in k or "quote" in k),
                    "",
                ),
            }
        )
    return questions


def resolve_questions_file(explicit_path: str | None) -> Path:
    if explicit_path:
        return Path(explicit_path)
    candidates = [
        EVAL_DIR / "questions.json",
        EVAL_DIR / "questions.md",
        BASE_DIR / "questions.json",
        BASE_DIR / "questions.md",
        EVAL_DIR / "questions.sample.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError("No evaluation questions file found.")


def _token_overlap_score(prediction: str, gold: str) -> float:
    pred_tokens = set(re.findall(r"[a-z0-9]+", prediction.lower()))
    gold_tokens = set(re.findall(r"[a-z0-9]+", gold.lower()))
    stopwords = {"the", "a", "an", "is", "are", "of", "in", "to", "for", "and", "or"}
    gold_key = gold_tokens - stopwords
    if not gold_key:
        return 0.0
    return len(pred_tokens & gold_key) / len(gold_key)


def run_benchmark(
    questions: list[dict],
    label: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    retrieval_mode: RetrievalMode = "hybrid",
    use_rerank: bool = True,
    prompt_style: PromptStyle = "strict",
    top_k: int = DEFAULT_TOP_K,
) -> dict:
    """Execute one full benchmark pass and collect accuracy, latency, memory, and abstention metrics."""
    retriever = LocalHybridRetriever(
        pdf_path=DEFAULT_PDF_PATH,
        chunk_size=chunk_size,
        chunk_overlap=DEFAULT_CHUNK_OVERLAP,
    )
    retriever.load_or_build()
    assistant = LocalSyllabusAssistant(retriever=retriever)
    assistant.warmup()

    rows: list[dict] = []
    peak_mem = get_total_memory_snapshot()

    for idx, q in enumerate(questions, start=1):
        resp = assistant.answer(
            q["question"],
            top_k=top_k,
            retrieval_mode=retrieval_mode,
            use_rerank=use_rerank,
            prompt_style=prompt_style,
        )
        snap = get_total_memory_snapshot()
        if snap["combined_mb"] > peak_mem["combined_mb"]:
            peak_mem = snap

        expected_pages = set(q.get("pdf_pages", []))
        retrieved_pages = set(resp.retrieved_pages)
        cited_pages = set(resp.cited_pages)
        is_unanswerable = q["category"].strip().lower() == "unanswerable"

        if is_unanswerable:
            retrieval_hit = None
            auto_correct = 1.0 if resp.abstained else 0.0
            hallucination_flag = "YES" if not resp.abstained else "NO"
        else:
            retrieval_hit = bool(expected_pages & retrieved_pages) if expected_pages else None
            overlap = _token_overlap_score(resp.answer, q["gold_answer"])
            auto_correct = 1.0 if (not resp.abstained and overlap >= 0.5) else 0.0
            ungrounded_citation = bool(cited_pages - retrieved_pages)
            hallucination_flag = "CHECK_UNGROUNDED_CITE" if ungrounded_citation else "REVIEW"

        rows.append(
            {
                "id": q["id"],
                "category": q["category"],
                "question": q["question"],
                "gold_answer": q["gold_answer"],
                "expected_pages": sorted(expected_pages),
                "retrieved_pages": sorted(retrieved_pages),
                "cited_pages": sorted(cited_pages),
                "retrieval_hit": retrieval_hit,
                "model_answer": resp.answer,
                "abstained": resp.abstained,
                "auto_score": auto_correct,
                "manual_score": "",
                "hallucination_flag": hallucination_flag,
                "unanswerable_hallucination": 1 if (is_unanswerable and not resp.abstained) else 0,
                "retrieval_time_s": resp.retrieval_time_s,
                "generation_time_s": resp.generation_time_s,
                "latency_sec": resp.total_time_s,
                "peak_ram_mb": snap["combined_mb"],
            }
        )
        print(
            f"  [{label}] {idx}/{len(questions)} {q['id']} ({q['category']}): "
            f"{resp.total_time_s:.2f}s | auto_score={auto_correct} | "
            f"retrieved={sorted(retrieved_pages)} | cited={sorted(cited_pages)} | mem={snap['combined_mb']:.0f}MB"
        )

    times = [r["latency_sec"] for r in rows]
    ret_times = [r["retrieval_time_s"] for r in rows]
    gen_times = [r["generation_time_s"] for r in rows]

    answerable = [r for r in rows if r["category"].strip().lower() != "unanswerable"]
    unanswerable = [r for r in rows if r["category"].strip().lower() == "unanswerable"]
    hit_rows = [r for r in answerable if r["retrieval_hit"] is not None]

    summary = {
        "label": label,
        "config": {
            "chunk_size": chunk_size,
            "retrieval_mode": retrieval_mode,
            "reranked": (retrieval_mode == "hybrid" and use_rerank),
            "prompt_style": prompt_style,
            "top_k": top_k,
            "embed_backend": retriever.embed_backend,
        },
        "total_questions": len(rows),
        "auto_accuracy_pct": round(100 * sum(r["auto_score"] for r in rows) / max(1, len(rows)), 1),
        "answerable_auto_accuracy_pct": round(
            100 * sum(r["auto_score"] for r in answerable) / max(1, len(answerable)), 1
        ),
        "unanswerable_refusal_pct": round(
            100 * sum(r["auto_score"] for r in unanswerable) / max(1, len(unanswerable)), 1
        ),
        "unanswerable_hallucinations": sum(r["unanswerable_hallucination"] for r in unanswerable),
        "retrieval_hit_at_k_pct": round(
            100 * sum(1 for r in hit_rows if r["retrieval_hit"]) / max(1, len(hit_rows)), 1
        ),
        "avg_time_s": round(statistics.mean(times), 2),
        "avg_retrieval_s": round(statistics.mean(ret_times), 3),
        "avg_generation_s": round(statistics.mean(gen_times), 2),
        "peak_memory_mb": peak_mem["combined_mb"],
        "app_rss_mb": peak_mem["app_rss_mb"],
        "ollama_memory_mb": max(peak_mem["ollama_total_mb"], peak_mem.get("ollama_psutil_rss_mb", 0.0)),
    }
    return {"summary": summary, "rows": rows}


def write_csv_results(rows: list[dict], out_path: Path, run_label: str) -> None:
    """Export evaluation rows to CSV with all required Part B audit columns."""
    fieldnames = [
        "run", "id", "category", "question", "gold_answer", "model_answer",
        "retrieved_pages", "cited_pages", "latency_sec", "peak_ram_mb",
        "auto_score", "manual_score", "hallucination_flag",
    ]
    write_header = not out_path.exists()
    with out_path.open("a" if not write_header else "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for r in rows:
            writer.writerow(
                {
                    "run": run_label,
                    "id": r["id"],
                    "category": r["category"],
                    "question": r["question"],
                    "gold_answer": r["gold_answer"],
                    "model_answer": r["model_answer"],
                    "retrieved_pages": ";".join(map(str, r["retrieved_pages"])),
                    "cited_pages": ";".join(map(str, r["cited_pages"])),
                    "latency_sec": r["latency_sec"],
                    "peak_ram_mb": r["peak_ram_mb"],
                    "auto_score": r["auto_score"],
                    "manual_score": r["manual_score"],
                    "hallucination_flag": r["hallucination_flag"],
                }
            )


def write_markdown_report(before: dict, after: dict, out_path: Path) -> None:
    s1, s2 = before["summary"], after["summary"]
    lines = [
        "# Evaluation Report (Part B)",
        "",
        "> Note: `auto_score` uses token-overlap & refusal heuristics for fast triage. "
        "Verify each answer in the `Human Score` column before final submission.",
        "",
        "## Before vs. After Comparison",
        "",
        f"| Metric | Before (`{s1['label']}`) | After (`{s2['label']}`) |",
        "| :--- | :---: | :---: |",
        f"| Overall Auto-Accuracy | {s1['auto_accuracy_pct']}% | {s2['auto_accuracy_pct']}% |",
        f"| Answerable Auto-Accuracy | {s1['answerable_auto_accuracy_pct']}% | {s2['answerable_auto_accuracy_pct']}% |",
        f"| Unanswerable Refusal Rate | {s1['unanswerable_refusal_pct']}% | {s2['unanswerable_refusal_pct']}% |",
        f"| Unanswerable Hallucinations | {s1['unanswerable_hallucinations']} | {s2['unanswerable_hallucinations']} |",
        f"| Retrieval Hit@K | {s1['retrieval_hit_at_k_pct']}% | {s2['retrieval_hit_at_k_pct']}% |",
        f"| Avg Response Time | {s1['avg_time_s']}s | {s2['avg_time_s']}s |",
        f"| Peak Combined Memory | {s1['peak_memory_mb']} MB | {s2['peak_memory_mb']} MB |",
        "",
        f"## Detailed Question Results (`{s2['label']}`)",
        "",
        "| ID | Category | Expected PDF Pages | Retrieved Pages | Hit@K | Time (s) | Auto Score | Human Score (0/0.5/1) | Hallucinated? (Y/N) | Question |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    for r in after["rows"]:
        hit_str = "-" if r["retrieval_hit"] is None else ("Yes" if r["retrieval_hit"] else "No")
        q_clean = r["question"].replace("|", "/")
        lines.append(
            f"| {r['id']} | {r['category']} | {r['expected_pages']} | {r['retrieved_pages']} | "
            f"{hit_str} | {r['latency_sec']} | {r['auto_score']} |  | {r['hallucination_flag']} | {q_clean} |"
        )

    lines.extend(["", "## Full Model Answers (After Run)", ""])
    for r in after["rows"]:
        lines.extend(
            [
                f"### {r['id']} ({r['category']}): {r['question']}",
                f"- **Gold Answer:** {r['gold_answer']} (Expected PDF pages: `{r['expected_pages']}`)",
                f"- **Retrieved Pages:** `{r['retrieved_pages']}` | **Cited in Answer:** `{r['cited_pages']}` | **Latency:** `{r['latency_sec']}s` | **Abstained:** `{r['abstained']}`",
                f"- **Model Answer:**\n\n> {r['model_answer'].replace(chr(10), chr(10) + '> ')}",
                "",
            ]
        )

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Part B evaluation & A/B experiment.")
    parser.add_argument("--questions", type=str, default=None, help="Path to questions.md or questions.json")
    parser.add_argument(
        "--experiment",
        choices=["retrieval", "rerank", "prompt", "chunk_size"],
        default="retrieval",
        help="Single variable to change between Before and After runs.",
    )
    parser.add_argument(
        "--mode",
        choices=["ab", "baseline", "hybrid"],
        default="ab",
        help="Run both A/B arms ('ab') or a single arm ('baseline'=dense, 'hybrid'=Two-Stage).",
    )
    parser.add_argument(
        "--no-rerank",
        action="store_true",
        help="Disable Stage-2 Cross-Encoder reranking on hybrid runs.",
    )
    parser.add_argument("--top-k", type=int, default=DEFAULT_TOP_K)
    args = parser.parse_args()

    q_path = resolve_questions_file(args.questions)
    questions = load_questions(q_path)
    print(f"Loaded {len(questions)} questions from {q_path}")

    use_rerank = not args.no_rerank

    if args.experiment == "retrieval":
        before_cfg = {"label": "Dense-Only (Baseline)", "retrieval_mode": "dense", "use_rerank": False, "prompt_style": "strict", "chunk_size": DEFAULT_CHUNK_SIZE}
        after_cfg = {"label": "Hybrid + Rerank" if use_rerank else "Hybrid (No Rerank)", "retrieval_mode": "hybrid", "use_rerank": use_rerank, "prompt_style": "strict", "chunk_size": DEFAULT_CHUNK_SIZE}
    elif args.experiment == "rerank":
        before_cfg = {"label": "Hybrid (No Rerank)", "retrieval_mode": "hybrid", "use_rerank": False, "prompt_style": "strict", "chunk_size": DEFAULT_CHUNK_SIZE}
        after_cfg = {"label": "Hybrid + Cross-Encoder", "retrieval_mode": "hybrid", "use_rerank": True, "prompt_style": "strict", "chunk_size": DEFAULT_CHUNK_SIZE}
    elif args.experiment == "prompt":
        before_cfg = {"label": "Basic Prompt", "retrieval_mode": "hybrid", "use_rerank": use_rerank, "prompt_style": "basic", "chunk_size": DEFAULT_CHUNK_SIZE}
        after_cfg = {"label": "Strict Grounded Prompt", "retrieval_mode": "hybrid", "use_rerank": use_rerank, "prompt_style": "strict", "chunk_size": DEFAULT_CHUNK_SIZE}
    else:
        before_cfg = {"label": "Chunk Size 1200", "retrieval_mode": "hybrid", "use_rerank": use_rerank, "prompt_style": "strict", "chunk_size": 1200}
        after_cfg = {"label": "Chunk Size 700", "retrieval_mode": "hybrid", "use_rerank": use_rerank, "prompt_style": "strict", "chunk_size": 700}

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    csv_out = EVAL_DIR / "evaluation_results.csv"
    if csv_out.exists():
        csv_out.unlink()

    if args.mode == "baseline":
        before = run_benchmark(questions, top_k=args.top_k, **before_cfg)
        write_csv_results(before["rows"], csv_out, before_cfg["label"])
        (EVAL_DIR / "results_baseline.json").write_text(json.dumps(before, indent=2), encoding="utf-8")
        print(f"\nSaved Baseline JSON & CSV to {EVAL_DIR}")
        return

    if args.mode == "hybrid":
        after = run_benchmark(questions, top_k=args.top_k, **after_cfg)
        write_csv_results(after["rows"], csv_out, after_cfg["label"])
        (EVAL_DIR / "results_hybrid.json").write_text(json.dumps(after, indent=2), encoding="utf-8")
        print(f"\nSaved Hybrid JSON & CSV to {EVAL_DIR}")
        return

    print(f"\n--- Running BEFORE: {before_cfg['label']} ---")
    before = run_benchmark(questions, top_k=args.top_k, **before_cfg)

    print(f"\n--- Running AFTER: {after_cfg['label']} ---")
    after = run_benchmark(questions, top_k=args.top_k, **after_cfg)

    json_out = EVAL_DIR / "results_ab.json"
    md_out = EVAL_DIR / "evaluation_report.md"

    write_csv_results(before["rows"], csv_out, before_cfg["label"])
    write_csv_results(after["rows"], csv_out, after_cfg["label"])
    json_out.write_text(json.dumps({"before": before, "after": after}, indent=2), encoding="utf-8")
    write_markdown_report(before, after, md_out)
    print(f"\nSaved JSON results to: {json_out}")
    print(f"Saved CSV results to:  {csv_out}")
    print(f"Saved Markdown report: {md_out}")


if __name__ == "__main__":
    main()
