"""Command line interface for ubuntu-restore."""

from __future__ import annotations

import sys
from pathlib import Path

from .catalog import discover
from .snapshot import ARCHIVE_NAME, load, save

BACKUP_DIR = Path.home() / ".local" / "share" / "ubuntu-restore"
SYSTEMD_USER_DIR = Path.home() / ".config" / "systemd" / "user"
SERVICE_NAME = "ubuntu-restore"
TIMER_NAME = f"{SERVICE_NAME}.timer"

SERVICE_UNIT = """[Unit]
Description=Backup Ubuntu apps and settings

[Service]
Type=oneshot
ExecStart={cli_path} backup --dir {backup_dir}
"""

TIMER_UNIT = """[Unit]
Description=Run ubuntu-restore backup daily

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
"""


def _confirm(message: str) -> bool:
    answer = input(f"{message} [y/N]: ").strip().lower()
    return answer == "y"


def cmd_backup(backup_dir: Path = BACKUP_DIR) -> int:
    """Back up packages and settings to backup_dir."""
    catalog = discover()
    try:
        save(catalog, backup_dir)
    except OSError as exc:
        print(f"error: failed to write backup to {backup_dir}: {exc}", file=sys.stderr)
        return 1
    print(
        f"backup complete: {len(catalog.packages)} packages, "
        f"{len(catalog.settings)} settings -> {backup_dir}"
    )
    print(f"  archive: {backup_dir / ARCHIVE_NAME}")
    return 0


def cmd_install_timer() -> int:
    """Install a systemd user timer that runs backup daily."""
    import shutil
    import subprocess

    cli_path = shutil.which("ubuntu-restore")
    if cli_path is None:
        print(
            "error: ubuntu-restore executable not found on PATH; "
            "install it first (e.g. uv pip install -e .)",
            file=sys.stderr,
        )
        return 1

    SYSTEMD_USER_DIR.mkdir(parents=True, exist_ok=True)

    service_unit = SERVICE_UNIT.format(
        cli_path=cli_path, backup_dir=BACKUP_DIR
    )
    (SYSTEMD_USER_DIR / f"{SERVICE_NAME}.service").write_text(
        service_unit, encoding="utf-8"
    )
    (SYSTEMD_USER_DIR / TIMER_NAME).write_text(TIMER_UNIT, encoding="utf-8")

    try:
        subprocess.run(
            ["systemctl", "--user", "daemon-reload"], check=True, capture_output=True
        )
        subprocess.run(
            ["systemctl", "--user", "enable", "--now", TIMER_NAME],
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        print(
            f"error: failed to enable systemd timer: {exc}", file=sys.stderr
        )
        return 1

    print(f"installed systemd user timer: {TIMER_NAME}")
    print(f"  service: {SYSTEMD_USER_DIR / f'{SERVICE_NAME}.service'}")
    print(f"  timer:   {SYSTEMD_USER_DIR / TIMER_NAME}")
    print("  runs:    daily (persistent, catches up after reboot)")
    return 0


def cmd_restore(backup_dir: Path = BACKUP_DIR, force: bool = False) -> int:
    """Restore settings from backup_dir. Does not reinstall packages (OS-level)."""
    if not backup_dir.exists():
        print(f"error: backup directory not found: {backup_dir}", file=sys.stderr)
        return 1

    try:
        catalog = load(backup_dir)
    except (OSError, ValueError) as exc:
        print(f"error: failed to read backup: {exc}", file=sys.stderr)
        return 1

    archive = backup_dir / ARCHIVE_NAME
    if archive.exists() and not force:
        existing = [p for p in catalog.settings if p.path.exists()]
        if existing:
            names = ", ".join(str(p.path) for p in existing[:5])
            if not _confirm(
                f"{len(existing)} setting path(s) already exist (e.g. {names}). "
                f"Overwrite them?"
            ):
                print("restore cancelled")
                return 0

    try:
        from .snapshot import restore as _restore

        _restore(catalog, backup_dir)
    except OSError as exc:
        print(f"error: failed to restore settings: {exc}", file=sys.stderr)
        return 1

    print(f"settings restored from {backup_dir}")
    print(
        "note: package reinstall is OS-level; reinstall packages from "
        f"{backup_dir / 'manifest.json'} manually"
    )

    system_settings_path = backup_dir / "system_settings.json"
    if system_settings_path.exists():
        print(
            f"note: {len(_load_system_settings(system_settings_path))} "
            "system setting(s) saved; re-apply with gsettings if needed"
        )

    return 0


def _load_system_settings(path: Path) -> dict[str, str]:
    import json

    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(
            "usage: ubuntu-restore <backup|restore|install-timer> "
            "[--force] [--dir <path>]"
        )
        return 1

    command = argv[0]
    backup_dir = BACKUP_DIR
    force = False

    args = argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--dir" and i + 1 < len(args):
            backup_dir = Path(args[i + 1])
            i += 2
        elif args[i] == "--force":
            force = True
            i += 1
        else:
            print(f"error: unknown argument: {args[i]}", file=sys.stderr)
            return 1

    if command == "backup":
        return cmd_backup(backup_dir)
    if command == "restore":
        return cmd_restore(backup_dir, force=force)
    if command == "install-timer":
        return cmd_install_timer()
    print(f"error: unknown command: {command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
