"""Structural PDF ingestion preserving semester/course headers and intact summary tables."""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import pymupdf

from src.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    MIN_PAGE_TEXT_CHARS,
    PDF_BOILERPLATE_PREFIX,
)

ROMAN_TO_ARABIC = {
    "I": "1",
    "II": "2",
    "III": "3",
    "IV": "4",
    "V": "5",
    "VI": "6",
    "VII": "7",
    "VIII": "8",
}


@dataclass
class TextChunk:
    """Single indexed passage from the source PDF."""

    chunk_id: str
    pdf_page: int
    doc_page: int | None
    section: str
    text: str

    def page_label(self) -> str:
        """Return a clear citation label distinguishing PDF vs. printed page."""
        if self.doc_page is not None and self.doc_page != self.pdf_page:
            return f"PDF p.{self.pdf_page} (Doc p.{self.doc_page})"
        return f"PDF p.{self.pdf_page}"

    def to_dict(self) -> dict:
        return asdict(self)


def compute_file_sha256(path: Path) -> str:
    """Compute SHA-256 digest of a file for cache invalidation."""
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def _clean_page_lines(raw_text: str, pdf_page: int) -> tuple[str, int | None]:
    """Strip repeated AICTE header boilerplate and extract printed footer page number."""
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    cleaned: list[str] = []
    doc_page: int | None = None
    saw_header = False

    for idx, line in enumerate(lines):
        if line.startswith(PDF_BOILERPLATE_PREFIX):
            saw_header = True
            continue
        is_edge_number = re.fullmatch(r"\d{1,3}", line) and (
            (saw_header and idx <= 2) or idx == len(lines) - 1
        )
        if is_edge_number and doc_page is None:
            candidate = int(line)
            if abs(candidate - pdf_page) <= 3:
                doc_page = candidate
                continue
        cleaned.append(line)

    text = "\n".join(cleaned)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text, doc_page


def _is_course_header_box(rows: list[list[str]]) -> bool:
    """Identify small Course Code / Title / Credits metadata boxes so they stay merged with syllabus prose."""
    if not rows or len(rows) > 8:
        return False
    first_col = " ".join((r[0] or "") for r in rows if r).lower()
    return "course code" in first_col and "course title" in first_col


def _extract_tables_with_rects(
    page: pymupdf.Page,
) -> list[tuple[tuple[float, float, float, float], str]]:
    """Extract multi-row curriculum/summary tables as (bbox, markdown_table), keeping small course header boxes merged."""
    results: list[tuple[tuple[float, float, float, float], str]] = []
    try:
        finder = page.find_tables()
        tables = getattr(finder, "tables", []) or []
    except Exception:
        return results

    for table in tables:
        try:
            rows = table.extract()
            bbox = tuple(table.bbox)
        except Exception:
            continue
        if not rows or len(rows) < 2:
            continue

        formatted_rows: list[list[str]] = []
        for row in rows:
            cells = [
                re.sub(r"\s+", " ", (cell or "")).strip().replace("|", "/")
                for cell in row
            ]
            if any(cells):
                formatted_rows.append(cells)

        if len(formatted_rows) < 2 or _is_course_header_box(formatted_rows):
            continue

        col_count = max(len(r) for r in formatted_rows)
        norm_rows = [r + [""] * (col_count - len(r)) for r in formatted_rows]
        header = "| " + " | ".join(norm_rows[0]) + " |"
        sep = "| " + " | ".join(["---"] * col_count) + " |"
        body = ["| " + " | ".join(r) + " |" for r in norm_rows[1:]]
        results.append((bbox, "\n".join([header, sep, *body])))

    results.sort(key=lambda item: item[0][1])
    return results


def _inside_any_bbox(
    rect: tuple[float, float, float, float],
    boxes: list[tuple[float, float, float, float]],
) -> bool:
    cx = (rect[0] + rect[2]) / 2.0
    cy = (rect[1] + rect[3]) / 2.0
    for x0, y0, x1, y1 in boxes:
        if (x0 - 2) <= cx <= (x1 + 2) and (y0 - 2) <= cy <= (y1 + 2):
            return True
    return False


def _assemble_structured_page_blocks(page: pymupdf.Page, pdf_page: int) -> tuple[list[str], int | None]:
    """Assemble prose (including merged course header boxes) and intact Markdown tables in vertical order."""
    raw_text = page.get_text("text") or ""
    clean_text, doc_page = _clean_page_lines(raw_text, pdf_page)
    if len(clean_text) < MIN_PAGE_TEXT_CHARS:
        return [], doc_page

    tables = _extract_tables_with_rects(page)
    if not tables:
        return [clean_text], doc_page

    table_boxes = [bbox for bbox, _ in tables]
    elements: list[tuple[float, str]] = []

    try:
        blocks = page.get_text("blocks")
    except Exception:
        blocks = []

    for blk in blocks:
        if len(blk) < 5 or blk[6] != 0:
            continue
        bx0, by0, bx1, by1, btext = blk[:5]
        if _inside_any_bbox((bx0, by0, bx1, by1), table_boxes):
            continue
        cleaned_blk, _ = _clean_page_lines(btext, pdf_page)
        if cleaned_blk:
            elements.append((by0, cleaned_blk))

    for bbox, md_table in tables:
        elements.append((bbox[1], md_table))

    elements.sort(key=lambda x: x[0])
    ordered_blocks = [txt for _, txt in elements if txt.strip()]
    return ordered_blocks, doc_page


def _update_hierarchy(
    text: str,
    active_semester: str,
    active_course_code: str,
    active_course_title: str,
    active_section: str,
) -> tuple[str, str, str, str]:
    """Track active semester/section and Course Code + Title across pages and inline blocks."""
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]
    i = 0
    while i < len(lines):
        s = lines[i]

        sem_match = re.fullmatch(
            r"SEMESTER\s*[-–]?\s*(VIII|VII|VI|IV|V|III|II|I)\b",
            s,
            flags=re.IGNORECASE,
        )
        if sem_match:
            roman = sem_match.group(1).upper()
            arabic = ROMAN_TO_ARABIC.get(roman, roman)
            active_semester = f"Semester {roman} ({arabic})"
            active_course_code = ""
            active_course_title = ""
            active_section = active_semester
            i += 1
            continue

        if re.fullmatch(r"GENERAL COURSE STRUCTURE\s*&?\s*THEME", s, flags=re.IGNORECASE):
            active_semester = "General Course Structure & Theme"
            active_course_code = ""
            active_course_title = ""
            active_section = active_semester
            i += 1
            continue

        if re.fullmatch(r"SEMESTER WISE STRUCTURE", s, flags=re.IGNORECASE):
            active_semester = "Semester Wise Structure"
            active_course_code = ""
            active_course_title = ""
            active_section = active_semester
            i += 1
            continue

        if re.fullmatch(r"Table of Contents", s, flags=re.IGNORECASE):
            active_semester = "Front Matter"
            active_course_code = ""
            active_course_title = ""
            active_section = "Table of Contents"
            i += 1
            continue

        app_match = re.fullmatch(
            r"Appendix\s*[-–]?\s*(II|I)(?:\s*:\s*(.*))?", s, flags=re.IGNORECASE
        )
        if app_match:
            roman = app_match.group(1).upper()
            suffix = f": {app_match.group(2).strip()}" if app_match.group(2) else ""
            active_semester = f"Appendix {roman}{suffix}"
            active_course_code = ""
            active_course_title = ""
            active_section = active_semester
            i += 1
            continue

        # Handle split lines from PyMuPDF blocks: "Course Code" / ":" / "PC208"
        if re.fullmatch(r"Course\s*code", s, flags=re.IGNORECASE) and i + 1 < len(lines):
            nxt = lines[i + 1].lstrip(": ").strip()
            if not nxt and i + 2 < len(lines):
                nxt = lines[i + 2].lstrip(": ").strip()
            code_m = re.match(r"([A-Z]{2,5}\s*[-]?\s*\d{2,3}|XXNNN|[A-Z]+\s*\([A-Z]-\d+\))", nxt, flags=re.I)
            if code_m:
                val = re.sub(r"\s+", "", code_m.group(1))
                active_course_code = "" if val.upper() == "XXNNN" else val
        else:
            code_match = re.search(
                r"\bCourse\s*code\s*[:|]+\s*(?::\s*\|\s*)?([A-Z]{2,5}\s*[-]?\s*\d{2,3}|XXNNN|[A-Z]+\s*\([A-Z]-\d+\))",
                s,
                flags=re.IGNORECASE,
            )
            if code_match:
                val = re.sub(r"\s+", "", code_match.group(1)).strip("| ")
                active_course_code = "" if val.upper() == "XXNNN" else val

        ignored_headers = {
            "course title", "l", "t", "p", "c", "weekly hours", "credit", "credits", "semester", ":"
        }
        if re.fullmatch(r"Course\s*Title", s, flags=re.IGNORECASE) and i + 1 < len(lines):
            nxt = lines[i + 1].lstrip(": ").strip()
            if nxt == ":" and i + 2 < len(lines):
                nxt = lines[i + 2].strip()
            if nxt and nxt.lower() not in ignored_headers and "|" not in nxt:
                active_course_title = nxt
        else:
            title_match = re.search(
                r"\bCourse\s*Title\s*[:|]+\s*(?::\s*\|\s*)?([^|\n]+)",
                s,
                flags=re.IGNORECASE,
            )
            if title_match:
                candidate = title_match.group(1).strip(" |:")
                if candidate and candidate.lower() not in ignored_headers:
                    active_course_title = candidate

        i += 1

    return active_semester, active_course_code, active_course_title, active_section


def _format_context_header(
    pdf_page: int,
    doc_page: int | None,
    active_semester: str,
    active_course_code: str,
    active_course_title: str,
    active_section: str,
) -> tuple[str, str]:
    """Return (section_label, compact_chunk_header)."""
    base = active_semester or active_section or "General"
    course_parts = [p for p in (active_course_code, active_course_title) if p]
    course_str = " - ".join(course_parts)
    section_label = f"{base} | {course_str}" if course_str else base

    header_parts = [f"PDF p.{pdf_page}"]
    if doc_page is not None:
        header_parts.append(f"Doc p.{doc_page}")
    header_parts.append(base)
    if course_str:
        header_parts.append(course_str)

    return section_label, "[" + " | ".join(header_parts) + "]"


def _split_text_with_overlap(
    text: str, chunk_size: int, chunk_overlap: int
) -> Iterable[str]:
    """Split prose into overlapping windows along natural line/word boundaries."""
    if len(text) <= chunk_size:
        yield text
        return

    step = max(1, chunk_size - chunk_overlap)
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(text_len, start + chunk_size)
        if end < text_len:
            newline_pos = text.rfind("\n", start + step // 2, end)
            space_pos = text.rfind(" ", start + step // 2, end)
            split_at = max(newline_pos, space_pos)
            if split_at > start:
                end = split_at

        piece = text[start:end].strip()
        if piece:
            yield piece
        if end >= text_len:
            break
        start = max(start + 1, end - chunk_overlap)


def _group_blocks_into_chunks(
    blocks: list[str], chunk_size: int, chunk_overlap: int
) -> list[str]:
    """Keep full curriculum/semester tables intact; keep course header boxes merged with syllabus text."""
    grouped: list[str] = []
    buffer = ""

    def flush_buffer() -> None:
        nonlocal buffer
        if buffer.strip():
            grouped.extend(_split_text_with_overlap(buffer.strip(), chunk_size, chunk_overlap))
            buffer = ""

    for blk in blocks:
        is_table = blk.lstrip().startswith("|")
        if is_table and buffer.strip() and len(buffer.strip()) <= 260:
            combined = f"{buffer.strip()}\n{blk}"
            if len(combined) <= max(chunk_size, 1750):
                grouped.append(combined)
                buffer = ""
                continue

        if (
            not is_table
            and grouped
            and ("| --- |" in grouped[-1] or grouped[-1].lstrip().startswith("|"))
            and len(blk.strip()) <= 160
        ):
            if re.match(r"^(TOTAL|\^|\*|Note:|For detailed)", blk.strip(), flags=re.I):
                grouped[-1] = f"{grouped[-1]}\n{blk.strip()}"
                continue

        if is_table:
            flush_buffer()
            if len(blk) <= max(chunk_size, 1750):
                grouped.append(blk)
            else:
                grouped.extend(_split_text_with_overlap(blk, max(chunk_size, 1400), chunk_overlap))
            continue

        # Start a fresh chunk at a new semester heading or new Course Code block
        if re.match(r"^(SEMESTER\s*[-–]?\s*(VIII|VII|VI|IV|V|III|II|I)\b|Course\s*Code\b)", blk.strip(), re.I):
            flush_buffer()

        candidate = f"{buffer}\n\n{blk}".strip() if buffer else blk
        if len(candidate) <= chunk_size:
            buffer = candidate
        else:
            flush_buffer()
            buffer = blk

    flush_buffer()
    return [g for g in grouped if len(re.sub(r"[^a-zA-Z0-9]+", "", g)) >= 25]


def extract_pdf_chunks(
    pdf_path: Path,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> tuple[list[TextChunk], dict]:
    """Parse all PDF pages in order, preserving semester & course context inside every chunk."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    doc = pymupdf.open(str(pdf_path))
    total_pages = len(doc)
    chunks: list[TextChunk] = []
    skipped_blank_pages = 0
    tables_extracted = 0

    active_semester = "Front Matter"
    active_course_code = ""
    active_course_title = ""
    active_section = "Front Matter"

    for page_idx in range(total_pages):
        pdf_page = page_idx + 1
        page = doc[page_idx]
        raw_text = page.get_text("text") or ""
        clean_full, doc_page = _clean_page_lines(raw_text, pdf_page)

        # Track section/semester/course on short divider pages (e.g. "SEMESTER – II")
        # For normal pages, update per-chunk in reading order so bottom-of-page courses don't leak upward.
        if len(clean_full) < MIN_PAGE_TEXT_CHARS:
            if clean_full:
                active_semester, active_course_code, active_course_title, active_section = _update_hierarchy(
                    clean_full, active_semester, active_course_code, active_course_title, active_section
                )
            skipped_blank_pages += 1
            continue

        blocks, doc_page_blocks = _assemble_structured_page_blocks(page, pdf_page)
        doc_page = doc_page or doc_page_blocks
        tables_extracted += sum(1 for b in blocks if b.lstrip().startswith("|"))

        page_chunks_text = _group_blocks_into_chunks(blocks, chunk_size, chunk_overlap)
        for sub_idx, piece in enumerate(page_chunks_text, start=1):
            active_semester, active_course_code, active_course_title, active_section = _update_hierarchy(
                piece, active_semester, active_course_code, active_course_title, active_section
            )
            section_label, compact_header = _format_context_header(
                pdf_page,
                doc_page,
                active_semester,
                active_course_code,
                active_course_title,
                active_section,
            )
            chunks.append(
                TextChunk(
                    chunk_id=f"p{pdf_page}_c{sub_idx}",
                    pdf_page=pdf_page,
                    doc_page=doc_page,
                    section=section_label,
                    text=f"{compact_header}\n{piece}",
                )
            )

    doc.close()
    stats = {
        "total_pdf_pages": total_pages,
        "indexed_pages": total_pages - skipped_blank_pages,
        "skipped_blank_pages": skipped_blank_pages,
        "tables_extracted": tables_extracted,
        "total_chunks": len(chunks),
    }
    return chunks, stats
