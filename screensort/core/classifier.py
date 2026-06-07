from __future__ import annotations

import json
import re

from screensort.config import Config

CLASSIFY_PROMPT = """\
以下はスクリーンショットから抽出したテキストです。
このスクリーンショットの内容を分析し、JSONで回答してください。

抽出テキスト:
{ocr_text}

回答形式（JSONのみ、他のテキスト不要）:
{{
  "category": "github|slack|vscode|browser|terminal|other",
  "project": "プロジェクト名または null",
  "summary": "内容の要約（英語・スネークケース・最大5単語）",
  "date": "YYYY-MM-DD または null（画像から読み取れる場合）"
}}"""

VALID_CATEGORIES = {"github", "slack", "vscode", "browser", "terminal", "other"}


def classify(ocr_text: str, cfg: Config) -> dict:
    """Classify via plugins first, then fall back to LLM."""
    from screensort.core.plugins import classify_with_plugins
    plugin_result = classify_with_plugins(ocr_text, cfg)
    if plugin_result:
        return plugin_result
    return _classify_llm(ocr_text, cfg)


def _classify_llm(ocr_text: str, cfg: Config) -> dict:
    import litellm  # type: ignore[import]

    model = f"{cfg.llm_provider}/{cfg.llm_model}" if cfg.llm_provider != "openai" else cfg.llm_model

    response = litellm.completion(  # type: ignore[no-untyped-call]
        model=model,
        messages=[{"role": "user", "content": CLASSIFY_PROMPT.format(ocr_text=ocr_text)}],
        temperature=0,
    )

    raw = response.choices[0].message.content or ""
    return _parse_response(raw)


def _parse_response(raw: str) -> dict:
    # Strip markdown code fences if present
    raw = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return _fallback()

    category = data.get("category", "other")
    if category not in VALID_CATEGORIES:
        category = "other"

    summary = data.get("summary") or "untitled"
    summary = re.sub(r"[^\w]+", "_", summary.lower()).strip("_")[:50]

    return {
        "category": category,
        "project": data.get("project"),
        "summary": summary,
        "date": data.get("date"),
    }


def _fallback() -> dict:
    return {"category": "other", "project": None, "summary": "untitled", "date": None}
