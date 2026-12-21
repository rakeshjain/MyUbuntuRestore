"""Save and restore a backup snapshot to local storage.

Storage layout inside the backup directory:
  manifest.json   - JSON catalog of packages and setting paths
  settings.tar    - tar archive of the setting files/directories
"""

from __future__ import annotations

import json
import tarfile
from pathlib import Path

from .catalog import Catalog, Package, Setting

MANIFEST_NAME = "manifest.json"
ARCHIVE_NAME = "settings.tar"
SYSTEM_SETTINGS_NAME = "system_settings.json"


def _package_to_dict(pkg: Package) -> dict[str, str]:
    return {"source": pkg.source, "name": pkg.name}


def _package_from_dict(data: dict[str, str]) -> Package:
    return Package(source=data["source"], name=data["name"])


def _setting_to_dict(setting: Setting) -> dict[str, str]:
    return {"path": str(setting.path)}


def _setting_from_dict(data: dict[str, str]) -> Setting:
    return Setting(path=Path(data["path"]))


def _config_file_to_dict(path: Path) -> dict[str, str]:
    return {"path": str(path)}


def _config_file_from_dict(data: dict[str, str]) -> Path:
    return Path(data["path"])


def save(catalog: Catalog, backup_dir: Path) -> None:
    """Write manifest.json, system_settings.json, and settings.tar into backup_dir."""
    backup_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "packages": [_package_to_dict(pkg) for pkg in catalog.packages],
        "settings": [_setting_to_dict(setting) for setting in catalog.settings],
        "config_files": [_config_file_to_dict(path) for path in catalog.config_files],
    }
    (backup_dir / MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )

    if catalog.system_settings:
        (backup_dir / SYSTEM_SETTINGS_NAME).write_text(
            json.dumps(catalog.system_settings, indent=2), encoding="utf-8"
        )

    with tarfile.open(backup_dir / ARCHIVE_NAME, "w") as tar:
        for setting in catalog.settings:
            if setting.path.exists():
                tar.add(setting.path, arcname=str(setting.path))
        for path in catalog.config_files:
            if path.exists():
                tar.add(path, arcname=str(path))


def load(backup_dir: Path) -> Catalog:
    """Load a catalog from a backup directory."""
    manifest = json.loads(
        (backup_dir / MANIFEST_NAME).read_text(encoding="utf-8")
    )
    packages = tuple(
        _package_from_dict(item) for item in manifest.get("packages", [])
    )
    settings = tuple(
        _setting_from_dict(item) for item in manifest.get("settings", [])
    )
    config_files = tuple(
        _config_file_from_dict(item) for item in manifest.get("config_files", [])
    )

    system_settings: dict[str, str] = {}
    system_settings_path = backup_dir / SYSTEM_SETTINGS_NAME
    if system_settings_path.exists():
        system_settings = json.loads(
            system_settings_path.read_text(encoding="utf-8")
        )

    return Catalog(
        packages=packages,
        settings=settings,
        config_files=config_files,
        system_settings=system_settings,
    )


def _extract_member(tar: tarfile.TarFile, member: tarfile.TarInfo, dest: Path) -> None:
    """Extract one member, skipping members the data filter rejects."""
    try:
        tar.extract(member, path=dest, filter="data")
    except (tarfile.AbsoluteLinkError, tarfile.OutsideDestinationError):
        return


def restore(catalog: Catalog, backup_dir: Path) -> None:
    """Restore packages are not reinstalled here (package reinstall is OS-level,
    handled by the CLI). Unpacks the settings archive onto disk."""
    archive = backup_dir / ARCHIVE_NAME
    if not archive.exists():
        return
    with tarfile.open(archive, "r") as tar:
        for member in tar.getmembers():
            _extract_member(tar, member, Path.home())
