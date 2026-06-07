from __future__ import annotations

from pathlib import Path
from unittest.mock import patch, MagicMock

from screensort.config import Config
from screensort.core.ocr import extract_text, get_backend
from screensort.ocr.tesseract import TesseractBackend


def test_get_backend_tesseract():
    cfg = Config(ocr_backend="tesseract")
    backend = get_backend(cfg)
    assert isinstance(backend, TesseractBackend)


def test_get_backend_apple_vision_non_macos():
    import sys
    cfg = Config(ocr_backend="apple_vision")
    if sys.platform != "darwin":
        import pytest
        with pytest.raises(ValueError, match="macOS"):
            get_backend(cfg)


def test_extract_text_calls_backend(sample_image, monkeypatch):
    cfg = Config()
    mock_backend = MagicMock()
    mock_backend.extract_text.return_value = "hello world"
    monkeypatch.setattr("screensort.core.ocr.get_backend", lambda _: mock_backend)
    result = extract_text(sample_image, cfg)
    assert result == "hello world"
    mock_backend.extract_text.assert_called_once_with(sample_image)


def test_tesseract_backend_upscales_small_image(tmp_path):
    from PIL import Image
    img = Image.new("RGB", (50, 50), color=255)
    p = tmp_path / "small.png"
    img.save(p)

    backend = TesseractBackend(language="eng")
    with patch("pytesseract.image_to_string", return_value="text") as mock_tess:
        result = backend.extract_text(p)
    assert result == "text"
    # Verify the image passed was upscaled (width >= 1000)
    called_img = mock_tess.call_args[0][0]
    assert called_img.width >= 1000
