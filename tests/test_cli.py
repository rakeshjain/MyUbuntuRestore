"""Tests for the CLI module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from ubuntu_restore.cli import (
    BACKUP_DIR,
    SERVICE_NAME,
    TIMER_NAME,
    cmd_install_timer,
)


def test_install_timer_writes_unit_files(tmp_path: Path, monkeypatch) -> None:
    """install-timer writes service + timer unit files and enables the timer."""
    monkeypatch.setattr("ubuntu_restore.cli.SYSTEMD_USER_DIR", tmp_path)
    monkeypatch.setattr("ubuntu_restore.cli.BACKUP_DIR", tmp_path / "backup")

    with patch("shutil.which", return_value="/usr/bin/ubuntu-restore"), patch(
        "subprocess.run"
    ) as mock_run:
        mock_run.return_value.returncode = 0
        result = cmd_install_timer()

    assert result == 0
    service_file = tmp_path / f"{SERVICE_NAME}.service"
    timer_file = tmp_path / TIMER_NAME
    assert service_file.exists()
    assert timer_file.exists()

    service_text = service_file.read_text(encoding="utf-8")
    assert "ubuntu-restore backup" in service_text
    assert str(tmp_path / "backup") in service_text
    timer_text = timer_file.read_text(encoding="utf-8")
    assert "OnCalendar=daily" in timer_text
    assert "Persistent=true" in timer_text


def test_install_timer_missing_cli_errors(monkeypatch) -> None:
    """install-timer returns 1 when ubuntu-restore is not on PATH."""
    with patch("shutil.which", return_value=None):
        result = cmd_install_timer()

    assert result == 1


def test_backup_dir_constant_is_home_based() -> None:
    """BACKUP_DIR defaults to ~/.local/share/ubuntu-restore."""
    assert str(BACKUP_DIR).endswith(
        "/.local/share/ubuntu-restore"
    ) or str(BACKUP_DIR).endswith("\\.local\\share\\ubuntu-restore")
