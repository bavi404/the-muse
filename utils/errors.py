"""
Custom exceptions for The Muse.
"""


class MuseError(Exception):
    """Base exception for The Muse application."""


class ConfigurationError(MuseError):
    """Missing or invalid configuration (e.g. API key)."""


class MoodInterpretationError(MuseError):
    """Failed to interpret user mood inputs."""


class BriefGenerationError(MuseError):
    """Failed to generate the creative brief text."""


class PDFGenerationError(MuseError):
    """Failed to build or save the PDF."""


class ImageGenerationError(MuseError):
    """Failed to generate or save a DALL·E image."""
