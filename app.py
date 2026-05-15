"""
The Muse — Streamlit app entry point.
"""

import streamlit as st

from ui.components import (
    render_empty_state,
    render_example_chips,
    render_footer,
    render_hero,
    render_input_panel,
    render_results,
)
from ui.loading import PIPELINE_STEPS, render_loading_block, run_with_status
from ui.styles import EDITORIAL_CSS
from utils import config  # noqa: F401
from utils.aesthetic_engine import (
    CreativeBrief,
    generate_creative_brief,
    interpret_mood,
)
from utils.common import normalize_optional, require_api_key
from utils.errors import (
    BriefGenerationError,
    ConfigurationError,
    ImageGenerationError,
    MoodInterpretationError,
    MuseError,
    PDFGenerationError,
)
from utils.image_generator import generate_image
from utils.pdf_generator import create_pdf


def inject_styles() -> None:
    st.markdown(f"<style>{EDITORIAL_CSS}</style>", unsafe_allow_html=True)


def api_ready() -> bool:
    try:
        require_api_key()
        return True
    except ConfigurationError as exc:
        st.error(str(exc))
        st.info("Copy `.env.example` to `.env` and add your `OPENAI_API_KEY`, then refresh.")
        return False


def show_error(exc: Exception) -> None:
    if isinstance(exc, ConfigurationError):
        st.error(str(exc))
    elif isinstance(exc, MoodInterpretationError):
        st.error(str(exc))
    elif isinstance(exc, BriefGenerationError):
        st.error(f"Could not write your brief: {exc}")
    elif isinstance(exc, PDFGenerationError):
        st.warning(f"Brief created, but PDF export failed: {exc}")
    elif isinstance(exc, MuseError):
        st.error(str(exc))
    else:
        st.error(f"Something unexpected happened: {exc}")


def run_pipeline(mood: str, favorite_book: str, music_vibe: str) -> tuple[CreativeBrief, str]:
    state: dict = {}

    def step_interpret():
        state["interpretation"] = interpret_mood(mood, favorite_book, music_vibe)
        return state["interpretation"]

    def step_brief():
        generated = generate_creative_brief(
            state["interpretation"],
            favorite_book=favorite_book,
            music_vibe=music_vibe,
        )
        state["brief"] = CreativeBrief.from_generated(
            generated,
            mood_description=mood,
            favorite_book=normalize_optional(favorite_book),
            music_vibe=normalize_optional(music_vibe),
            interpretation=state["interpretation"],
        )
        return state["brief"]

    def step_image():
        brief = state["brief"]
        if brief.image_prompt:
            try:
                brief.image_path = generate_image(brief.image_prompt)
            except ImageGenerationError:
                brief.image_path = ""
        return brief

    def step_pdf():
        brief = state["brief"]
        path = create_pdf(brief)
        brief.pdf_path = path
        state["pdf_path"] = path
        return path

    run_with_status(
        [
            (PIPELINE_STEPS[0][1], step_interpret),
            (PIPELINE_STEPS[1][1], step_brief),
            (PIPELINE_STEPS[4][1], step_image),
            (PIPELINE_STEPS[5][1], step_pdf),
        ],
        on_complete="Your brief is ready.",
    )
    return state["brief"], state.get("pdf_path", "")


def main() -> None:
    st.set_page_config(
        page_title="The Muse",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_styles()
    render_hero()

    if not api_ready():
        render_empty_state()
        render_footer()
        return

    # Row 1: inspiration + how it works (equal columns, top-aligned)
    col_inspire, col_help = st.columns(2, gap="large", vertical_alignment="top")
    with col_inspire:
        render_example_chips()
    with col_help:
        if "brief" not in st.session_state:
            render_empty_state()
        else:
            st.markdown(
                '<p class="muse-hint" style="margin-top:0.25rem;">'
                "Your latest brief appears below. Edit your mood and generate again to refresh.</p>",
                unsafe_allow_html=True,
            )

    # Row 2: full-width form
    mood, favorite_book, music_vibe, clicked = render_input_panel()

    if not clicked:
        if "brief" in st.session_state:
            st.markdown("---")
            render_results(st.session_state["brief"], st.session_state.get("pdf_path"))
        render_footer()
        return

    if not mood.strip():
        st.error("Please describe your mood before generating.")
        render_footer()
        return

    render_loading_block()

    try:
        brief, pdf_path = run_pipeline(
            mood.strip(),
            favorite_book.strip(),
            music_vibe.strip(),
        )
    except Exception as exc:
        show_error(exc)
        render_footer()
        return

    st.session_state["brief"] = brief
    st.session_state["pdf_path"] = pdf_path
    st.markdown("---")
    render_results(brief, pdf_path)
    render_footer()


if __name__ == "__main__":
    main()
