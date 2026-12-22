"""Tests for the CLI module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from ubuntu_restore.cli import (
    BACKUP_DIR,
    SERVICE_NAME,
    TIMER_NAME,
    cmd_backup,
    cmd_install_timer,
    cmd_restore,
    main,
)


def test_install_timer_writes_unit_files(tmp_path: Path, monkeypatch) -> None:
    """install-timer writes service + timer unit files and enables the timer."""
    monkeypatch.setattr("ubuntu_restore.cli.SYSTEMD_USER_DIR", tmp_path)
    monkeypatch.setattr("ubuntu_restore.cli.BACKUP_DIR", tmp_path / "backup")

    with (
        patch("shutil.which", return_value="/usr/bin/ubuntu-restore"),
        patch("subprocess.run") as mock_run,
    ):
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
    assert str(BACKUP_DIR).endswith("/.local/share/ubuntu-restore") or str(
        BACKUP_DIR
    ).endswith("\\.local\\share\\ubuntu-restore")


def test_backup_writes_manifest_and_archive(tmp_path, monkeypatch) -> None:
    """cmd_backup saves manifest and archive to the backup dir."""
    from ubuntu_restore import snapshot as snapshot_mod

    fake_catalog = type(
        "Catalog",
        (),
        {"packages": (), "settings": (), "config_files": (), "system_settings": {}},
    )()

    monkeypatch.setattr("ubuntu_restore.cli.discover", lambda: fake_catalog)

    saved = {}

    def fake_save(catalog, backup_dir):
        saved["catalog"] = catalog
        saved["dir"] = backup_dir
        backup_dir.mkdir(parents=True, exist_ok=True)
        (backup_dir / "manifest.json").write_text("{}", encoding="utf-8")
        (backup_dir / snapshot_mod.ARCHIVE_NAME).write_bytes(b"archive")

    monkeypatch.setattr("ubuntu_restore.cli.save", fake_save)

    backup_dir = tmp_path / "backup"
    result = cmd_backup(backup_dir)

    assert result == 0
    assert saved["dir"] == backup_dir
    assert (backup_dir / "manifest.json").exists()
    assert (backup_dir / snapshot_mod.ARCHIVE_NAME).exists()


def test_restore_missing_backup_dir_errors() -> None:
    """cmd_restore returns 1 when backup dir does not exist."""
    result = cmd_restore(Path("/nonexistent/backup/dir"))
    assert result == 1


def test_restore_skips_prompt_when_force(tmp_path, monkeypatch) -> None:
    """cmd_restore --force does not prompt even when settings exist."""
    from ubuntu_restore import snapshot as snapshot_mod

    backup_dir = tmp_path / "backup"
    backup_dir.mkdir()
    (backup_dir / snapshot_mod.ARCHIVE_NAME).write_bytes(b"archive")

    restored = {}

    def fake_restore(catalog, backup_dir_arg):
        restored["catalog"] = catalog
        restored["dir"] = backup_dir_arg

    monkeypatch.setattr("ubuntu_restore.snapshot.restore", fake_restore)
    monkeypatch.setattr(
        "ubuntu_restore.cli._confirm",
        lambda _: (_ for _ in ()).throw(AssertionError("prompt should not be shown")),
    )

    # existing setting path present so prompt would normally trigger
    existing = tmp_path / ".bashrc"
    existing.write_text("alias ll='ls -la'\n", encoding="utf-8")

    catalog = type(
        "Catalog",
        (),
        {
            "packages": (),
            "settings": [type("S", (), {"path": existing})()],
            "config_files": (),
            "system_settings": {},
        },
    )()
    monkeypatch.setattr("ubuntu_restore.cli.load", lambda backup_dir: catalog)

    result = cmd_restore(backup_dir, force=True)

    assert result == 0
    assert restored["dir"] == backup_dir


def test_restore_prompts_and_can_cancel(tmp_path, monkeypatch) -> None:
    """cmd_restore prompts before overwrite and cancels on 'n'."""
    from ubuntu_restore import snapshot as snapshot_mod

    backup_dir = tmp_path / "backup"
    backup_dir.mkdir()
    (backup_dir / snapshot_mod.ARCHIVE_NAME).write_bytes(b"archive")

    monkeypatch.setattr("ubuntu_restore.cli._confirm", lambda _: False)
    restored = {}
    monkeypatch.setattr(
        "ubuntu_restore.snapshot.restore",
        lambda catalog, backup_dir_arg: restored.setdefault("called", True),
    )

    catalog = type(
        "Catalog",
        (),
        {
            "packages": (),
            "settings": [type("S", (), {"path": tmp_path / ".bashrc"})()],
            "config_files": (),
            "system_settings": {},
        },
    )()
    # make the setting path exist so the overwrite prompt triggers
    (tmp_path / ".bashrc").write_text("alias ll='ls -la'\n", encoding="utf-8")
    monkeypatch.setattr("ubuntu_restore.cli.load", lambda backup_dir: catalog)

    result = cmd_restore(backup_dir, force=False)

    assert result == 0
    assert "called" not in restored


def test_main_unknown_command_errors() -> None:
    """main returns 1 for an unknown command."""
    assert main(["bogus"]) == 1


def test_main_no_args_prints_usage() -> None:
    """main returns 1 and prints usage when no command given."""
    import io
    from contextlib import redirect_stdout

    out = io.StringIO()
    with redirect_stdout(out):
        result = main([])
    assert result == 1
    assert "usage:" in out.getvalue()


def test_backup_dry_run_prints_without_writing(tmp_path, monkeypatch, capsys) -> None:
    """cmd_backup --dry_run prints catalog and writes nothing."""

    fake_catalog = type(
        "Catalog",
        (),
        {
            "packages": [type("P", (), {"source": "apt", "name": "vim"})()],
            "settings": [type("S", (), {"path": tmp_path / ".bashrc"})()],
            "config_files": [tmp_path / "/etc/vim/vimrc"],
            "system_settings": {"org.gnome::key": "'value'"},
        },
    )()

    monkeypatch.setattr("ubuntu_restore.cli.discover", lambda: fake_catalog)

    saved = {}

    def fake_save(catalog, backup_dir):
        saved["called"] = True

    monkeypatch.setattr("ubuntu_restore.cli.save", fake_save)

    backup_dir = tmp_path / "backup"
    result = cmd_backup(backup_dir, dry_run=True)

    assert result == 0
    assert "called" not in saved
    assert not backup_dir.exists()
    out = capsys.readouterr().out
    assert "dry run: would back up" in out
    assert "apt:vim" in out
    assert str(tmp_path / ".bashrc") in out
