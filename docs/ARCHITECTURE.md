# Architecture

`ubuntu-restore` follows a two-part Shape-2 design: **discovery** is separated from **storage**, so the storage layout never leaks into package scanning.

## Modules

| Module | Responsibility |
|--------|----------------|
| `src/ubuntu_restore/catalog.py` | Discover installed packages and user settings; return plain domain types |
| `src/ubuntu_restore/snapshot.py` | Save/load `manifest.json` + `settings.tar` to local storage; unpack on restore |
| `src/ubuntu_restore/cli.py` | Command-line interface: `backup`, `restore`, `install-timer` |

## Data flow

### Backup

```
cli.cmd_backup
   │
   ▼
catalog.discover()          # scan apt / pip / snap + dotfiles
   │
   ▼
Catalog (packages + settings)
   │
   ▼
snapshot.save()             # write manifest.json + settings.tar
   │
   ▼
~/.local/share/ubuntu-restore/
```

### Restore

```
cli.cmd_restore
   │
   ▼
snapshot.load()             # read manifest.json
   │
   ▼
Catalog
   │
   ▼
snapshot.restore()          # unpack settings.tar onto $HOME
```

## Domain types

- `Package(source, name)` — one installed package (apt / pip / snap)
- `Setting(path)` — one user setting file/directory
- `Catalog(packages, settings)` — the complete inventory

## Storage layout

```
<backup-dir>/
  manifest.json   # JSON: list of packages + setting paths
  settings.tar    # tar archive of setting files/directories
```

## Design principles

- **Local-first:** backups live on your machine; use `--dir` for off-machine storage.
- **One owner per piece of state:** `manifest.json` is the single source of truth for what to restore.
- **Safe by default:** `restore` prompts before overwriting existing settings; `--force` skips the prompt.
- **Graceful degradation:** `flatpak` is scanned only when installed; missing dotfile paths are skipped without error.

## What v1 deliberately excludes

- Browser profiles (large, volatile)
- Keyrings / secrets
- cargo / npm-global package sources (not universally installed)
- Git-remote backup destination (use `--dir` pointing at a git clone instead)
