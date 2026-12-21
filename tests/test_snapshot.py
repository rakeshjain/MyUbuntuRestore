"""Tests for the snapshot save/load/restore module."""

from __future__ import annotations

from pathlib import Path

import pytest

from ubuntu_restore.catalog import Catalog, Package, Setting
from ubuntu_restore.snapshot import ARCHIVE_NAME, load, save


def _sample_catalog(tmp_path: Path) -> Catalog:
    setting_file = tmp_path / "settings" / "example.conf"
    setting_file.parent.mkdir(parents=True)
    setting_file.write_text("key=value\n", encoding="utf-8")
    return Catalog(
        packages=(
            Package(source="apt", name="vim"),
            Package(source="pip", name="requests"),
        ),
        settings=(Setting(path=setting_file),),
    )


def test_save_creates_manifest_and_archive(tmp_path: Path) -> None:
    """Save writes manifest.json and settings.tar into backup dir."""
    catalog = _sample_catalog(tmp_path)
    backup_dir = tmp_path / "backup"

    save(catalog, backup_dir)

    assert (backup_dir / "manifest.json").exists()
    assert (backup_dir / ARCHIVE_NAME).exists()


def test_load_round_trip_preserves_catalog(tmp_path: Path) -> None:
    """Load returns the same catalog that was saved."""
    catalog = _sample_catalog(tmp_path)
    backup_dir = tmp_path / "backup"

    save(catalog, backup_dir)
    loaded = load(backup_dir)

    assert loaded.packages == catalog.packages
    assert loaded.settings == catalog.settings


def test_load_missing_manifest_raises(tmp_path: Path) -> None:
    """Loading a directory without manifest.json raises."""
    backup_dir = tmp_path / "backup"
    backup_dir.mkdir()

    with pytest.raises((OSError, ValueError)):
        load(backup_dir)


def test_settings_archive_contains_files(tmp_path: Path) -> None:
    """The tar archive contains the setting files."""
    import tarfile

    catalog = _sample_catalog(tmp_path)
    backup_dir = tmp_path / "backup"

    save(catalog, backup_dir)

    with tarfile.open(backup_dir / ARCHIVE_NAME, "r") as tar:
        names = tar.getnames()
    assert any("example.conf" in name for name in names)


def test_catalog_equality() -> None:
    """Catalog equality works for comparison."""
    a = Catalog(
        packages=(Package(source="apt", name="vim"),),
        settings=(),
    )
    b = Catalog(
        packages=(Package(source="apt", name="vim"),),
        settings=(),
    )
    c = Catalog(
        packages=(Package(source="apt", name="nano"),),
        settings=(),
    )
    assert a == b
    assert a != c
