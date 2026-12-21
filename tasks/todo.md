# Ubuntu App & Settings Backup/Restore

## In Progress
- Implement intelligent discovery in catalog.py (apt configs, dotfiles, system settings)
- Add tests for new discovery functions

## Todo
- Update snapshot.py serialization for config_files + system_settings
- Update docs/USAGE.md and docs/ARCHITECTURE.md
- Run tests (pytest) and lint (ruff)
- Smoke test backup manifest includes .zshrc, .claude.json, .hermes/, package /etc/ configs
- Commit on feature branch, open PR, merge to main, delete branch

## Done
- Office-hours design doc (docs/designs/ubuntu-restore.md, APPROVED)
- plan-eng-review (pytest chosen as test framework)
- Scaffold Python project (uv init, pyproject.toml + pytest dev dep)
- Create feature branch from main
- Implement catalog module (discover_packages, discover_settings)
- Implement snapshot module (save/restore, local storage)
- Implement CLI (backup / restore / install-timer commands)
- Add tests (pytest) for backup->restore round trip (12 tests pass)
- ruff lint clean
- Smoke test backup+restore passes
- Commit and open PR (#1 against main)
- Add systemd user timer install command (ubuntu-restore install-timer)
- Merge PR #1 to main
- Professional docs scaffolding (README, LICENSE, CONTRIBUTING, USAGE, ARCHITECTURE, .github/, pyproject metadata)
- Merge PR #2 to main
- Scope apt to user-installed packages (apt-mark showmanual)
