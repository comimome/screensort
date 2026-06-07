from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

app = typer.Typer(help="OS 起動時の自動実行を管理する。")


@app.command("install")
def install_cmd(
    watch_dir: Optional[Path] = typer.Argument(None, help="監視するフォルダ（省略時は設定ファイルの値）"),
) -> None:
    """OS 起動時に ss watch を自動実行するよう登録する。"""
    from screensort.config import load_config
    from screensort.core.autostart import install_autostart

    cfg = load_config()
    target = watch_dir or cfg.watch_dir
    try:
        msg = install_autostart(target)
        typer.echo(f"[OK] {msg}")
    except NotImplementedError as e:
        typer.echo(f"[ERROR] {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"[ERROR] 登録に失敗しました: {e}", err=True)
        raise typer.Exit(1)


@app.command("uninstall")
def uninstall_cmd() -> None:
    """自動実行の登録を解除する。"""
    from screensort.core.autostart import uninstall_autostart

    try:
        msg = uninstall_autostart()
        typer.echo(f"[OK] {msg}")
    except NotImplementedError as e:
        typer.echo(f"[ERROR] {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"[ERROR] 解除に失敗しました: {e}", err=True)
        raise typer.Exit(1)
