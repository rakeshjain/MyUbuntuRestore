# ubuntu-restore

Periodic backup and restore of Ubuntu apps and settings — get back to your flow after a crash or fresh reinstall.

## What it does

`ubuntu-restore` scans your installed apps (apt, pip, snap) and user settings (dotfiles, SSH, GPG, config), then backs them up to a local directory. After you reinstall Ubuntu, one command replays your apps and settings so you're back to work fast.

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

- **Package discovery** — scans user-installed packages (`apt-mark showmanual`, `pip list`, `snap list`)
- **Settings backup** — archives dotfiles (`~/.bashrc`, `~/.profile`, `~/.ssh`, `~/.gnupg`, `~/.config`) into a tar
- **Manifest + archive** — `manifest.json` (package list) + `settings.tar` (settings) in your backup directory
- **Safe restore** — prompts before overwriting existing settings; use `--force` to skip the prompt
- **Scheduled backups** — `install-timer` sets up a systemd user timer that runs daily (persistent, catches up after reboot)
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
ubuntu-restore <backup|restore|install-timer> [--force] [--dir <path>]
```

| Command | What it does |
|---------|--------------|
| `backup` | Scan packages and settings, write manifest + archive to `~/.local/share/ubuntu-restore` |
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

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for how to report bugs, propose features, and submit pull requests.

## Roadmap

See [ROADMAP.md](./ROADMAP.md) for planned work, priorities, and release policy.

## License

[MIT](./LICENSE)
