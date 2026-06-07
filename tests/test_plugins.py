from __future__ import annotations

from unittest.mock import MagicMock, patch

from screensort.core.plugins import classify_with_plugins, load_classifier_plugins
from screensort.config import Config


def test_load_plugins_empty():
    """エントリーポイントがなければ空リストを返す。"""
    with patch("screensort.core.plugins.entry_points", return_value=[]):
        plugins = load_classifier_plugins()
    assert plugins == []


def test_classify_with_plugins_returns_first_non_none():
    cfg = Config()
    ep1 = MagicMock()
    ep1.name = "plugin_a"
    ep1.load.return_value = lambda text, c: None  # skip

    ep2 = MagicMock()
    ep2.name = "plugin_b"
    ep2.load.return_value = lambda text, c: {"category": "github", "project": None, "summary": "test", "date": None}

    with patch("screensort.core.plugins.entry_points", return_value=[ep1, ep2]):
        result = classify_with_plugins("some text", cfg)

    assert result is not None
    assert result["category"] == "github"


def test_classify_with_plugins_no_match():
    cfg = Config()
    with patch("screensort.core.plugins.entry_points", return_value=[]):
        result = classify_with_plugins("text", cfg)
    assert result is None


def test_classify_plugin_exception_is_skipped():
    cfg = Config()

    def bad_plugin(text, c):
        raise RuntimeError("oops")

    ep = MagicMock()
    ep.name = "bad"
    ep.load.return_value = bad_plugin

    with patch("screensort.core.plugins.entry_points", return_value=[ep]):
        result = classify_with_plugins("text", cfg)
    assert result is None
