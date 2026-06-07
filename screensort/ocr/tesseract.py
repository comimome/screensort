from __future__ import annotations

from pathlib import Path

from PIL import Image


class TesseractBackend:
    def __init__(self, language: str = "jpn+eng") -> None:
        self.language = language

    def extract_text(self, image_path: Path) -> str:
        try:
            import pytesseract
        except ImportError as e:
            raise RuntimeError("pytesseract is not installed") from e

        img = Image.open(image_path)
        # Upscale small images for better OCR accuracy
        if img.width < 1000:
            scale = 1000 / img.width
            img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)

        text: str = pytesseract.image_to_string(img, lang=self.language)
        return text.strip()
