"""Discover installed packages and settings to back up.

Returns plain domain types so storage never leaks into discovery.
"""

from __future__ import annotations

import subprocess
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Package:
    """One installed package."""

    source: str  # e.g. "apt", "pip", "snap"
    name: str


@dataclass(frozen=True)
class Setting:
    """One user setting file to back up."""

    path: Path  # absolute path on disk


@dataclass(frozen=True)
class Catalog:
    """Complete inventory of what should be backed up."""

    packages: tuple[Package, ...] = ()
    settings: tuple[Setting, ...] = ()


def _run(cmd: list[str]) -> str:
    """Run a command and return its stdout, or empty string on failure."""
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, check=False, timeout=60
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout


def _lines(text: str) -> Iterable[str]:
    return (line.strip() for line in text.splitlines() if line.strip())


def discover_apt() -> tuple[Package, ...]:
    """List manually (user) installed apt packages.

    Uses apt-mark showmanual so system auto-installed dependencies are not
    included; the backup focuses on packages the user deliberately installed.
    """
    output = _run(["apt-mark", "showmanual"])
    return tuple(Package(source="apt", name=name) for name in _lines(output))


def discover_pip() -> tuple[Package, ...]:
    """List globally installed pip packages."""
    output = _run(["pip", "list", "--format=columns"])
    packages = []
    for line in _lines(output):
        parts = line.split()
        if len(parts) >= 2 and parts[0].lower() not in ("package", "warning"):
            packages.append(Package(source="pip", name=parts[0]))
    return tuple(packages)


def discover_snap() -> tuple[Package, ...]:
    """List installed snap packages."""
    output = _run(["snap", "list"])
    packages = []
    for line in _lines(output):
        parts = line.split()
        if len(parts) >= 1 and parts[0].lower() not in ("name", "warning"):
            packages.append(Package(source="snap", name=parts[0]))
    return tuple(packages)


def discover_packages() -> tuple[Package, ...]:
    """Discover all installable packages from known sources."""
    packages: list[Package] = []
    packages.extend(discover_apt())
    packages.extend(discover_pip())
    packages.extend(discover_snap())
    return tuple(packages)


DEFAULT_SETTING_DIRS = (
    Path.home() / ".bashrc",
    Path.home() / ".profile",
    Path.home() / ".ssh",
    Path.home() / ".gnupg",
    Path.home() / ".config",
)


def discover_settings(dirs: tuple[Path, ...] = DEFAULT_SETTING_DIRS) -> tuple[Setting, ...]:
    """Discover user setting files/directories that exist on disk."""
    settings = []
    for path in dirs:
        if path.exists():
            settings.append(Setting(path=path))
    return tuple(settings)


def discover(dirs: tuple[Path, ...] = DEFAULT_SETTING_DIRS) -> Catalog:
    """Run full discovery: packages + settings."""
    return Catalog(
        packages=discover_packages(),
        settings=discover_settings(dirs),
    )
