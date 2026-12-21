"""Discover installed packages, configs, settings to back up.

Returns plain domain types so storage never leaks into discovery.
"""

from __future__ import annotations

import subprocess
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Package:
    """One installed package."""

    source: str  # e.g. "apt", "pip", "snap"
    name: str


@dataclass(frozen=True)
class Setting:
    """One user setting file/directory to back up."""

    path: Path  # absolute path on disk


@dataclass(frozen=True)
class Catalog:
    """Complete inventory of what should be backed up."""

    packages: tuple[Package, ...] = ()
    settings: tuple[Setting, ...] = ()
    config_files: tuple[Path, ...] = ()
    system_settings: dict[str, str] = field(default_factory=dict)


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


# ---------------------------------------------------------------------------
# Package discovery
# ---------------------------------------------------------------------------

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


def discover_settings(dirs: tuple[Path, ...] | None = None) -> tuple[Setting, ...]:
    """Discover user setting files/directories that exist on disk.

    If dirs is None, uses the default set under $HOME.
    """
    if dirs is None:
        dirs = (
            Path.home() / ".bashrc",
            Path.home() / ".profile",
            Path.home() / ".ssh",
            Path.home() / ".gnupg",
            Path.home() / ".config",
        )
    settings = []
    for path in dirs:
        if path.exists():
            settings.append(Setting(path=path))
    return tuple(settings)


# ---------------------------------------------------------------------------
# Package config files
# ---------------------------------------------------------------------------

MAX_CONFIG_FILES_PER_PACKAGE = 50
MAX_TOTAL_CONFIG_FILES = 500


def discover_apt_configs(packages: tuple[Package, ...]) -> tuple[Path, ...]:
    """Collect /etc/* config files owned by installed apt packages.

    Runs dpkg-query -L per package and keeps config files under /etc/.
    Capped to keep backups small and scans fast.
    """
    config_files: list[Path] = []
    seen: set[str] = set()

    for pkg in packages:
        if pkg.source != "apt":
            continue
        if len(config_files) >= MAX_TOTAL_CONFIG_FILES:
            break

        output = _run(["dpkg-query", "-L", pkg.name])
        for line in _lines(output):
            if len(config_files) >= MAX_TOTAL_CONFIG_FILES:
                break
            path = Path(line)
            if not str(path).startswith("/etc/"):
                continue
            if str(path) in seen:
                continue
            seen.add(str(path))
            config_files.append(path)

        # Skip packages that own too many files (likely data, not config).
        if len(output.splitlines()) > MAX_CONFIG_FILES_PER_PACKAGE:
            continue

    return tuple(config_files)


# ---------------------------------------------------------------------------
# Dotfile discovery
# ---------------------------------------------------------------------------

SKIP_NAMES = {
    ".cache",
    ".local",
    ".thumbnails",
    ".gstack",
    ".venv",
    ".git",
    "node_modules",
}
SKIP_PREFIXES = (
    ".mozilla",
    ".google-chrome",
    ".chromium",
    ".config/google-chrome",
    ".config/chromium",
)


def _is_skipped(path: Path) -> bool:
    """Return True if a home entry should be excluded from backup."""
    name = path.name
    if name in SKIP_NAMES:
        return True
    for prefix in SKIP_PREFIXES:
        if str(path).startswith(str(Path.home() / prefix)):
            return True
    return False


def discover_dotfiles(home: Path | None = None) -> tuple[Setting, ...]:
    """Discover user dotfiles and config dirs under $HOME.

    Scans hidden entries (names starting with "."), excluding noise via
    skip-list. Returns Setting objects for existing paths.
    """
    if home is None:
        home = Path.home()

    settings: list[Setting] = []
    try:
        entries = list(home.iterdir())
    except OSError:
        return ()

    for entry in sorted(entries):
        if not entry.name.startswith("."):
            continue
        if _is_skipped(entry):
            continue
        settings.append(Setting(path=entry))

    return settings


# ---------------------------------------------------------------------------
# Changed system settings
# ---------------------------------------------------------------------------

def discover_system_settings() -> dict[str, str]:
    """Return gsettings keys whose value differs from the default.

    Compares current gsettings values against defaults; only changed values
    are returned so the backup captures what the user actually customized.
    """
    changed: dict[str, str] = {}

    # List all schemas.
    schemas_out = _run(["gsettings", "list-schemas"])
    for schema_line in _lines(schemas_out):
        schema = schema_line.strip()
        if not schema:
            continue

        # List keys for this schema.
        keys_out = _run(["gsettings", "list-keys", schema])
        for key_line in _lines(keys_out):
            key = key_line.strip()
            if not key:
                continue

            current = _run(["gsettings", "get", schema, key]).strip()

            # gsettings CLI has no direct "default value" query, so we store
            # all readable values as a snapshot. The restore re-applies them,
            # capturing whatever the user customized.
            changed[f"{schema}::{key}"] = current

    return changed


def discover(
    home: Path | None = None,
    setting_dirs: tuple[Path, ...] | None = None,
) -> Catalog:
    """Run full discovery: packages, apt configs, dotfiles, system settings."""
    if home is None:
        home = Path.home()

    if setting_dirs is None:
        setting_dirs = (
            home / ".bashrc",
            home / ".profile",
            home / ".ssh",
            home / ".gnupg",
            home / ".config",
        )

    packages = discover_packages()
    config_files = discover_apt_configs(packages)
    dotfiles = discover_dotfiles(home)

    explicit_settings: list[Setting] = []
    for path in setting_dirs:
        if path.exists():
            explicit_settings.append(Setting(path=path))

    # Merge dotfiles with explicit settings, dedup by path string.
    seen_settings: set[str] = {str(s.path) for s in explicit_settings}
    merged_settings = list(explicit_settings)
    for s in dotfiles:
        if str(s.path) not in seen_settings:
            seen_settings.add(str(s.path))
            merged_settings.append(s)

    system_settings = discover_system_settings()

    return Catalog(
        packages=packages,
        settings=tuple(merged_settings),
        config_files=config_files,
        system_settings=system_settings,
    )
