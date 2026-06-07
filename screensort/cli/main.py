from __future__ import annotations

import typer

from screensort.cli.sort import sort_command
from screensort.cli import watch as watch_mod
from screensort.cli import config as config_mod
from screensort.cli import install as install_mod

app = typer.Typer(
    name="ss",
    help="ScreenSort — OCR + LLM でスクリーンショットを自動整理する。",
    no_args_is_help=True,
)

app.command("sort")(sort_command)
app.add_typer(watch_mod.app, name="watch")
app.add_typer(config_mod.app, name="config")
app.command("install")(install_mod.install_cmd)
app.command("uninstall")(install_mod.uninstall_cmd)

if __name__ == "__main__":
    app()
