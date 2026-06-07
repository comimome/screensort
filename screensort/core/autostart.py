from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from textwrap import dedent


def install_autostart(watch_dir: Path) -> str:
    """Register ss watch as an OS-level auto-start service.

    Returns a human-readable description of what was done.
    """
    ss_bin = _find_ss()

    if sys.platform == "darwin":
        return _install_launchd(ss_bin, watch_dir)
    if sys.platform.startswith("linux"):
        return _install_systemd(ss_bin, watch_dir)
    if sys.platform == "win32":
        return _install_windows(ss_bin, watch_dir)
    raise NotImplementedError(f"Unsupported platform: {sys.platform}")


def uninstall_autostart() -> str:
    if sys.platform == "darwin":
        return _uninstall_launchd()
    if sys.platform.startswith("linux"):
        return _uninstall_systemd()
    if sys.platform == "win32":
        return _uninstall_windows()
    raise NotImplementedError(f"Unsupported platform: {sys.platform}")


# ── macOS launchd ──────────────────────────────────────────────────────────

_PLIST_LABEL = "com.screensort.watch"
_PLIST_PATH = Path.home() / "Library" / "LaunchAgents" / f"{_PLIST_LABEL}.plist"


def _install_launchd(ss_bin: str, watch_dir: Path) -> str:
    _PLIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    plist = dedent(f"""\
        <?xml version="1.0" encoding="UTF-8"?>
        <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
          "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
        <plist version="1.0">
        <dict>
            <key>Label</key>            <string>{_PLIST_LABEL}</string>
            <key>ProgramArguments</key>
            <array>
                <string>{ss_bin}</string>
                <string>watch</string>
                <string>{watch_dir}</string>
            </array>
            <key>RunAtLoad</key>        <true/>
            <key>KeepAlive</key>        <true/>
            <key>StandardOutPath</key>  <string>{Path.home()}/Library/Logs/screensort.log</string>
            <key>StandardErrorPath</key><string>{Path.home()}/Library/Logs/screensort.log</string>
        </dict>
        </plist>
    """)
    _PLIST_PATH.write_text(plist)
    subprocess.run(["launchctl", "load", str(_PLIST_PATH)], check=True)
    return f"LaunchAgent を登録しました: {_PLIST_PATH}"


def _uninstall_launchd() -> str:
    if _PLIST_PATH.exists():
        subprocess.run(["launchctl", "unload", str(_PLIST_PATH)], check=False)
        _PLIST_PATH.unlink()
        return f"LaunchAgent を削除しました: {_PLIST_PATH}"
    return "LaunchAgent が見つかりません。"


# ── Linux systemd ──────────────────────────────────────────────────────────

_UNIT_NAME = "screensort-watch.service"
_UNIT_PATH = Path.home() / ".config" / "systemd" / "user" / _UNIT_NAME


def _install_systemd(ss_bin: str, watch_dir: Path) -> str:
    _UNIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    unit = dedent(f"""\
        [Unit]
        Description=ScreenSort watch daemon
        After=graphical-session.target

        [Service]
        ExecStart={ss_bin} watch {watch_dir}
        Restart=on-failure
        RestartSec=5

        [Install]
        WantedBy=default.target
    """)
    _UNIT_PATH.write_text(unit)
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
    subprocess.run(["systemctl", "--user", "enable", "--now", _UNIT_NAME], check=True)
    return f"systemd ユーザーサービスを登録・起動しました: {_UNIT_PATH}"


def _uninstall_systemd() -> str:
    subprocess.run(["systemctl", "--user", "disable", "--now", _UNIT_NAME], check=False)
    if _UNIT_PATH.exists():
        _UNIT_PATH.unlink()
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
    return f"systemd サービスを削除しました: {_UNIT_PATH}"


# ── Windows Task Scheduler ─────────────────────────────────────────────────

_TASK_NAME = "ScreenSortWatch"


def _install_windows(ss_bin: str, watch_dir: Path) -> str:
    subprocess.run(
        [
            "schtasks", "/Create", "/TN", _TASK_NAME,
            "/TR", f'"{ss_bin}" watch "{watch_dir}"',
            "/SC", "ONLOGON",
            "/RL", "HIGHEST",
            "/F",
        ],
        check=True,
        shell=True,
    )
    return f"Windows タスクスケジューラに登録しました: {_TASK_NAME}"


def _uninstall_windows() -> str:
    subprocess.run(["schtasks", "/Delete", "/TN", _TASK_NAME, "/F"], check=False, shell=True)
    return f"タスクスケジューラから削除しました: {_TASK_NAME}"


# ── helper ─────────────────────────────────────────────────────────────────

def _find_ss() -> str:
    found = shutil.which("ss")
    if found:
        return found
    # Fallback: use the same Python interpreter with -m
    return f"{sys.executable} -m screensort"
