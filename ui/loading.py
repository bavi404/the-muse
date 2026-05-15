"""Loading UI for The Muse."""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

import streamlit as st

T = TypeVar("T")

PIPELINE_STEPS = [
    ("interpret", "Collecting fragments of thought…"),
    ("brief", "Tracing lines of light and shadow…"),
    ("quotes", "Listening for the right words…"),
    ("palette", "Composing your palette…"),
    ("image", "Summoning the mood board…"),
    ("pdf", "Binding pages into your brief…"),
]


def render_loading_block() -> None:
    """Centered loader shown before status panel mounts."""
    st.markdown(
        """
        <div class="muse-loader-wrap">
            <div class="muse-loader"><span></span><span></span><span></span></div>
            <p class="muse-loader-text">The muse is thinking…</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def run_with_status(
    steps: list[tuple[str, Callable[[], T]]],
    *,
    on_complete: str = "Complete.",
) -> T:
    if not steps:
        raise ValueError("At least one step is required.")

    result: T | None = None
    with st.status(steps[0][0], expanded=True) as status:
        for i, (label, fn) in enumerate(steps):
            if i > 0:
                status.update(label=label)
            result = fn()
        status.update(label=on_complete, state="complete")

    return result  # type: ignore[return-value]
