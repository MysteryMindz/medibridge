"""No default model, automatic calls, or secrets in browser-facing status."""
import os
from .gemini import GeminiExtractor
from .rules import RulesSelector


def build_extractor():
    key = (os.environ.get("MEDIBRIDGE_GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY", "")).strip()
    model = os.environ.get("MEDIBRIDGE_GEMINI_MODEL", "").strip()
    if not key or not model:
        return None
    try:
        return GeminiExtractor(key, model)
    except ValueError:
        return None  # A typo must not disable the manual reviewer workflow.


def build_selector():
    path = os.environ.get("MEDIBRIDGE_REVIEWED_SELECTOR")
    if path:
        from .local_selector import reviewed_cache
        try:
            return reviewed_cache(path)
        except (OSError, ValueError):
            pass
    return RulesSelector()
