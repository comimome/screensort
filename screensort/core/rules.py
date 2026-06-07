from __future__ import annotations

from screensort.config import Config, KeywordRule


def match_rules(ocr_text: str, cfg: Config) -> str | None:
    """Return the folder from the first matching keyword rule, or None."""
    lower = ocr_text.lower()
    for rule in cfg.keyword_rules:
        if any(kw.lower() in lower for kw in rule.keywords):
            return rule.folder
    return None
