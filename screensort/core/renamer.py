from __future__ import annotations

import re
from datetime import date
from pathlib import Path


def build_filename(
    original: Path,
    classification: dict,
    rule_folder: str | None = None,
) -> tuple[str, str]:
    """Return (new_stem, subfolder) for the sorted file.

    subfolder is relative to output_dir/{year}/.
    """
    cat = classification.get("category", "other")
    summary = classification.get("summary") or "untitled"
    raw_date = classification.get("date")
    project = classification.get("project")

    # Determine date string
    if raw_date and re.match(r"\d{4}-\d{2}-\d{2}", raw_date):
        date_str = raw_date[:10]
        year = raw_date[:4]
    else:
        today = date.today()
        date_str = today.strftime("%Y-%m-%d")
        year = str(today.year)

    new_stem = f"{date_str}_{cat}_{summary}"
    ext = original.suffix.lower() or ".png"
    new_name = new_stem + ext

    if rule_folder:
        subfolder = f"{year}/{rule_folder}"
    else:
        subfolder = _resolve_subfolder(year, cat, project)

    return new_name, subfolder


def _resolve_subfolder(year: str, category: str, project: str | None) -> str:
    work_categories = {"github", "slack", "vscode", "terminal"}
    if category in work_categories:
        base = f"{year}/work/{category}"
    elif category == "browser":
        base = f"{year}/reference"
    else:
        base = f"{year}/personal"

    if project:
        safe = re.sub(r"[^\w-]", "_", project.lower())
        base = f"{base}/{safe}"

    return base
