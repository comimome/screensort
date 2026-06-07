from __future__ import annotations

from pathlib import Path

from screensort.core.renamer import build_filename


def _cls(**kwargs):
    base = {"category": "github", "project": None, "summary": "pr_review", "date": "2026-06-07"}
    base.update(kwargs)
    return base


def test_basic_rename():
    name, folder = build_filename(Path("shot.png"), _cls())
    assert name == "2026-06-07_github_pr_review.png"
    assert "2026/work/github" in folder


def test_rule_folder_overrides():
    name, folder = build_filename(Path("shot.png"), _cls(), rule_folder="work/slack")
    assert "work/slack" in folder


def test_date_fallback(monkeypatch):
    import screensort.core.renamer as mod
    from datetime import date
    monkeypatch.setattr(mod, "date", type("D", (), {"today": staticmethod(lambda: date(2025, 1, 15))})())
    name, folder = build_filename(Path("x.jpg"), _cls(date=None))
    assert name.startswith("2025-01-15")
    assert "2025" in folder


def test_extension_preserved():
    name, _ = build_filename(Path("screen.JPEG"), _cls())
    assert name.endswith(".jpeg")


def test_personal_category():
    _, folder = build_filename(Path("x.png"), _cls(category="other"))
    assert "personal" in folder


def test_browser_category():
    _, folder = build_filename(Path("x.png"), _cls(category="browser"))
    assert "reference" in folder


def test_project_appended():
    _, folder = build_filename(Path("x.png"), _cls(project="MyProject"))
    assert "myproject" in folder
