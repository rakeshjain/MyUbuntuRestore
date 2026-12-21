"""Tests for the catalog discovery module."""

from __future__ import annotations

from pathlib import Path

from ubuntu_restore.catalog import (
    Package,
    discover,
    discover_apt,
    discover_apt_configs,
    discover_dotfiles,
    discover_settings,
    discover_system_settings,
)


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


def test_discover_apt_configs_collects_etc_files(tmp_path: Path, monkeypatch) -> None:
    """discover_apt_configs collects /etc/* files from installed packages."""
    pkg_vim = Package(source="apt", name="vim")
    pkg_nginx = Package(source="apt", name="nginx")
    pkg_pip = Package(source="pip", name="requests")

    def fake_run(cmd):
        if cmd == ["dpkg-query", "-L", "vim"]:
            return "/etc/vim/vimrc\n/usr/bin/vim\n/usr/share/vim\n"
        if cmd == ["dpkg-query", "-L", "nginx"]:
            return "/etc/nginx/nginx.conf\n/etc/nginx/sites-available/default\n/usr/sbin/nginx\n"
        return ""

    monkeypatch.setattr("ubuntu_restore.catalog._run", fake_run)

    configs = discover_apt_configs((pkg_vim, pkg_nginx, pkg_pip))

    paths = {str(p) for p in configs}
    assert "/etc/vim/vimrc" in paths
    assert "/etc/nginx/nginx.conf" in paths
    assert "/etc/nginx/sites-available/default" in paths
    assert "/usr/bin/vim" not in paths
    assert len(configs) == 3


def test_discover_dotfiles_includes_hidden_files(tmp_path: Path, monkeypatch) -> None:
    """discover_dotfiles includes .zshrc, .claude.json, .hermes/ and skips noise."""
    (tmp_path / ".zshrc").write_text("prompt=starship\n", encoding="utf-8")
    (tmp_path / ".claude.json").write_text('{"theme": "dark"}\n', encoding="utf-8")
    (tmp_path / ".hermes").mkdir()
    (tmp_path / ".cache").mkdir()
    (tmp_path / ".local").mkdir()
    (tmp_path / ".mozilla").mkdir()
    (tmp_path / "regular_file.txt").write_text("not hidden\n", encoding="utf-8")

    monkeypatch.setattr("ubuntu_restore.catalog.Path.home", lambda: tmp_path)

    settings = discover_dotfiles(tmp_path)

    paths = {str(s.path) for s in settings}
    assert str(tmp_path / ".zshrc") in paths
    assert str(tmp_path / ".claude.json") in paths
    assert str(tmp_path / ".hermes") in paths
    assert str(tmp_path / ".cache") not in paths
    assert str(tmp_path / ".local") not in paths
    assert str(tmp_path / ".mozilla") not in paths
    assert str(tmp_path / "regular_file.txt") not in paths


def test_discover_system_settings_snapshot(monkeypatch) -> None:
    """discover_system_settings returns a snapshot of gsettings values."""

    def fake_run(cmd):
        if cmd == ["gsettings", "list-schemas"]:
            return "org.gnome.desktop.interface\norg.gnome.desktop.wm.preferences\n"
        if cmd == ["gsettings", "list-keys", "org.gnome.desktop.interface"]:
            return "color-scheme\nfont-name\n"
        if cmd == ["gsettings", "list-keys", "org.gnome.desktop.wm.preferences"]:
            return "theme\n"
        if cmd == ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"]:
            return "'prefer-dark'\n"
        if cmd == ["gsettings", "get", "org.gnome.desktop.interface", "font-name"]:
            return "'Ubuntu 11'\n"
        if cmd == ["gsettings", "get", "org.gnome.desktop.wm.preferences", "theme"]:
            return "'Yaru'\n"
        return ""

    monkeypatch.setattr("ubuntu_restore.catalog._run", fake_run)

    settings = discover_system_settings()

    assert settings["org.gnome.desktop.interface::color-scheme"] == "'prefer-dark'"
    assert settings["org.gnome.desktop.interface::font-name"] == "'Ubuntu 11'"
    assert settings["org.gnome.desktop.wm.preferences::theme"] == "'Yaru'"


def test_discover_integration(tmp_path: Path, monkeypatch) -> None:
    """discover() wires packages, configs, dotfiles, and settings together."""
    (tmp_path / ".zshrc").write_text("zsh config\n", encoding="utf-8")
    (tmp_path / ".hermes").mkdir()

    def fake_run(cmd):
        if cmd == ["apt-mark", "showmanual"]:
            return "vim\n"
        if cmd == ["dpkg-query", "-L", "vim"]:
            return "/etc/vim/vimrc\n/usr/bin/vim\n"
        return ""

    monkeypatch.setattr("ubuntu_restore.catalog._run", fake_run)
    monkeypatch.setattr("ubuntu_restore.catalog.Path.home", lambda: tmp_path)

    cat = discover(home=tmp_path, setting_dirs=(tmp_path / ".bashrc",))

    assert any(p.name == "vim" and p.source == "apt" for p in cat.packages)
    assert any(str(p).endswith("/etc/vim/vimrc") for p in cat.config_files)
    assert any(str(s.path).endswith("/.zshrc") for s in cat.settings)
    assert any(str(s.path).endswith("/.hermes") for s in cat.settings)
