"""Tests for the catalog discovery module."""

from __future__ import annotations

from pathlib import Path

from ubuntu_restore.catalog import Package, discover_apt, discover_settings


def test_discover_settings_skips_missing_paths(tmp_path: Path) -> None:
    """Missing paths are skipped without error."""
    existing = tmp_path / "existing"
    existing.mkdir()
    missing = tmp_path / "does_not_exist"

    settings = discover_settings(dirs=(existing, missing))

    assert len(settings) == 1
    assert settings[0].path == existing


def test_discover_settings_includes_existing_paths(tmp_path: Path) -> None:
    """Existing paths are included."""
    existing = tmp_path / "existing"
    existing.mkdir()

    settings = discover_settings(dirs=(existing,))

    assert len(settings) == 1
    assert settings[0].path == existing


def test_discover_apt_returns_user_installed_packages(monkeypatch) -> None:
    """discover_apt parses apt-mark showmanual output."""

    def fake_run(cmd):
        assert cmd == ["apt-mark", "showmanual"]
        return "vim\nnginx\npython3-pip\n"

    monkeypatch.setattr("ubuntu_restore.catalog._run", fake_run)

    packages = discover_apt()

    assert packages == (
        Package(source="apt", name="vim"),
        Package(source="apt", name="nginx"),
        Package(source="apt", name="python3-pip"),
    )


def test_package_equality() -> None:
    """Package is a frozen dataclass value object."""
    assert Package(source="apt", name="vim") == Package(source="apt", name="vim")
    assert Package(source="apt", name="vim") != Package(source="pip", name="vim")
