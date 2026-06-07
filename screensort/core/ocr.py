from __future__ import annotations

import sys
from pathlib import Path

from screensort.config import Config


def get_backend(cfg: Config):
    if cfg.ocr_backend == "apple_vision":
        if sys.platform != "darwin":
            raise ValueError("apple_vision backend is only available on macOS")
        from screensort.ocr.apple_vision import AppleVisionBackend
        return AppleVisionBackend(language="ja-JP")
    from screensort.ocr.tesseract import TesseractBackend
    return TesseractBackend(language=cfg.ocr_language)


def extract_text(image_path: Path, cfg: Config) -> str:
    backend = get_backend(cfg)
    return backend.extract_text(image_path)
