# Command Reference

`ubuntu-restore` is a small CLI for backing up and restoring Ubuntu apps and settings.

```
ubuntu-restore <backup|restore|install-timer> [--force] [--dir <path>] [--dry-run]
```

## `backup`

Scans user-installed packages (apt, pip, snap) and user settings (dotfiles, SSH, GPG, config), then writes:

- `manifest.json` — the package catalog
- `settings.tar` — archived setting files

Default location: `~/.local/share/ubuntu-restore`

```bash
ubuntu-restore backup
# backup complete: 2116 packages, 5 settings -> /home/user/.local/share/ubuntu-restore
#   archive: /home/user/.local/share/ubuntu-restore/settings.tar
```

Preview without writing:

```bash
ubuntu-restore backup --dry-run
```

Use `--dir` to back up elsewhere (e.g. a git clone for off-machine storage):

```bash
ubuntu-restore backup --dir ~/Dropbox/ubuntu-restore
```

## `restore`

Unpacks the settings archive from a backup directory onto your home directory.

Package reinstall is OS-level — `restore` does not reinstall packages for you. Reinstall packages from `manifest.json` manually, then run `restore` to replay settings.

```bash
ubuntu-restore restore
# settings restored from /home/user/.local/share/ubuntu-restore
# note: package reinstall is OS-level; reinstall packages from .../manifest.json manually
```

If setting paths already exist, `restore` prompts before overwriting. Skip the prompt with `--force`:

```bash
ubuntu-restore restore --force
```

## `install-timer`

Installs a systemd user timer that runs `ubuntu-restore backup` daily (`Persistent=true`, so it catches up after a reboot).

```bash
ubuntu-restore install-timer
# installed systemd user timer: ubuntu-restore.timer
#   service: /home/user/.config/systemd/user/ubuntu-restore.service
#   timer:   /home/user/.config/systemd/user/ubuntu-restore.timer
#   runs:    daily (persistent, catches up after reboot)
```

Requires `ubuntu-restore` on your PATH (`uv pip install -e .` or equivalent).

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Usage error, missing backup directory, or I/O failure |

## Storage layout

Inside the backup directory:

```
manifest.json       # JSON catalog of packages and setting paths
settings.tar        # tar archive of setting files/directories
system_settings.json # gsettings snapshot (written when system settings exist)
```

## Default setting paths backed up

- `~/.bashrc`
- `~/.profile`
- `~/.ssh/`
- `~/.gnupg/`
- `~/.config/`

Only paths that exist are backed up; missing ones are skipped. Browser profiles and keyrings are excluded by default.