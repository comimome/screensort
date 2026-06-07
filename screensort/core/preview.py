from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import box


@dataclass
class PreviewItem:
    src: Path
    dest: Path
    subfolder: str
    new_name: str
    classification: dict
    skipped: bool = False


def show_preview(items: list[PreviewItem], console: Console | None = None) -> list[PreviewItem]:
    """Show a Rich table of planned moves and ask user to confirm each batch.

    Returns the items the user approved (all items if confirmed wholesale,
    filtered list if the user chose per-item review).
    """
    if console is None:
        console = Console()

    if not items:
        return []

    table = Table(box=box.ROUNDED, show_lines=True, highlight=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("元ファイル", style="cyan", no_wrap=True)
    table.add_column("カテゴリ", style="green", width=10)
    table.add_column("移動先", style="yellow")

    for i, item in enumerate(items, 1):
        table.add_row(
            str(i),
            item.src.name,
            item.classification.get("category", "?"),
            str(item.dest),
        )

    console.print()
    console.print(table)
    console.print(f"\n[bold]{len(items)}[/bold] 件のファイルを整理します。")

    choice = _prompt(console, "[a]ll 全て実行 / [r]eview 1件ずつ確認 / [q]uit キャンセル", {"a", "r", "q"})

    if choice == "q":
        console.print("[red]キャンセルしました。[/red]")
        return []

    if choice == "a":
        return items

    # Per-item review
    approved: list[PreviewItem] = []
    for item in items:
        console.print(f"\n  [cyan]{item.src.name}[/cyan]  →  [yellow]{item.dest}[/yellow]")
        ans = _prompt(console, "[y]es / [n]o / [q]uit", {"y", "n", "q"})
        if ans == "q":
            break
        if ans == "y":
            approved.append(item)
    return approved


def _prompt(console: Console, label: str, valid: set[str]) -> str:
    while True:
        console.print(f"  {label}: ", end="")
        try:
            val = input().strip().lower()
        except (EOFError, KeyboardInterrupt):
            return "q"
        if val in valid:
            return val
        console.print(f"  [red]{val!r} は無効です。{valid} から選んでください。[/red]")
