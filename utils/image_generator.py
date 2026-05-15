"""
OpenAI DALL-E image generation for The Muse.

Generates cinematic editorial images and saves them under outputs/.
"""

from datetime import datetime
from pathlib import Path

import requests
from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI, RateLimitError

from utils.common import ensure_outputs_dir
from utils.config import DALLE_MODEL, OUTPUTS_DIR
from utils.errors import ImageGenerationError
from utils.openai_client import get_client

DALLE_SIZE = "1024x1024"
DALLE_QUALITY = "standard"

# Appended to every prompt for a consistent Muse visual language
STYLE_SUFFIX = (
    "Cinematic editorial photography, dreamy atmosphere, textured photography, "
    "literary mood, soft natural light, shallow depth of field, film grain, "
    "no text, no words, no logos, no watermarks."
)


def _enhance_prompt(prompt: str) -> str:
    """
    Wrap the user prompt with The Muse's visual style direction.
    DALL-E 3 accepts up to 4000 characters; we trim if needed.
    """
    prompt = prompt.strip()
    if not prompt:
        raise ImageGenerationError("Image prompt cannot be empty.")

    full_prompt = f"{prompt.rstrip('.')}. {STYLE_SUFFIX}"
    if len(full_prompt) > 4000:
        # Keep room for style suffix
        max_user_len = 4000 - len(STYLE_SUFFIX) - 2
        prompt = prompt[:max_user_len].rstrip()
        full_prompt = f"{prompt}. {STYLE_SUFFIX}"

    return full_prompt


def _save_image_from_url(url: str, prefix: str = "muse") -> str:
    """Download image bytes from a temporary OpenAI URL and save to outputs/."""
    ensure_outputs_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = OUTPUTS_DIR / f"{prefix}_{timestamp}.png"

    try:
        response = requests.get(url, timeout=90)
        response.raise_for_status()
    except requests.Timeout as exc:
        raise ImageGenerationError(
            "Timed out while downloading the generated image."
        ) from exc
    except requests.RequestException as exc:
        raise ImageGenerationError(
            f"Failed to download the generated image: {exc}"
        ) from exc

    if not response.content:
        raise ImageGenerationError("Downloaded image file was empty.")

    file_path.write_bytes(response.content)
    return str(file_path)


def _request_image_url(client: OpenAI, prompt: str) -> str:
    """Call DALL-E and return the hosted image URL."""
    try:
        response = client.images.generate(
            model=DALLE_MODEL,
            prompt=prompt,
            size=DALLE_SIZE,
            quality=DALLE_QUALITY,
            n=1,
        )
    except RateLimitError as exc:
        raise ImageGenerationError(
            "OpenAI rate limit reached. Wait a moment and try again."
        ) from exc
    except APITimeoutError as exc:
        raise ImageGenerationError(
            "OpenAI request timed out. Please try again."
        ) from exc
    except APIConnectionError as exc:
        raise ImageGenerationError(
            "Could not connect to OpenAI. Check your internet connection."
        ) from exc
    except APIStatusError as exc:
        message = getattr(exc, "message", None) or str(exc)
        raise ImageGenerationError(f"OpenAI API error: {message}") from exc
    except Exception as exc:
        raise ImageGenerationError(
            f"Unexpected error during image generation: {exc}"
        ) from exc

    if not response.data:
        raise ImageGenerationError("OpenAI returned no image data.")

    image_url = response.data[0].url
    if not image_url:
        raise ImageGenerationError("OpenAI returned an empty image URL.")

    return image_url


def generate_image(
    prompt: str,
    *,
    client: OpenAI | None = None,
    prefix: str = "muse",
) -> str:
    """
    Generate an image with DALL-E 3, save it locally, and return the file path.

    Args:
        prompt: Scene description (style suffix is applied automatically).
        client: Optional pre-built OpenAI client (creates one if omitted).
        prefix: Filename prefix under outputs/.

    Returns:
        Absolute path to the saved PNG in outputs/.

    Raises:
        ImageGenerationError: On API, network, or save failures.
    """
    enhanced_prompt = _enhance_prompt(prompt)

    try:
        client = client or get_client()
    except ValueError as exc:
        raise ImageGenerationError(str(exc)) from exc

    image_url = _request_image_url(client, enhanced_prompt)
    return _save_image_from_url(image_url, prefix=prefix)
