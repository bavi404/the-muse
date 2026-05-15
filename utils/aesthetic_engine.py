"""
Aesthetic Engine for The Muse.

Core responsibility: interpret user mood inputs into structured aesthetic
signals (literary themes, tone, season, style, palette direction, motifs).

Also orchestrates the full creative-brief pipeline (quotes, image, PDF inputs).
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from utils.common import normalize_optional, quote_text
from utils.config import CHAT_MODEL, DATA_DIR
from utils.errors import BriefGenerationError, MoodInterpretationError
from utils.errors import ImageGenerationError
from utils.image_generator import generate_image
from utils.openai_client import chat_json, fill_prompt, get_client, load_prompt

INTERPRET_MODEL = CHAT_MODEL


def _curator_system(extra: str = "") -> str:
    """Load the literary curator system prompt from prompts/."""
    base = load_prompt("literary_curator_system").strip()
    if extra:
        return f"{base}\n\n{extra}"
    return base


@dataclass
class MoodInterpretation:
    """
    Structured aesthetic inference from user mood inputs.

    Example:
        interpret_mood("Day6 lyrics + Rory Gilmore autumn")
        → tone, season, style, palette_direction, motifs, literary_themes
    """

    literary_themes: list[str] = field(default_factory=list)
    tone: str = ""
    season: str = ""
    style: str = ""
    palette_direction: str = ""
    motifs: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MoodInterpretation":
        """Build from OpenAI JSON response with safe defaults."""
        return cls(
            literary_themes=data.get("literary_themes", []) or [],
            tone=data.get("tone", ""),
            season=data.get("season", ""),
            style=data.get("style", ""),
            palette_direction=data.get("palette_direction", ""),
            motifs=data.get("motifs", []) or [],
        )

    def to_dict(self) -> dict[str, Any]:
        """Return the interpretation as a plain dictionary."""
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        """Return pretty-printed JSON string."""
        return json.dumps(self.to_dict(), indent=indent)

    def summary(self) -> str:
        """Short prose summary for downstream prompts."""
        themes = ", ".join(self.literary_themes) if self.literary_themes else "general"
        motif_sample = ", ".join(self.motifs[:3]) if self.motifs else "atmospheric details"
        return (
            f"A {self.tone} aesthetic rooted in {themes}, "
            f"set in a {self.season} atmosphere with {self.style} styling. "
            f"Colors lean toward {self.palette_direction}. "
            f"Key motifs include {motif_sample}."
        )


@dataclass
class GeneratedCreativeBrief:
    """
    Text creative brief from interpreted mood.

    Returned by generate_creative_brief() as a dict with the same keys.
    """

    title: str = ""
    creative_direction: str = ""
    palette: list[str] = field(default_factory=list)
    quotes: list[dict] = field(default_factory=list)
    visual_motifs: list[str] = field(default_factory=list)
    image_prompt: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GeneratedCreativeBrief":
        """Build from OpenAI JSON; accepts legacy color_palette key."""
        palette = data.get("palette") or data.get("color_palette") or []
        return cls(
            title=data.get("title", ""),
            creative_direction=data.get("creative_direction", ""),
            palette=palette[:5],
            quotes=data.get("quotes", [])[:3],
            visual_motifs=data.get("visual_motifs", []),
            image_prompt=data.get("image_prompt", ""),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CreativeBrief:
    """Full creative brief after the complete generation pipeline (includes image path)."""

    mood_description: str
    favorite_book: str
    music_vibe: str
    interpretation: MoodInterpretation | None = None
    mood_summary: str = ""
    title: str = ""
    creative_direction: str = ""
    color_palette: list[str] = field(default_factory=list)
    visual_motifs: list[str] = field(default_factory=list)
    image_prompt: str = ""
    quotes: list[dict] = field(default_factory=list)
    image_path: str = ""
    pdf_path: str = ""

    @classmethod
    def from_generated(
        cls,
        generated: GeneratedCreativeBrief | dict[str, Any],
        mood_description: str,
        favorite_book: str,
        music_vibe: str,
        interpretation: MoodInterpretation | None = None,
    ) -> "CreativeBrief":
        """Map generate_creative_brief() output into a CreativeBrief."""
        if isinstance(generated, dict):
            generated = GeneratedCreativeBrief.from_dict(generated)
        return cls(
            mood_description=mood_description,
            favorite_book=favorite_book,
            music_vibe=music_vibe,
            interpretation=interpretation,
            mood_summary=interpretation.summary() if interpretation else "",
            title=generated.title,
            creative_direction=generated.creative_direction,
            color_palette=generated.palette,
            visual_motifs=generated.visual_motifs,
            image_prompt=generated.image_prompt,
            quotes=generated.quotes,
        )


def interpret_mood(
    mood_description: str,
    favorite_book: str = "",
    music_vibe: str = "",
    model: str = INTERPRET_MODEL,
) -> MoodInterpretation:
    """
    Interpret user mood inputs via OpenAI and return structured JSON fields.

    Args:
        mood_description: Free-text mood (e.g. "Day6 lyrics + Rory Gilmore autumn")
        favorite_book: Optional literary anchor
        music_vibe: Optional sonic anchor
        model: OpenAI chat model name

    Returns:
        MoodInterpretation with literary_themes, tone, season, style,
        palette_direction, and motifs.

    Example:
        >>> result = interpret_mood("Day6 lyrics + Rory Gilmore autumn")
        >>> result.tone
        'melancholic intellectual warmth'
    """
    mood_description = mood_description.strip()
    if not mood_description:
        raise MoodInterpretationError("Please describe your mood before generating.")

    favorite_book = normalize_optional(favorite_book)
    music_vibe = normalize_optional(music_vibe)

    template = load_prompt("mood_interpreter")
    user_message = fill_prompt(
        template,
        mood_description=mood_description,
        favorite_book=favorite_book,
        music_vibe=music_vibe,
    )

    client = get_client()
    data = chat_json(
        client,
        system_message=_curator_system(
            "Interpret the mood inputs. Respond only with valid JSON matching the requested schema."
        ),
        user_message=user_message,
        model=model,
        error_cls=MoodInterpretationError,
    )

    return MoodInterpretation.from_dict(data)


def _load_json(filename: str) -> list:
    """Load a JSON array from the data/ folder."""
    path = DATA_DIR / filename
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _format_sample_quotes(quotes: list, limit: int = 8) -> str:
    lines = []
    for q in quotes[:limit]:
        text = quote_text(q)
        author = q.get("author", "Unknown")
        themes = ", ".join(q.get("themes", []))
        moods = ", ".join(q.get("moods", []))
        meta = f" [themes: {themes}; moods: {moods}]" if themes or moods else ""
        lines.append(f'- "{text}" — {author}{meta}')
    return "\n".join(lines)


def _format_sample_palettes(palettes: list) -> str:
    lines = []
    for p in palettes:
        colors = ", ".join(p["colors"])
        lines.append(f'- {p["name"]}: {colors}')
    return "\n".join(lines)


def _format_interpretation(interp: MoodInterpretation | dict[str, Any]) -> str:
    """Format interpretation for injection into downstream prompts."""
    if isinstance(interp, MoodInterpretation):
        return json.dumps(interp.to_dict(), indent=2)
    return json.dumps(interp, indent=2)


def _normalize_interpretation(
    interpreted_mood: MoodInterpretation | dict[str, Any],
) -> MoodInterpretation:
    """Accept MoodInterpretation or raw JSON dict from interpret_mood()."""
    if isinstance(interpreted_mood, MoodInterpretation):
        return interpreted_mood
    return MoodInterpretation.from_dict(interpreted_mood)


def generate_creative_brief(
    interpreted_mood: MoodInterpretation | dict[str, Any],
    favorite_book: str = "",
    music_vibe: str = "",
    model: str = INTERPRET_MODEL,
) -> dict[str, Any]:
    """
    Generate a literary, cinematic creative brief from interpreted mood JSON.

    Args:
        interpreted_mood: Output of interpret_mood() — MoodInterpretation or dict
        favorite_book: Optional literary anchor
        music_vibe: Optional sonic anchor
        model: OpenAI chat model name

    Returns:
        dict with keys: title, creative_direction, palette, quotes,
        visual_motifs, image_prompt

    Example:
        mood = interpret_mood("Day6 lyrics + Rory Gilmore autumn")
        brief = generate_creative_brief(mood, favorite_book="Norwegian Wood")
    """
    interpretation = _normalize_interpretation(interpreted_mood)
    favorite_book = normalize_optional(favorite_book)
    music_vibe = normalize_optional(music_vibe)

    template = load_prompt("creative_brief_generator")
    user_message = fill_prompt(
        template,
        interpreted_mood=_format_interpretation(interpretation),
        favorite_book=favorite_book,
        music_vibe=music_vibe,
        sample_palettes=_format_sample_palettes(_load_json("palettes.json")),
        sample_quotes=_format_sample_quotes(_load_json("quotes.json")),
    )

    client = get_client()
    data = chat_json(
        client,
        system_message=_curator_system(
            "Generate the full creative brief. Respond only with valid JSON."
        ),
        user_message=user_message,
        model=model,
        error_cls=BriefGenerationError,
    )

    return GeneratedCreativeBrief.from_dict(data).to_dict()


def generate_brief(
    mood_description: str,
    favorite_book: str = "",
    music_vibe: str = "",
) -> CreativeBrief:
    """
    Run the full generation pipeline and return a CreativeBrief.

    Steps:
    1. Interpret mood → structured aesthetic JSON (interpret_mood)
    2. Generate title, direction, hex palette, image prompt
    3. Select 3 literary quotes
    4. Generate and save DALL-E image
    """
    mood_description = mood_description.strip()
    if not mood_description:
        raise MoodInterpretationError("Please describe your mood before generating.")

    favorite_book = normalize_optional(favorite_book)
    music_vibe = normalize_optional(music_vibe)

    # Step 1: structured mood interpretation
    interpretation = interpret_mood(
        mood_description=mood_description,
        favorite_book=favorite_book,
        music_vibe=music_vibe,
    )

    # Step 2: literary creative brief (title, palette, quotes, image prompt)
    generated = generate_creative_brief(
        interpreted_mood=interpretation,
        favorite_book=favorite_book,
        music_vibe=music_vibe,
    )
    brief = CreativeBrief.from_generated(
        generated,
        mood_description=mood_description,
        favorite_book=favorite_book,
        music_vibe=music_vibe,
        interpretation=interpretation,
    )

    # Step 3: DALL-E image (saved to outputs/)
    if brief.image_prompt:
        try:
            brief.image_path = generate_image(brief.image_prompt)
        except ImageGenerationError:
            # Brief text is still usable if image generation fails
            brief.image_path = ""

    return brief
