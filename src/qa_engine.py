"""Backwards-compatible export of QA types from src.rag_engine."""

from src.rag_engine import LocalSyllabusAssistant, PromptStyle, QAResponse

__all__ = ["LocalSyllabusAssistant", "PromptStyle", "QAResponse"]
