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
- `Catalog(packages, settings, config_files, system_settings)` — the complete inventory

`system_settings` is a `dict[str, str]` snapshot of gsettings keys/values, written to `system_settings.json` in the backup directory.

## Storage layout

```
<backup-dir>/
  manifest.json         # JSON: list of packages + setting paths
  settings.tar          # tar archive of setting files/directories
  system_settings.json  # gsettings snapshot (written when present)
```

## Safety

- Tar extraction uses `filter="data"` and skips members rejected by the data filter (absolute links, outside-destination paths), preventing path-traversal on restore.
- `restore` prompts before overwriting existing settings; `--force` skips the prompt.

## Design principles

- **Local-first:** backups live on your machine; use `--dir` for off-machine storage.
- **One owner per piece of state:** `manifest.json` is the single source of truth for what to restore.
- **Safe by default:** `restore` prompts before overwriting existing settings; `--force` skips the prompt.
- **Graceful degradation:** missing dotfile paths are skipped without error; `flatpak` is not scanned (not universally installed).

## What v1 deliberately excludes

- Browser profiles (large, volatile)
- Keyrings / secrets
- cargo / npm-global package sources (not universally installed)
- Git-remote backup destination (use `--dir` pointing at a git clone instead)