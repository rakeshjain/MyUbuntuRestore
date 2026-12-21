# Contributing to ubuntu-restore

Thanks for contributing! `ubuntu-restore` is a personal utility for backing up and restoring Ubuntu apps and settings. Here's how to get involved.

## Reporting bugs

Open an issue using the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md). Include:

- Your Ubuntu version
- The command you ran (`ubuntu-restore backup`, `restore`, or `install-timer`)
- The full error output
- Steps to reproduce

## Suggesting features

Open an issue using the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md). Describe the use case and why it matters.

## Submitting changes

1. Fork the repo and create a branch from `main`:
   ```
   git checkout -b feat/your-change
   ```
2. Make your change. Keep functions under 50 lines and use meaningful variable names.
3. Add or update tests under `tests/`.
4. Run the checks:
   ```
   uv run pytest
   uv run ruff check src/ tests/
   ```
5. Commit using [conventional commits](https://www.conventionalcommits.org/):
   ```
   git commit -m "feat(cli): add your change"
   ```
6. Push and open a pull request against `main`.

## Development setup

```bash
git clone https://github.com/rakeshjain/MyUbuntuRestore.git
cd MyUbuntuRestore
uv sync --dev      # installs pytest and ruff
uv run pytest      # run tests
uv run ruff check src/ tests/   # lint
```

## License

By contributing, you agree your contributions are licensed under the [MIT License](./LICENSE).
