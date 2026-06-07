from __future__ import annotations

import sys
from pathlib import Path


class AppleVisionBackend:
    """macOS-only OCR backend using Apple Vision framework via pyobjc."""

    def __init__(self, language: str = "ja-JP") -> None:
        if sys.platform != "darwin":
            raise RuntimeError("AppleVisionBackend is only available on macOS")
        self.language = language

    def extract_text(self, image_path: Path) -> str:
        try:
            import Vision  # type: ignore[import]
            from Cocoa import NSURL  # type: ignore[import]
        except ImportError as e:
            raise RuntimeError("pyobjc-framework-Vision is not installed") from e

        url = NSURL.fileURLWithPath_(str(image_path))
        request = Vision.VNRecognizeTextRequest.alloc().init()
        request.setRecognitionLanguages_([self.language, "en-US"])
        request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)

        handler = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, {})
        handler.performRequests_error_([request], None)

        results = request.results()
        if not results:
            return ""
        return "\n".join(obs.topCandidates_(1)[0].string() for obs in results)
