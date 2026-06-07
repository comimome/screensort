from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from screensort.config import load_config
from screensort.core import ocr as ocr_mod
from screensort.core import rules as rules_mod
from screensort.core import classifier as classifier_mod
from screensort.core import renamer, mover

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp"}


def sort_command(
    paths: list[Path] = typer.Argument(..., help="Files or directories to sort"),
    output_dir: Optional[Path] = typer.Option(None, "--output-dir", "-o", help="Output root directory"),
    ext: str = typer.Option("png,jpg,jpeg", "--ext", help="Comma-separated extensions"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show plan without moving files"),
    no_llm: bool = typer.Option(False, "--no-llm", help="OCR only, skip LLM"),
    preview: bool = typer.Option(False, "--preview", "-p", help="Interactive preview before moving"),
    provider: Optional[str] = typer.Option(None, "--provider", help="LLM provider override"),
    model: Optional[str] = typer.Option(None, "--model", help="LLM model override"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
) -> None:
    """Sort screenshots into organized folders."""
    cfg = load_config()
    if output_dir:
        cfg.output_dir = output_dir
    if provider:
        cfg.llm_provider = provider
    if model:
        cfg.llm_model = model

    allowed_exts = {f".{e.strip().lstrip('.')}" for e in ext.split(",")}

    images: list[Path] = []
    for p in paths:
        if p.is_dir():
            for e in allowed_exts:
                images.extend(p.glob(f"*{e}"))
        elif p.suffix.lower() in IMAGE_EXTENSIONS:
            images.append(p)
        else:
            typer.echo(f"Skipping non-image: {p}", err=True)

    if not images:
        typer.echo("No images found.")
        raise typer.Exit()

    typer.echo(f"Found {len(images)} image(s). Output: {cfg.output_dir}")

    if preview:
        _run_preview_mode(images, cfg, no_llm=no_llm, verbose=verbose)
    else:
        for img in images:
            _process_image(img, cfg, dry_run=dry_run, no_llm=no_llm, verbose=verbose)


def _run_preview_mode(images: list[Path], cfg, *, no_llm: bool, verbose: bool) -> None:
    from rich.console import Console
    from screensort.core.preview import PreviewItem, show_preview

    console = Console()
    console.print("[bold]分析中...[/bold]")

    items: list[PreviewItem] = []
    for img in images:
        text = _safe_ocr(img, cfg, verbose=verbose)
        classification = _classify(text, cfg, img, no_llm=no_llm, verbose=verbose)
        new_name, subfolder = renamer.build_filename(img, classification)
        dest = cfg.output_dir / subfolder / new_name
        items.append(PreviewItem(
            src=img, dest=dest, subfolder=subfolder,
            new_name=new_name, classification=classification,
        ))

    approved = show_preview(items, console=console)
    if not approved:
        return

    for item in approved:
        try:
            actual = mover.move_file(item.src, cfg.output_dir, item.subfolder, item.new_name)
            console.print(f"  [green]✓[/green] {item.src.name} → {actual}")
        except Exception as e:
            console.print(f"  [red]✗[/red] {item.src.name}: {e}")


def _process_image(img: Path, cfg, *, dry_run: bool, no_llm: bool, verbose: bool) -> None:
    typer.echo(f"\n→ {img.name}")

    text = _safe_ocr(img, cfg, verbose=verbose)
    rule_folder = rules_mod.match_rules(text, cfg)
    if rule_folder and verbose:
        typer.echo(f"  Rule matched → {rule_folder}")

    classification = _classify(text, cfg, img, no_llm=no_llm, verbose=verbose)
    if verbose:
        typer.echo(f"  Classification: {classification}")

    new_name, subfolder = renamer.build_filename(img, classification, rule_folder=rule_folder)
    dest = cfg.output_dir / subfolder / new_name
    typer.echo(f"  {img} → {dest}")

    if not dry_run:
        try:
            actual = mover.move_file(img, cfg.output_dir, subfolder, new_name)
            typer.echo(f"  Moved to {actual}")
        except Exception as e:
            typer.echo(f"  Move failed: {e}", err=True)
    else:
        typer.echo("  [dry-run] skipped")


def _safe_ocr(img: Path, cfg, *, verbose: bool) -> str:
    try:
        text = ocr_mod.extract_text(img, cfg)
    except Exception as e:
        typer.echo(f"  OCR failed: {e}", err=True)
        text = ""
    if verbose and text:
        typer.echo(f"  OCR: {text[:200].replace(chr(10), ' ')}")
    return text


def _classify(text: str, cfg, img: Path, *, no_llm: bool, verbose: bool) -> dict:
    rule_folder = rules_mod.match_rules(text, cfg)
    if no_llm or not text:
        return {"category": "other", "project": None, "summary": "untitled", "date": None}
    try:
        return classifier_mod.classify(text, cfg)
    except Exception as e:
        typer.echo(f"  LLM failed: {e}", err=True)
        return {"category": "unclassified", "project": None, "summary": img.stem[:30], "date": None}
