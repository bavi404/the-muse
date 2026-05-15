"""Reusable UI components for The Muse."""

import html
from pathlib import Path

import streamlit as st

from utils.aesthetic_engine import CreativeBrief, MoodInterpretation
from utils.common import quote_text

EXAMPLE_MOODS = [
    ("Autumn study", "Day6 lyrics + Rory Gilmore autumn"),
    ("Neon solitude", "neon rain, Murakami loneliness, jazz at 2am"),
    ("Moor & grief", "Wuthering Heights moor, candlelight, grief"),
    ("Soft academia", "soft academia, coffee rings, Sylvia Plath"),
]


def _esc(text: str) -> str:
    return html.escape(text or "")


def render_hero() -> None:
    st.markdown(
        """
        <div class="muse-hero-panel">
            <p class="muse-eyebrow">Literary aesthetic curator</p>
            <p class="muse-brand" role="heading" aria-level="1">The Muse</p>
            <p class="muse-tagline">where mood becomes a creative brief</p>
            <div class="muse-hero-stats">
                <div>
                    <div class="muse-stat-num">01</div>
                    <div class="muse-stat-label">Interpret mood</div>
                </div>
                <div>
                    <div class="muse-stat-num">02</div>
                    <div class="muse-stat-label">Write brief</div>
                </div>
                <div>
                    <div class="muse-stat-num">03</div>
                    <div class="muse-stat-label">Image & PDF</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_example_chips() -> None:
    with st.container(border=True):
        st.markdown('<p class="muse-card-label">Inspiration</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="muse-hint">Click an example to fill the mood field.</p>',
            unsafe_allow_html=True,
        )
        row1 = st.columns(2, gap="small")
        row2 = st.columns(2, gap="small")
        slots = [row1[0], row1[1], row2[0], row2[1]]

        for slot, (label, full_mood) in zip(slots, EXAMPLE_MOODS):
            with slot:
                if st.button(f"✦ {label}", key=f"ex_{label}", type="secondary", use_container_width=True):
                    st.session_state["mood_prefill"] = full_mood
                    st.rerun()
                st.markdown(
                    f'<p class="muse-example-caption">{_esc(full_mood)}</p>',
                    unsafe_allow_html=True,
                )


def render_input_panel() -> tuple[str, str, str, bool]:
    prefill = st.session_state.get("mood_prefill", "")

    with st.container(border=True):
        st.markdown('<p class="muse-card-label">Begin your brief</p>', unsafe_allow_html=True)
        mood = st.text_area(
            "Describe your mood",
            value=prefill,
            placeholder="A feeling, a book, a song, a season — be specific and sensory…",
            height=140,
            key="mood_input",
        )
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            favorite_book = st.text_input("Favorite book", placeholder="e.g. Normal People")
        with c2:
            music_vibe = st.text_input("Music vibe", placeholder="e.g. melancholic indie")
        generate_clicked = st.button(
            "✦  Generate creative brief",
            type="primary",
            use_container_width=True,
        )

    return mood, favorite_book, music_vibe, generate_clicked


def _meta_pills(brief: CreativeBrief) -> str:
    interp: MoodInterpretation | None = brief.interpretation
    if not interp:
        return ""
    pills = []
    for val in (interp.tone, interp.season, interp.style):
        if val:
            pills.append(f'<span class="muse-meta-pill">{_esc(val)}</span>')
    if not pills:
        return ""
    return f'<div class="muse-meta-row">{"".join(pills)}</div>'


def render_palette_strip(colors: list[str]) -> None:
    if not colors:
        st.markdown('<p class="muse-note">No palette generated.</p>', unsafe_allow_html=True)
        return
    swatches = "".join(
        f'<div class="swatch" style="background:{_esc(h)};"><span class="hex">{_esc(h)}</span></div>'
        for h in colors[:5]
    )
    st.markdown(f'<div class="palette-strip">{swatches}</div>', unsafe_allow_html=True)


def render_quote_cards(quotes: list[dict]) -> None:
    if not quotes:
        st.markdown('<p class="muse-note">No quotes generated.</p>', unsafe_allow_html=True)
        return
    for i, q in enumerate(quotes, 1):
        text = quote_text(q)
        author = _esc(q.get("author", "Unknown"))
        book = _esc(q.get("book", ""))
        meta = f"— {author}" + (f", <em>{book}</em>" if book else "")
        st.markdown(
            f"""
            <div class="muse-quote-card">
                <p class="muse-quote-num">0{i}</p>
                <p class="muse-quote-text">"{_esc(text)}"</p>
                <p class="muse-quote-meta">{meta}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_motif_tags(motifs: list[str]) -> None:
    if not motifs:
        st.markdown('<p class="muse-note">No motifs generated.</p>', unsafe_allow_html=True)
        return
    tags = "".join(f'<span class="muse-motif-tag">{_esc(m)}</span>' for m in motifs)
    st.markdown(f'<div class="muse-motif-wrap">{tags}</div>', unsafe_allow_html=True)


def render_results_header(brief: CreativeBrief) -> None:
    st.markdown(
        f"""
        <div class="muse-results-header">
            <p class="muse-result-ribbon">✦ &nbsp; Your creative brief is ready &nbsp; ✦</p>
            <p class="muse-brief-title">{_esc(brief.title)}</p>
            {_meta_pills(brief)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_results(brief: CreativeBrief, pdf_path: str | None) -> None:
    render_results_header(brief)

    col_main, col_visual = st.columns(2, gap="large", vertical_alignment="top")

    with col_main:
        with st.container(border=True):
            st.markdown('<p class="muse-section-label">Creative direction</p>', unsafe_allow_html=True)
            st.markdown(f'<p class="muse-prose">{_esc(brief.creative_direction)}</p>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<p class="muse-section-label">Literary quotes</p>', unsafe_allow_html=True)
            render_quote_cards(brief.quotes)

        with st.container(border=True):
            st.markdown('<p class="muse-section-label">Visual motifs</p>', unsafe_allow_html=True)
            render_motif_tags(brief.visual_motifs)

    with col_visual:
        with st.container(border=True):
            st.markdown('<p class="muse-section-label">Mood board</p>', unsafe_allow_html=True)
            if brief.image_path and Path(brief.image_path).exists():
                st.image(brief.image_path, use_container_width=True)
                st.markdown('<p class="muse-image-caption">DALL·E · cinematic still</p>', unsafe_allow_html=True)
            else:
                st.markdown('<p class="muse-note">Image unavailable — written brief is complete.</p>', unsafe_allow_html=True)

            st.markdown('<p class="muse-section-label" style="margin-top:1.25rem">Palette</p>', unsafe_allow_html=True)
            render_palette_strip(brief.color_palette)

        if pdf_path and Path(pdf_path).exists():
            with open(pdf_path, "rb") as f:
                st.download_button(
                    "↓  Download PDF brief",
                    data=f.read(),
                    file_name=Path(pdf_path).name,
                    mime="application/pdf",
                    use_container_width=True,
                )


def render_empty_state() -> None:
    with st.container(border=True):
        st.markdown('<p class="muse-card-label">How it works</p>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="muse-steps">
                <div class="muse-step">
                    <div class="muse-step-n">1</div>
                    <p class="muse-step-t">Describe your mood — literature, music, weather, texture.</p>
                </div>
                <div class="muse-step">
                    <div class="muse-step-n">2</div>
                    <p class="muse-step-t">AI curates palette, quotes, and creative direction.</p>
                </div>
                <div class="muse-step">
                    <div class="muse-step-n">3</div>
                    <p class="muse-step-t">Download a mood board image and editorial PDF.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer() -> None:
    st.markdown('<p class="muse-footer">The Muse · literary creative briefs</p>', unsafe_allow_html=True)
