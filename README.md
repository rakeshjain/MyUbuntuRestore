# ubuntu-restore

Periodic backup and restore of Ubuntu apps and settings — get back to your flow after a crash or fresh reinstall.

`ubuntu-restore` is a personal local-first CLI. It scans your installed apps (apt, pip, snap) and user settings (dotfiles, SSH, GPG, config), then writes `manifest.json` + `settings.tar` to a backup directory. After you reinstall Ubuntu, one command replays your apps and settings so you're back to work fast.

**One command to back up:**
```
ubuntu-restore backup
```

**One command to restore:**
```
ubuntu-restore restore
```

**Automated daily backups:**
```
ubuntu-restore install-timer
```

## Features

- **Package discovery** — scans user-installed packages (`apt-mark showmanual`, `pip list`, `snap list`) plus apt-owned `/etc/*` config files via `dpkg-query -L`
- **Settings backup** — archives dotfiles (`~/.bashrc`, `~/.profile`, `~/.ssh`, `~/.gnupg`, `~/.config`) and hidden home entries into a tar
- **Manifest + archive** — `manifest.json` (package list) + `settings.tar` (settings) in your backup directory
- **Safe restore** — prompts before overwriting existing settings; use `--force` to skip the prompt
- **Scheduled backups** — `install-timer` sets up a systemd user timer that runs daily (persistent, catches up after reboot)
- **Dry-run preview** — `backup --dry-run` prints what would be backed up without writing anything
- **Local-first** — backups live on your machine; point `--dir` at a git clone if you want off-machine storage

## Install

```bash
# From source
git clone https://github.com/rakeshjain/MyUbuntuRestore.git
cd MyUbuntuRestore
uv pip install -e .

# Or run directly
uv run ubuntu-restore backup
```

## Usage

```
ubuntu-restore <backup|restore|install-timer> [--force] [--dir <path>] [--dry-run]
```

| Command | What it does |
|---------|--------------|
| `backup` | Scan packages and settings, write manifest + archive to `~/.local/share/ubuntu-restore` |
| `backup --dry-run` | Print what would be backed up without writing anything |
| `restore` | Unpack settings from the backup directory (prompts before overwriting) |
| `restore --force` | Restore without the overwrite confirmation prompt |
| `install-timer` | Install a systemd user timer for daily automatic backups |
| `--dir <path>` | Use a custom backup directory (e.g. a git clone for off-machine storage) |

### Example workflow

```bash
# Back up your current system
ubuntu-restore backup

# Later, on a fresh Ubuntu install
ubuntu-restore install-timer          # set up daily backups going forward
# Reinstall packages listed in manifest.json manually, then:
ubuntu-restore restore                # replay your settings
```

## Backup → restore flow

```
your Ubuntu system
      │
      ▼ ubuntu-restore backup
┌─────────────────┐
│ ~/.local/share/ │  manifest.json  (apt, pip, snap package list)
│ ubuntu-restore/ │  settings.tar   (dotfiles, SSH, GPG, config)
└─────────────────┘
      │
      ▼ fresh install + ubuntu-restore restore
your settings, replayed
```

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

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Usage error, missing backup directory, or I/O failure |

## Security

`ubuntu-restore` backs up `~/.ssh`, `~/.gnupg`, and `~/.config` by default. These directories can contain private keys and credentials. Treat backup directories as sensitive: store them on encrypted media or in a private git remote you control. Never publish a backup directory to a public repository. See [`SECURITY.md`](SECURITY.md) for how to report vulnerabilities.

## Documentation

- [`docs/USAGE.md`](docs/USAGE.md) — full command reference
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — module responsibilities and data flow
- [`ROADMAP.md`](ROADMAP.md) — planned work, priorities, and release policy

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for how to report bugs, propose features, and submit pull requests.

## License

[MIT](./LICENSE)