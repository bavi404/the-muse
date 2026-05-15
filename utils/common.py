"""
Reusable helpers shared across The Muse utilities.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from utils.config import OPENAI_API_KEY, OUTPUTS_DIR, PROJECT_ROOT
from utils.errors import ConfigurationError


def ensure_outputs_dir() -> Path:
    """Create outputs/ if needed and return its path."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUTS_DIR


def require_api_key() -> str:
    """Return the OpenAI API key or raise ConfigurationError."""
    key = (OPENAI_API_KEY or "").strip()
    if not key:
        raise ConfigurationError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return key


def normalize_optional(value: str, *, empty_label: str = "Not specified") -> str:
    """Strip whitespace; use a label when the field is empty."""
    cleaned = (value or "").strip()
    return cleaned if cleaned else empty_label


def quote_text(quote: dict[str, Any]) -> str:
    """Get quote body from either 'quote' or 'text' key."""
    return quote.get("quote") or quote.get("text") or ""


def safe_filename(title: str, *, max_len: int = 36) -> str:
    """Turn a title into a filesystem-safe slug."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", title).strip("_")
    return slug[:max_len] if slug else "brief"


def project_path(*parts: str) -> Path:
    """Build a path relative to the project root."""
    return PROJECT_ROOT.joinpath(*parts)
