# AGENTS.md

## Project purpose

`ubuntu-restore` is a personal local-first CLI for backing up and restoring Ubuntu apps and settings after a crash or fresh reinstall. It scans installed packages (apt, pip, snap) and user settings (dotfiles, SSH, GPG, config), writes `manifest.json` + `settings.tar` to a backup directory, and replays them with `ubuntu-restore restore`. Backups live on your machine; use `--dir` for off-machine storage (e.g. a private git clone).

## Architecture

Discovery is separated from storage:

- `src/ubuntu_restore/catalog.py` — discovers packages and settings; returns plain `Catalog` domain types. Storage never leaks into discovery.
- `src/ubuntu_restore/snapshot.py` — save/load `manifest.json` + `settings.tar` (+ `system_settings.json`) to local storage; tar extract uses `filter="data"`.
- `src/ubuntu_restore/cli.py` — CLI: `backup`, `restore` (prompt / `--force`), `install-timer` (systemd user unit + daily persistent timer).

`Catalog` holds `packages: tuple[Package]`, `settings: tuple[Setting]`, `config_files: tuple[Path]`, `system_settings: dict[str, str]`.

## Technology stack

- Python 3.11+, stdlib only (no runtime dependencies)
- uv for environment management
- pytest + ruff for dev (declared in `pyproject.toml` `[dependency-groups]`)
- GitHub Actions CI

## Repository structure

```
src/ubuntu_restore/   cli.py, catalog.py, snapshot.py, __init__.py
tests/                test_cli.py, test_snapshot.py, test_catalog.py
docs/                 ARCHITECTURE.md, USAGE.md, designs/ubuntu-restore.md
.github/              CI workflow, PR + issue templates
pyproject.toml, uv.lock, README.md, CONTRIBUTING.md, LICENSE, SECURITY.md
```

## Application entry point

`ubuntu_restore.cli:main` — registered as the `ubuntu-restore` console script in `pyproject.toml`. Default backup dir: `~/.local/share/ubuntu-restore`.

## Build and test commands

```bash
uv sync --dev        # install dev dependencies (pytest, ruff)
uv run pytest        # run tests
uv run ruff check src/ tests/   # lint
uv run ubuntu-restore backup    # run the CLI directly
```

Install:
```bash
uv pip install -e .
```

## Coding conventions

- Follow existing conventions: meaningful variable names, no abbreviations, functions under 50 lines.
- Use conventional commits: `feat(scope): subject`, `fix(scope): subject`, `docs: ...`, `chore: ...`, `test: ...`, `security: ...`, `build: ...`, `refactor: ...`.
- Docstrings on public functions and modules.
- Prefer stdlib; do not add dependencies without justification.
- Preserve the discovery/storage separation. Do not let storage layout leak into catalog discovery.

## Security guardrails

- Never commit credentials, API keys, tokens, passwords, or secrets.
- `~/.ssh`, `~/.gnupg`, `~/.config` backups can contain private keys — treat backup directories as sensitive.
- Do not expose secret values in logs or error output.
- Before pushing, run `uv run pytest` and `uv run ruff check src/ tests/`.

## Configuration rules

- No environment variables required (local-first). All configuration via CLI flags: `--dir`, `--force`.
- Default backup dir: `~/.local/share/ubuntu-restore`.

## Definition of done

- Change is on a feature branch from `main` (e.g. `feat/<name>`, `fix/<name>`, `chore/<name>`).
- Tests added or updated for the changed behavior.
- `uv run pytest` passes.
- `uv run ruff check src/ tests/` is clean.
- Docs updated if behavior or CLI changed.
- Commit uses conventional commits.
- No secrets committed.

## Files requiring special care

- `src/ubuntu_restore/snapshot.py` — tar extraction uses `filter="data"`; changing it affects path-traversal safety.
- `src/ubuntu_restore/catalog.py` — `discover_system_settings` snapshots gsettings values; changing it affects what restore re-applies.
- `src/ubuntu_restore/cli.py` — `cmd_restore` prompts before overwrite; `install-timer` writes systemd units.
- `pyproject.toml` — the `ubuntu-restore` console script entry point and dev dependency versions.

## Documentation maintenance

Update docs alongside implementation changes. `README.md`, `docs/USAGE.md`, `docs/ARCHITECTURE.md` must match actual behavior.

## Git commit conventions

Conventional commits, imperative mood, subject ≤ 72 chars. Branch names: lowercase, hyphen-separated (`feat/`, `fix/`, `chore/`, `docs/`, `test/`, `security/`, `build/`, `refactor/`).

## Approval requirements

- Do not push directly to `main` — merge via PR.
- Do not force-push or rewrite existing history without explicit approval.
- Do not change repository visibility, secrets, or billing settings.
- Do not add production deployment automation without explicit authorization.

## Prohibited actions

- Never commit secrets, `.env` files, or credentials.
- Never use `pip`/`sudo pip` or `--break-system-packages`; use `uv`.
- Never modify Ubuntu's system Python.
- Never fabricate Git history, backdate commits, or manufacture historical activity.
- Never claim production readiness unless supported by evidence.
