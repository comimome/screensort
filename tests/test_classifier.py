from __future__ import annotations

from unittest.mock import MagicMock, patch

from screensort.core.classifier import classify, _parse_response
from screensort.config import Config


def test_parse_response_valid():
    raw = '{"category": "github", "project": "myrepo", "summary": "pull_request_review", "date": "2026-06-07"}'
    result = _parse_response(raw)
    assert result["category"] == "github"
    assert result["summary"] == "pull_request_review"
    assert result["date"] == "2026-06-07"


def test_parse_response_markdown_fences():
    raw = "```json\n{\"category\": \"slack\", \"project\": null, \"summary\": \"meeting_notes\", \"date\": null}\n```"
    result = _parse_response(raw)
    assert result["category"] == "slack"


def test_parse_response_invalid_json():
    result = _parse_response("not json at all")
    assert result["category"] == "other"
    assert result["summary"] == "untitled"


def test_parse_response_invalid_category():
    raw = '{"category": "unknown_app", "project": null, "summary": "foo", "date": null}'
    result = _parse_response(raw)
    assert result["category"] == "other"


def test_parse_response_summary_sanitized():
    raw = '{"category": "vscode", "project": null, "summary": "Rust Error: cannot borrow", "date": null}'
    result = _parse_response(raw)
    assert " " not in result["summary"]
    assert result["summary"] == result["summary"].lower()


def test_classify_calls_litellm(monkeypatch):
    cfg = Config()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = (
        '{"category": "terminal", "project": null, "summary": "git_diff_output", "date": null}'
    )

    with patch("screensort.core.plugins.entry_points", return_value=[]), \
         patch("litellm.completion", return_value=mock_response) as mock_completion:
        result = classify("$ git diff HEAD~1", cfg)

    assert result["category"] == "terminal"
    assert result["summary"] == "git_diff_output"
    mock_completion.assert_called_once()
