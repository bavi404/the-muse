"""
PDF generator for The Muse — minimal editorial magazine aesthetic.

Exports creative briefs to outputs/ with typography-focused layout.
"""

from __future__ import annotations

import xml.sax.saxutils as xml_escape
from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from utils.aesthetic_engine import CreativeBrief
from utils.common import ensure_outputs_dir, quote_text, safe_filename
from utils.config import OUTPUTS_DIR
from utils.errors import PDFGenerationError

# Editorial palette
INK = colors.HexColor("#2c2825")
MUTED = colors.HexColor("#8a847c")
RULE = colors.HexColor("#d9d4cc")
PAPER = colors.HexColor("#faf9f7")

PAGE_WIDTH, PAGE_HEIGHT = letter
MARGIN = 0.95 * inch
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN


def _esc(text: str) -> str:
    """Escape text for ReportLab Paragraph markup."""
    return xml_escape.escape(text or "")


def _hex_color(hex_str: str) -> colors.Color:
    """Convert '#RRGGBB' to a ReportLab color."""
    hex_str = (hex_str or "").lstrip("#")
    if len(hex_str) != 6:
        return colors.HexColor("#cccccc")
    r = int(hex_str[0:2], 16) / 255.0
    g = int(hex_str[2:4], 16) / 255.0
    b = int(hex_str[4:6], 16) / 255.0
    return colors.Color(r, g, b)


def _build_styles() -> dict[str, ParagraphStyle]:
    """Editorial type styles — serif display, clean sans labels."""
    base = getSampleStyleSheet()

    return {
        "kicker": ParagraphStyle(
            "Kicker",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7,
            leading=9,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "title": ParagraphStyle(
            "Title",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=28,
            leading=32,
            textColor=INK,
            alignment=TA_CENTER,
            spaceAfter=20,
        ),
        "section": ParagraphStyle(
            "Section",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7,
            leading=9,
            textColor=MUTED,
            alignment=TA_LEFT,
            spaceBefore=22,
            spaceAfter=10,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=11,
            leading=17,
            textColor=INK,
            alignment=TA_LEFT,
            spaceAfter=6,
        ),
        "motif": ParagraphStyle(
            "Motif",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10,
            leading=15,
            textColor=INK,
            alignment=TA_LEFT,
            leftIndent=14,
            spaceAfter=4,
        ),
        "quote": ParagraphStyle(
            "Quote",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=11,
            leading=16,
            textColor=INK,
            alignment=TA_LEFT,
            leftIndent=18,
            rightIndent=12,
            spaceAfter=6,
        ),
        "attribution": ParagraphStyle(
            "Attribution",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=11,
            textColor=MUTED,
            alignment=TA_LEFT,
            leftIndent=18,
            spaceAfter=14,
        ),
        "hex_label": ParagraphStyle(
            "HexLabel",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=6.5,
            leading=8,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
    }


def _horizontal_rule() -> Table:
    """Thin editorial divider."""
    rule = Table([[""]], colWidths=[CONTENT_WIDTH], rowHeights=[0.5])
    rule.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), RULE),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return rule


def _section_heading(label: str, styles: dict[str, ParagraphStyle]) -> list:
    """Uppercase section label."""
    return [
        Paragraph(label.upper(), styles["section"]),
    ]


def _palette_table(
    palette: list[str],
    styles: dict[str, ParagraphStyle],
) -> Table | Spacer:
    """Row of color swatches with hex codes beneath."""
    if not palette:
        return Spacer(1, 0.1 * inch)

    swatch_w = min(1.05 * inch, CONTENT_WIDTH / max(len(palette[:5]), 1) - 0.08 * inch)
    swatch_h = 0.7 * inch

    swatch_row = []
    hex_row = []
    for hex_code in palette[:5]:
        swatch_row.append(
            Table(
                [[""]],
                colWidths=[swatch_w],
                rowHeights=[swatch_h],
                style=TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), _hex_color(hex_code)),
                        ("BOX", (0, 0), (-1, -1), 0.25, RULE),
                    ]
                ),
            )
        )
        hex_row.append(Paragraph(_esc(hex_code), styles["hex_label"]))

    table = Table(
        [swatch_row, hex_row],
        colWidths=[swatch_w + 0.06 * inch] * len(swatch_row),
    )
    table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def _scaled_image(image_path: str) -> Image | None:
    """Fit image to content width with editorial frame proportions."""
    path = Path(image_path)
    if not path.exists():
        return None

    img = Image(str(path))
    max_w = CONTENT_WIDTH
    max_h = 4.75 * inch

    ratio = img.imageWidth / img.imageHeight if img.imageHeight else 1
    w, h = float(img.imageWidth), float(img.imageHeight)

    # Scale down to fit box
    scale = min(max_w / w, max_h / h, 1.0)
    img.drawWidth = w * scale
    img.drawHeight = h * scale
    return img


def _build_story(brief: CreativeBrief, styles: dict[str, ParagraphStyle]) -> list:
    """Assemble all PDF flowables in editorial order."""
    story: list = []

    # Masthead
    story.append(Paragraph("THE MUSE · CREATIVE BRIEF", styles["kicker"]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(_horizontal_rule())
    story.append(Spacer(1, 0.35 * inch))

    # Title
    story.append(Paragraph(_esc(brief.title or "Untitled"), styles["title"]))
    story.append(_horizontal_rule())
    story.append(Spacer(1, 0.3 * inch))

    # Creative direction
    story.extend(_section_heading("Creative Direction", styles))
    story.append(
        Paragraph(_esc(brief.creative_direction or "—"), styles["body"])
    )

    # Color palette
    story.extend(_section_heading("Color Palette", styles))
    palette_block = _palette_table(brief.color_palette, styles)
    if isinstance(palette_block, Table):
        story.append(palette_block)
    else:
        story.append(palette_block)
    story.append(Spacer(1, 0.15 * inch))

    # Literary quotes
    story.extend(_section_heading("Literary Quotes", styles))
    if brief.quotes:
        for quote in brief.quotes:
            text = quote_text(quote)
            author = quote.get("author", "Unknown")
            book = quote.get("book", "")
            attribution = f"— {_esc(author)}"
            if book:
                attribution += f", <i>{_esc(book)}</i>"

            story.append(Paragraph(f"“{_esc(text)}”", styles["quote"]))
            story.append(Paragraph(attribution, styles["attribution"]))
    else:
        story.append(Paragraph("—", styles["body"]))

    # Visual motifs
    story.extend(_section_heading("Visual Motifs", styles))
    if brief.visual_motifs:
        for motif in brief.visual_motifs:
            story.append(Paragraph(f"·  {_esc(motif)}", styles["motif"]))
    else:
        story.append(Paragraph("—", styles["body"]))

    # Generated image
    story.extend(_section_heading("Mood Board", styles))
    if brief.image_path:
        img = _scaled_image(brief.image_path)
        if img:
            # Center image in a single-cell table
            frame = Table([[img]], colWidths=[CONTENT_WIDTH])
            frame.setStyle(
                TableStyle(
                    [
                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ("BOX", (0, 0), (-1, -1), 0.25, RULE),
                        ("TOPPADDING", (0, 0), (-1, -1), 8),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ]
                )
            )
            story.append(frame)
        else:
            story.append(Paragraph("Image unavailable.", styles["body"]))
    else:
        story.append(Paragraph("No image generated.", styles["body"]))

    story.append(Spacer(1, 0.4 * inch))
    story.append(_horizontal_rule())
    story.append(Spacer(1, 0.12 * inch))
    story.append(
        Paragraph(
            datetime.now().strftime("%B %d, %Y").upper(),
            styles["kicker"],
        )
    )

    return story


def _output_path(title: str) -> Path:
    """Build a timestamped path under outputs/."""
    ensure_outputs_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = safe_filename(title)
    filename = f"creative_brief_{slug}_{timestamp}.pdf"
    return OUTPUTS_DIR / filename


def generate_pdf(
    title: str,
    creative_direction: str,
    palette: list[str],
    quotes: list[dict[str, Any]],
    visual_motifs: list[str],
    image_path: str = "",
    *,
    mood_description: str = "",
    favorite_book: str = "",
    music_vibe: str = "",
) -> str:
    """
    Generate an editorial creative-brief PDF and return the file path.

    Args:
        title: Generated aesthetic title
        creative_direction: Main prose brief
        palette: List of hex color strings
        quotes: Literary quote dicts (quote/text, author, book)
        visual_motifs: Visual motif strings
        image_path: Local path to generated mood-board image
        mood_description, favorite_book, music_vibe: Optional metadata (stored on brief)

    Returns:
        Absolute path to the saved PDF in outputs/
    """
    brief = CreativeBrief(
        mood_description=mood_description,
        favorite_book=favorite_book,
        music_vibe=music_vibe,
        title=title,
        creative_direction=creative_direction,
        color_palette=palette[:5],
        quotes=quotes,
        visual_motifs=visual_motifs,
        image_path=image_path,
    )
    return create_pdf(brief)


def create_pdf(brief: CreativeBrief) -> str:
    """
    Build a minimal editorial PDF from a CreativeBrief.

    Includes: title, creative direction, palette, quotes, motifs, image.
    Saves to outputs/ and returns the file path.
    """
    pdf_path = _output_path(brief.title or "brief")
    styles = _build_styles()

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title=brief.title or "The Muse Creative Brief",
        author="The Muse",
    )

    def _on_page(canvas, _doc):
        """Light paper tint and footer page number."""
        canvas.saveState()
        canvas.setFillColor(PAPER)
        canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 7)
        canvas.drawCentredString(
            PAGE_WIDTH / 2,
            0.55 * inch,
            str(canvas.getPageNumber()),
        )
        canvas.restoreState()

    try:
        doc.build(_build_story(brief, styles), onFirstPage=_on_page, onLaterPages=_on_page)
    except Exception as exc:
        raise PDFGenerationError(f"Failed to build PDF: {exc}") from exc

    return str(pdf_path)
