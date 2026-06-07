from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import typer

from screensort.config import CONFIG_FILE, load_config, save_config

app = typer.Typer(help="View and edit screensort configuration.")


@app.callback(invoke_without_command=True)
def config_cmd(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        show()


@app.command("show")
def show() -> None:
    """現在の設定を表示する。"""
    cfg = load_config()
    typer.echo(f"Config file: {CONFIG_FILE}")
    typer.echo(f"  llm.provider    = {cfg.llm_provider}")
    typer.echo(f"  llm.model       = {cfg.llm_model}")
    typer.echo(f"  llm.api_key_env = {cfg.llm_api_key_env}")
    typer.echo(f"  ocr.backend     = {cfg.ocr_backend}")
    typer.echo(f"  ocr.language    = {cfg.ocr_language}")
    typer.echo(f"  paths.output    = {cfg.output_dir}")
    typer.echo(f"  paths.watch     = {cfg.watch_dir}")
    typer.echo(f"  rules.keyword   = {len(cfg.keyword_rules)} rule(s)")


@app.command("path")
def path_cmd() -> None:
    """設定ファイルのパスだけを表示する。"""
    typer.echo(str(CONFIG_FILE))


@app.command("set")
def set_value(
    key: str = typer.Argument(..., help="例: llm.model"),
    value: str = typer.Argument(..., help="新しい値"),
) -> None:
    """設定値を1つ変更する。"""
    cfg = load_config()
    section, _, field = key.partition(".")
    _apply(cfg, section, field, value)
    save_config(cfg)
    typer.echo(f"Set {key} = {value}")


@app.command("edit")
def edit() -> None:
    """テキストエディタで設定ファイルを開いて対話的に編集する。"""
    if not CONFIG_FILE.exists():
        _write_default()

    editor = _find_editor()
    typer.echo(f"Opening {CONFIG_FILE} with {editor} ...")
    subprocess.run([editor, str(CONFIG_FILE)])


# ── helpers ────────────────────────────────────────────────────────────────

def _apply(cfg, section: str, field: str, value: str) -> None:
    mapping: dict[tuple[str, str], str] = {
        ("llm", "provider"): "llm_provider",
        ("llm", "model"): "llm_model",
        ("llm", "api_key_env"): "llm_api_key_env",
        ("ocr", "backend"): "ocr_backend",
        ("ocr", "language"): "ocr_language",
    }
    attr = mapping.get((section, field))
    if attr:
        setattr(cfg, attr, value)
        return
    if section == "paths":
        if field == "output_dir":
            cfg.output_dir = Path(value).expanduser()
        elif field == "watch_dir":
            cfg.watch_dir = Path(value).expanduser()
        else:
            _bad_key(section, field)
        return
    _bad_key(section, field)


def _bad_key(section: str, field: str) -> None:
    typer.echo(f"Unknown key: {section}.{field}", err=True)
    raise typer.Exit(1)


def _write_default() -> None:
    from screensort.config import save_config, Config
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    save_config(Config())


def _find_editor() -> str:
    import os, shutil
    if e := os.environ.get("VISUAL") or os.environ.get("EDITOR"):
        return e
    for candidate in ("code", "nano", "vim", "vi", "notepad"):
        if shutil.which(candidate):
            return candidate
    return "notepad" if sys.platform == "win32" else "vi"
