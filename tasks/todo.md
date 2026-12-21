# Ubuntu App & Settings Backup/Restore

## Done
- Office-hours design doc (docs/designs/ubuntu-restore.md, APPROVED)
- plan-eng-review (pytest chosen as test framework)
- Scaffold Python project (uv init, pyproject.toml + pytest dev dep)
- Create feature branch from main
- Implement catalog module (discover_packages, discover_settings)
- Implement snapshot module (save/restore, local storage)
- Implement CLI (backup / restore commands)
- Add tests (pytest) for backup->restore round trip (8 tests pass)
- ruff lint clean
- Smoke test backup+restore passes
- Commit and open PR (#1 against main)

## Next (optional)
- Add systemd user timer for periodic scans
- Resolve open design questions (dotfiles scope, backup destination, package sources)
