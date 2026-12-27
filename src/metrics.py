"""System telemetry, memory measurement, and evaluation helper utilities."""

from __future__ import annotations

import json
import urllib.request
from typing import Any

import psutil

from src.config import OLLAMA_HOST


def get_process_memory_mb() -> float:
    """Return current Python process RSS memory in megabytes."""
    proc = psutil.Process()
    return round(proc.memory_info().rss / (1024 * 1024), 2)


def get_ollama_memory_info(host: str = OLLAMA_HOST) -> dict[str, Any]:
    """Query Ollama /api/ps to inspect loaded model memory (RAM and VRAM)."""
    url = f"{host.rstrip('/')}/api/ps"
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(url, timeout=3) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        models = payload.get("models", [])
        total_bytes = sum(m.get("size", 0) for m in models)
        vram_bytes = sum(m.get("size_vram", 0) for m in models)
        return {
            "ollama_running": True,
            "loaded_models": [m.get("name") for m in models],
            "ollama_total_mb": round(total_bytes / (1024 * 1024), 2),
            "ollama_vram_mb": round(vram_bytes / (1024 * 1024), 2),
            "ollama_ram_mb": round((total_bytes - vram_bytes) / (1024 * 1024), 2),
        }
    except Exception:
        return {
            "ollama_running": False,
            "loaded_models": [],
            "ollama_total_mb": 0.0,
            "ollama_vram_mb": 0.0,
            "ollama_ram_mb": 0.0,
        }


def get_ollama_process_rss_mb() -> float:
    """Sum RSS of running Ollama processes via psutil as a cross-check/fallback."""
    total = 0
    for proc in psutil.process_iter(["name", "memory_info"]):
        try:
            name = (proc.info.get("name") or "").lower()
            if "ollama" in name and proc.info.get("memory_info") is not None:
                total += proc.info["memory_info"].rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return round(total / (1024 * 1024), 2)


def get_total_memory_snapshot(host: str = OLLAMA_HOST) -> dict[str, Any]:
    """Return combined Python app RSS + Ollama model/runner footprint."""
    app_mb = get_process_memory_mb()
    ollama_info = get_ollama_memory_info(host)
    ollama_psutil_mb = get_ollama_process_rss_mb()
    effective_ollama_mb = max(ollama_info["ollama_total_mb"], ollama_psutil_mb)
    return {
        "app_rss_mb": app_mb,
        **ollama_info,
        "ollama_psutil_rss_mb": ollama_psutil_mb,
        "combined_mb": round(app_mb + effective_ollama_mb, 2),
    }
