from __future__ import annotations

from importlib.metadata import entry_points
from typing import Callable

_ClassifierFn = Callable[[str, object], dict]


def load_classifier_plugins() -> list[tuple[str, _ClassifierFn]]:
    """Return (name, fn) for every registered screensort.classifier entry point."""
    eps = entry_points(group="screensort.classifier")
    result: list[tuple[str, _ClassifierFn]] = []
    for ep in eps:
        try:
            fn = ep.load()
            result.append((ep.name, fn))
        except Exception:
            pass
    return result


def classify_with_plugins(ocr_text: str, cfg: object) -> dict | None:
    """Try each registered plugin in order. Return first non-None result."""
    for _name, fn in load_classifier_plugins():
        try:
            result = fn(ocr_text, cfg)
            if result:
                return result
        except Exception:
            continue
    return None
