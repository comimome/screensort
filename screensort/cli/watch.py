from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

import typer

app = typer.Typer(help="Watch a folder and auto-sort new screenshots.")


@app.callback(invoke_without_command=True)
def watch(
    directory: Optional[Path] = typer.Argument(None, help="Directory to watch (default: config watch_dir)"),
    output_dir: Optional[Path] = typer.Option(None, "--output-dir", "-o"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
) -> None:
    try:
        from watchdog.observers import Observer  # type: ignore[import]
        from watchdog.events import FileSystemEventHandler, FileCreatedEvent  # type: ignore[import]
    except ImportError as e:
        typer.echo("watchdog is not installed. Run: pip install watchdog", err=True)
        raise typer.Exit(1) from e

    from screensort.config import load_config
    from screensort.cli.sort import _process_image

    cfg = load_config()
    if output_dir:
        cfg.output_dir = output_dir
    watch_dir = directory or cfg.watch_dir

    IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp"}

    class Handler(FileSystemEventHandler):  # type: ignore[misc]
        def on_created(self, event: FileCreatedEvent) -> None:  # type: ignore[override]
            if event.is_directory:
                return
            p = Path(str(event.src_path))
            if p.suffix.lower() not in IMAGE_EXTENSIONS:
                return
            typer.echo(f"New file detected: {p.name}")
            _process_image(p, cfg, dry_run=dry_run, no_llm=False, verbose=verbose)

    observer = Observer()
    observer.schedule(Handler(), str(watch_dir), recursive=False)
    observer.start()
    typer.echo(f"Watching {watch_dir} … (Ctrl+C to stop)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
