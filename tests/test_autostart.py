from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_install_windows(tmp_path):
    from screensort.core.autostart import _install_windows

    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        result = _install_windows("ss.exe", tmp_path / "Desktop")
    assert "タスクスケジューラ" in result
    mock_run.assert_called_once()


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS only")
def test_install_launchd(tmp_path):
    from screensort.core.autostart import _install_launchd

    with patch("subprocess.run") as mock_run, \
         patch("screensort.core.autostart._PLIST_PATH", tmp_path / "test.plist"):
        mock_run.return_value = MagicMock(returncode=0)
        result = _install_launchd("/usr/local/bin/ss", tmp_path / "Desktop")
    assert "LaunchAgent" in result


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux only")
def test_install_systemd(tmp_path):
    from screensort.core.autostart import _install_systemd

    with patch("subprocess.run") as mock_run, \
         patch("screensort.core.autostart._UNIT_PATH", tmp_path / "screensort.service"):
        mock_run.return_value = MagicMock(returncode=0)
        result = _install_systemd("/usr/local/bin/ss", tmp_path / "Desktop")
    assert "systemd" in result


def test_unsupported_platform():
    from screensort.core.autostart import install_autostart

    with patch("sys.platform", "freebsd"):
        with pytest.raises(NotImplementedError):
            install_autostart(Path("/tmp"))
