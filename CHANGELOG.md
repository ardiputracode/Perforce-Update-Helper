# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-11-27

### Added

- `CHANGELOG.md` to track releases and behavior changes.
- The target revision is printed before execution (`[INFO] Target: ...`).
- Bare changelist/date input is accepted: `-r 12345` is normalized to `@12345`.
- `restore-missing` skips files opened for `delete` or `move/delete` so intentionally deleted or moved files are not restored.
- Friendly error message and hint when the `p4` executable is not found.
- Non-zero exit codes when sync, restore checks/downloads, or `p4 edit` fail, so schedulers and CI can detect failures.

### Fixed

- Workspace validation now checks `p4 info` stdout, stderr, and return code; unknown-client errors are written to stderr.
- `restore-missing` restores files at the selected revision instead of always syncing them to `#head`.
- `-q` no longer reports "up-to-date" after a successful sync; it prints a quiet completion message instead.
- `up-to-date` messages emitted on stdout are no longer treated as errors.
- Depot paths ending in `/...` are normalized instead of producing an invalid file spec.
- An empty `P4USER` no longer produces `p4 clients -u ""`.
- `-q` is not applied during preview, so the preview file list remains visible.
- Restore parsing handles file names containing `#` or ` - ` and ignores non-missing lines.
- Non-locale/Unicode output from `p4` no longer crashes the script.
- `p4` prompts no longer leave the script hanging (stdin is closed).

### Changed

- `p4 diff -sd` or `p4 opened` failures now abort restore and return a non-zero exit code.
- `p4 edit` is skipped during preview (documented explicitly).
- README updated to match actual behavior:
  - PowerShell quoting for `@changelist` and `@date` revisions.
  - CLI flag list (`-d`, `-u`, `-p`, `-c`, `-r`).
  - Preview/quiet interaction and preview-safe restore behavior.
  - Restore safety around `p4 delete` and `p4 move`.
  - Exit code guarantees and troubleshooting entries for DNS/VPN failures, missing `p4`, and failure summaries.

## [1.0.0] - 2026-10-27

### Added

- Initial release: one-command Perforce sync for a depot folder.
- Sync to latest revision (`#head`), a changelist (`@CL`), or a date (`@YYYY/MM/DD`).
- Preview mode (`-n`), force resync (`-f`), quiet mode (`-q`), and optional checkout (`--edit`).
- `restore-missing` (`-m`) to re-download files deleted locally outside Perforce.
- Pre-flight login and workspace validation with actionable error hints.
