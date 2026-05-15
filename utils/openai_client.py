"""
OpenAI API helpers for The Muse.

Loads prompt templates and calls Chat Completions.
API key is read from the environment via utils.config.
"""

import json
import re

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI, RateLimitError

from utils.common import require_api_key
from utils.config import CHAT_MODEL, PROMPTS_DIR
from utils.errors import BriefGenerationError, ConfigurationError, MoodInterpretationError


def get_client() -> OpenAI:
    """Create an OpenAI client using OPENAI_API_KEY from the environment."""
    try:
        return OpenAI(api_key=require_api_key())
    except ConfigurationError:
        raise
    except Exception as exc:
        raise ConfigurationError(f"Could not initialize OpenAI client: {exc}") from exc


def load_prompt(name: str) -> str:
    """Read a prompt template file from prompts/ (e.g. 'mood_interpreter')."""
    path = PROMPTS_DIR / f"{name}.txt"
    if not path.exists():
        raise FileNotFoundError(f"Prompt not found: {path}")
    return path.read_text(encoding="utf-8")


def fill_prompt(template: str, **kwargs: str) -> str:
    """Replace {placeholders} in a prompt template with string values."""
    return template.format(**kwargs)


def parse_json_response(text: str) -> dict:
    """
    Parse JSON from the model response.
    Models sometimes wrap JSON in markdown fences — we strip those.
    """
    cleaned = (text or "").strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise BriefGenerationError(
            "The model returned invalid JSON. Try generating again."
        ) from exc


def chat_json(
    client: OpenAI,
    system_message: str,
    user_message: str,
    model: str | None = None,
    *,
    error_cls: type[Exception] = BriefGenerationError,
) -> dict:
    """
    Send a chat request and return parsed JSON from the assistant reply.

    Raises:
        error_cls: On API or JSON failures (subclass of MuseError).
    """
    model = model or CHAT_MODEL
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
            temperature=0.8,
        )
        content = response.choices[0].message.content or ""
        return parse_json_response(content)
    except BriefGenerationError as exc:
        raise error_cls(str(exc)) from exc
    except MoodInterpretationError:
        raise
    except RateLimitError as exc:
        raise error_cls(
            "OpenAI rate limit reached. Wait a moment and try again."
        ) from exc
    except APITimeoutError as exc:
        raise error_cls("OpenAI request timed out. Please try again.") from exc
    except APIConnectionError as exc:
        raise error_cls(
            "Could not connect to OpenAI. Check your internet connection."
        ) from exc
    except APIStatusError as exc:
        message = getattr(exc, "message", None) or str(exc)
        raise error_cls(f"OpenAI API error: {message}") from exc
    except Exception as exc:
        raise error_cls(f"Unexpected error: {exc}") from exc
