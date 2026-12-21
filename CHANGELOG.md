# Changelog

All notable changes to `ubuntu-restore` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- `SECURITY.md` — vulnerability reporting process and backup-secrets guidance
- `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `AGENTS.md` — governance and coding-agent guardrails
- `.github/dependabot.yml` — weekly dependency updates for GitHub Actions and pip
- `.github/CODEOWNERS` — repository ownership
- Tests for `cmd_backup`, `cmd_restore` (missing dir, `--force`, prompt cancel), unknown command, and no-args usage

### Changed
- CI workflow hardened: uv dependency caching, `pytest --cov` with `coverage.xml` artifact upload, concurrency group with cancel-in-progress, minimal `contents:read` permissions
- `discover_system_settings` docstring corrected — it snapshots all readable gsettings values, not a changed-from-default diff
- `.gitignore` excludes coverage outputs (`coverage.xml`, `htmlcov/`, `.coverage`)

## [0.1.0] — 2026-12-21

### Added
- `catalog` module: discover apt (`apt-mark showmanual`), pip (`pip list`), snap (`snap list`), apt `/etc` config files via `dpkg-query -L`, dotfiles under `$HOME`, gsettings snapshot
- `snapshot` module: save/load `manifest.json` + `settings.tar` (+ `system_settings.json`) to local backup dir; tar extract with `filter="data"`
- CLI: `backup`, `restore` (prompt before overwrite, `--force` skips), `install-timer` (systemd user unit + daily persistent timer)
- Tests: 12 tests passing (backup→restore round trip, catalog discovery, snapshot save/load)
- CI workflow: ruff lint + pytest on push/PR to `main`
- Project scaffolding: README, CONTRIBUTING, LICENSE (MIT), pyproject.toml, uv.lock, `.github/` PR and issue templates, docs
