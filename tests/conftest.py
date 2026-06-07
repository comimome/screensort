from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image


@pytest.fixture
def sample_image(tmp_path: Path) -> Path:
    """Create a minimal white PNG for OCR/pipeline tests."""
    img = Image.new("RGB", (100, 100), color=(255, 255, 255))
    p = tmp_path / "test_screenshot.png"
    img.save(p)
    return p
