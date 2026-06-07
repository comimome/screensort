from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from screensort.core.preview import PreviewItem, show_preview


def _make_item(name: str = "shot.png") -> PreviewItem:
    return PreviewItem(
        src=Path(f"/tmp/{name}"),
        dest=Path(f"/out/2026/work/github/{name}"),
        subfolder="2026/work/github",
        new_name=name,
        classification={"category": "github", "project": None, "summary": "pr_review", "date": None},
    )


def test_show_preview_approve_all(monkeypatch):
    items = [_make_item("a.png"), _make_item("b.png")]
    console = MagicMock()

    # Simulate user typing "a" (all)
    monkeypatch.setattr("builtins.input", lambda: "a")
    result = show_preview(items, console=console)
    assert result == items


def test_show_preview_quit(monkeypatch):
    items = [_make_item()]
    console = MagicMock()

    monkeypatch.setattr("builtins.input", lambda: "q")
    result = show_preview(items, console=console)
    assert result == []


def test_show_preview_per_item(monkeypatch):
    items = [_make_item("a.png"), _make_item("b.png"), _make_item("c.png")]
    console = MagicMock()

    responses = iter(["r", "y", "n", "y"])
    monkeypatch.setattr("builtins.input", lambda: next(responses))
    result = show_preview(items, console=console)
    # a=yes, b=no, c=yes
    assert len(result) == 2
    assert result[0].src.name == "a.png"
    assert result[1].src.name == "c.png"


def test_show_preview_empty():
    result = show_preview([], console=MagicMock())
    assert result == []
