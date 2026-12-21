# Roadmap

`ubuntu-restore` is a personal local-first backup tool. This roadmap reflects actual functionality, known limitations, and genuine maintenance items — no aspirational features that aren't requested.

## Critical

### Fix: `discover_system_settings` may overwrite fresh-install defaults
**Problem:** `discover_system_settings` snapshots every readable gsettings key/value, including values unchanged from their defaults. On restore, those defaults are re-applied, which can overwrite a fresh install's intentional defaults.
**Impact:** User settings on a fresh install may be clobbered by stale snapshot values.
**Solution:** Document the full-snapshot behavior honestly (done in code docstring). Optionally gate restore on changed-from-default only when a default-value query becomes available.
**Acceptance criteria:** Restore does not silently overwrite system defaults the user never touched.
**Dependencies:** None.
**Priority:** Critical.

### Add secret scanning to CI
**Problem:** Backups include `~/.ssh`, `~/.gnupg`, `~/.config` which can hold private keys and credentials. No secret scanning runs in CI.
**Impact:** Credentials could be committed and exposed.
**Solution:** Add a secret-scanning step to the CI workflow.
**Acceptance criteria:** CI fails when a tracked file contains a plausible secret.
**Dependencies:** GitHub secret scanning or a lightweight local scanner.
**Priority:** Critical.

## High

### Add type checking to CI
**Problem:** Code uses type annotations but no type checker runs in CI.
**Impact:** Type errors surface only at runtime.
**Solution:** Add `mypy` (via uv) as a dev dependency and a CI step; run locally with `uv run mypy src/`.
**Acceptance criteria:** `uv run mypy src/` is clean and runs in CI.
**Dependencies:** mypy via uv.
**Priority:** High.

### Measure and report test coverage
**Problem:** Coverage is generated in CI but no coverage threshold or gating exists; some modules (cli.py at ~34%, snapshot.py restore path) are undertested.
**Impact:** Untested behavior can regress unnoticed.
**Solution:** Add a coverage threshold gate (e.g. fail below 80%) and add tests for the CLI restore overwrite prompt and `snapshot.restore` extraction.
**Acceptance criteria:** Coverage meets threshold; CLI restore paths tested.
**Dependencies:** pytest-cov (already added).
**Priority:** High.

## Medium

### Add CHANGELOG.md release entries for 0.1.0
**Problem:** Changelog has an Unreleased section and a 0.1.0 entry derived from git history, but no formal release process ties versions to changelog entries.
**Impact:** Release notes are manual and may drift.
**Solution:** Keep CHANGELOG updated with each release; link to git tags.
**Acceptance criteria:** Each release has a dated changelog section matching its git tag.
**Dependencies:** None.
**Priority:** Medium.

### Add ROADMAP.md (this document) to repository navigation
**Problem:** No single place lists planned work and priorities.
**Impact:** Contributors can't see what's next.
**Solution:** Keep this file current; reference it from README.
**Acceptance criteria:** README links to ROADMAP.md.
**Dependencies:** None.
**Priority:** Medium.

### Pin Actions versions and add workflow permissions review
**Problem:** CI uses `actions/checkout@v4`, `astral-sh/setup-uv@v3`, `actions/upload-artifact@v4` — pinned, good. But no periodic review that permissions remain minimal.
**Impact:** Permissions could drift to overly broad over time.
**Solution:** Add a CODEOWNERS entry for `.github/workflows/` and review permissions on each change.
**Acceptance criteria:** Workflow files remain `contents:read` where possible.
**Dependencies:** None.
**Priority:** Medium.

## Future enhancements

- Flatpak package source (only if requested — not universally installed, YAGNI now)
- cargo / npm-global package sources (only if requested)
- Non-Linux scheduler fallback (systemd is Linux-only; cron alternative documented only if needed)
- Git-remote backup destination beyond `--dir` pointing at a git clone (documented limitation, not planned)

## Release policy

Versions follow semantic versioning. Current version: 0.1.0 (early MVP, personal utility). No 1.0.0 until the tool is proven across reinstalls and restore paths are fully tested. Release tags and GitHub Releases created only after maintainer approval.
