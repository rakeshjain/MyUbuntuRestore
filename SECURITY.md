# Security Policy

## Supported versions

Only the latest release of `ubuntu-restore` receives security updates.

| Version | Supported |
|---------|-----------|
| 0.1.0   | :white_check_mark: |
| < 0.1.0 | :x: |

## Reporting a vulnerability

`ubuntu-restore` is a personal local-first backup tool maintained by one person. There is no dedicated security contact or security team.

If you find a security issue, open a public issue in this repository describing:

- The affected component and version
- Steps to reproduce the issue
- The observed impact and any suggested fix

Do not email credentials, API keys, tokens, or secrets. Do not post exploit code or working proof-of-concept payloads in the issue.

## Disclosure timeline

As a solo-maintained project there is no fixed SLA. Reports are reviewed as time permits, and fixes are shipped in the next release once verified.

## Scope

In scope:
- `src/ubuntu_restore/` source code
- GitHub Actions workflows under `.github/workflows/`

Out of scope:
- Issues in the host operating system (apt, pip, snap, systemd, gsettings)
- Issues in third-party dependencies
- Physical access to the machine running backups

## Backups contain secrets

`ubuntu-restore` backs up `~/.ssh`, `~/.gnupg`, and `~/.config` by default. These directories can contain private keys and credentials. Treat backup directories as sensitive: store them on encrypted media or in a private git remote you control. Never publish a backup directory to a public repository.
