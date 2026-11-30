# 📦 Perforce Update Helper

> **Update your Perforce files with one command. No manual clicking in P4V.**

One script. One command. Always up-to-date.

---

## 📌 1. Overview

This document uses a few Perforce terms. Quick glossary:

- **Depot** = the central server folder that holds the "master" files.
- **Workspace (client)** = your local copy setup on your computer.
- **P4V** = the Perforce visual (desktop) app.
- **p4** = the Perforce command-line tool.
- **Changelist (CL)** = a numbered snapshot/version of changes.
- **#head** = the latest version.

The **Perforce Update Helper** is an internal distribution utility built with Python 3 and the Perforce CLI (`p4`). It automates the process of fetching the latest revision of a Perforce depot folder with a single command, removing the need for manual interaction with P4V (Perforce Visual Client).

The tool supports syncing to the latest revision (`#head`), a specific changelist (`@CL`), or a specific date (`@YYYY/MM/DD`), with optional preview, force resync, quiet mode, restore of locally deleted files, and post-sync checkout for editing.

**Main Objective:** Reduce repeated manual update steps after the initial Perforce setup, and help keep everyone's local folder in sync with the depot.

---

## 🎯 2. Problem Statement

### 📊 2.1 Manual Update Bottlenecks

**Old way:** Open P4V → pick workspace → find folder → Get Latest → repeat.

Getting the latest files used to take several manual steps in P4V.

| Problem | What happens |
|---|---|
| 🔢 Many manual steps | Open P4V, check workspace, find folder, click Get Latest — every time. |
| 💰 Easy mistakes | Wrong workspace, wrong folder, or forgetting to force re-download. |
| 🔁 Repeated work | The same clicks are needed for every update. |
| ⚠️ Missed files | Files deleted on your PC are not re-downloaded by a normal Get Latest. |

**Impact:** More manual work, higher chance of using old files, and different results across the team.

### 🐞 2.2 Files Deleted on Your PC Are Not Re-downloaded

Perforce remembers which files you already have (a "have list" on the server). If you delete a file using Windows Explorer (not through Perforce), the server still thinks you have it. So a normal `p4 sync` says "up-to-date" and never brings the file back.

**Impact:** Missing files may only be noticed when a build or test fails.

---

## 💡 3. The Solution

The Perforce Update Helper does the whole update for you:

- **One command** (or one click with a `.bat` shortcut) syncs a folder to the latest version.
- Can run **automatically** with Task Scheduler.
- **`restore-missing`** brings back only files deleted on your PC, without re-downloading everything.
- All settings are stored at the top of the script, so you type arguments only when needed.
- Checks login and workspace first, with clear error messages and hints.

You can **Preview** first (see what will happen) or run the **Real Sync**. Rule of thumb:

> Preview → Review → Run → Check result

---

## 📊 4. Sync Engine

From the Perforce depot to your local folder.

The tool updates your local folder to the requested revision using `p4 sync`. It does not delete files that Perforce did not track; it brings your folder in line with the chosen revision.

### 🔄 Main Workflow

Configure Settings → Run Preview (optional) → Review Output → Execute Sync → Validate Results

### ✨ Key Features

| Feature | Description |
|---|---|
| 🔗 Revision Flexibility | Sync to `#head`, a changelist (`@12345`), or a date (`@2026/10/27`). |
| 🔍 Pre-flight Validation | Checks connection, login, and workspace before syncing. |
| 🔢 Restore Missing Files | Detects files deleted locally (`p4 diff -sd`) and re-downloads only those. |
| 📝 Advanced Options | Preview, force resync, quiet mode, and optional `p4 edit` checkout. |
| 👁️ Dry Run Capability | Preview mode (`-n`) shows what will happen without downloading anything. |
| 📋 Detailed Reporting | Clear console output with automatic hints for common errors. |
| 💾 Safe Deletion Handling | Skips files opened for `delete`/`move-delete` so intentional deletions are not restored. |

### 🚀 How to Use

1. **Prepare Settings:** Fill in the `SETTING DEFAULT` block at the top of the script (or pass via CLI).
2. **Run Preview (recommended first):** `python perforce_update_helper.py -n`
3. **Review Output:** Check the list of files that will be synced.
4. **Execute Sync:** Run without `-n` to perform the real sync.
5. **Restore Missing (optional):** Add `-m` to re-download locally deleted files.
6. **Validate:** Confirm the final `[DONE]` message and exit code.

> ⚠️ **Important:** Always verify the depot path and workspace before running, especially with `-f` (force), which overwrites all local files.

---

## 🤖 5. Sync Execution Modes

Choosing between speed, safety, and precision.

The Perforce Update Helper provides several execution modes to match the task at hand.

### 🔄 Comparison of Modes

| Feature | Default Sync | Preview (`-n`) | Force (`-f`) | Restore Missing (`-m`) |
|---|---|---|---|---|
| Downloads files | Yes | No | Yes (all) | Yes (missing only) |
| Overwrites local changes | No | No | Yes (all) | No |
| Speed | Fast | Instant | Slow (all files) | Fast |
| Best For | Routine updates | Safe review before action | Re-sync everything | Recover deleted files |

### 📋 Option Reference

| Option | Behavior |
|---|---|
| *(default)* | Sync folder to requested revision; skips unchanged files. |
| `-n` / `--preview` | Show what will be done, download nothing. |
| `-m` / `--restore-missing` | Re-download files deleted locally (skips `p4 delete`/`move-delete`). |
| `-f` / `--force` | Force re-download of all files, overwriting local changes. |
| `-q` / `--quiet` | Reduce output (`p4 sync -q`); disabled during preview. |
| `--edit` | Checkout all files (`p4 edit`) after sync. |

### 🚀 How to Use (via Command Line)

```bash
python perforce_update_helper.py                      # use all settings in script
python perforce_update_helper.py -n                   # preview only
python perforce_update_helper.py -m                   # sync + restore missing files
python perforce_update_helper.py -d //depot/folder2   # override depot path
python perforce_update_helper.py -r "@12345"          # sync to changelist (quote in PowerShell)
python perforce_update_helper.py -r 12345             # same, without @
python perforce_update_helper.py -r "@2026/10/27"     # sync to a date
python perforce_update_helper.py --no-restore-missing # disable an option set True in script
```

> ⚠️ **Validation Warning:** Always run a Preview (`-n`) first when unsure. Force mode (`-f`) overwrites locally modified files that were not checked out with `p4 edit`.

---

## 🔄 6. Workflow Comparison

The following comparison illustrates how the tool simplifies asset updates.

### 📊 Asset Update Workflow

| Before — Manual (P4V) | After — Perforce Update Helper |
|---|---|
| Open P4V, verify workspace | Run one command (or click `.bat`) |
| Manually locate folder in Depot | Depot path stored in settings |
| Click Get Latest Revision | Automated `p4 sync` |
| Manually force re-download if files missing | `restore-missing` detects and re-downloads only missing files |
| Wrong workspace/folder risk | Workspace is validated before sync; depot path comes from settings |
| Manual log keeping | Console output + exit codes for schedulers |

### 🐞 Troubleshooting & Verification

| Before — Manual Workflow | After — Perforce Update Helper |
|---|---|
| Guess why a file is missing | Check console output and exit code |
| Manually verify file integrity | Re-run with `-n` to preview, or `-f` to force |
| Re-download everything if unsure | `restore-missing` targets only missing files |
| Manual steps every update | One command, automatable via Task Scheduler |

**Key Difference:** The tool replaces manual, error-prone coordination with an automated, verifiable, and preview-first synchronization process.

---

## 💥 7. Workflow Impact

### 🔽 Less Manual Work

- Replaces repeated P4V navigation with a single command (`p4 sync`).
- Stores connection settings and options in one place (SETTING DEFAULT block) or via CLI flags.
- Recovers locally deleted files automatically when `-m` / `--restore-missing` is used.

### 📐 Revision & Recovery

- Uses the depot path as the single source of truth for the synced folder.
- Syncs to a chosen revision (`#head`, `@CL`, or `@date`) so the target is explicit.
- With `-m`, re-downloads files deleted locally outside Perforce (which a plain sync would skip).

### ⚡ More Efficient Workflows

- Default sync skips files already up-to-date (standard `p4 sync` behavior).
- `-q` / `--quiet` reduces output for unattended/scheduled runs.
- Can be scheduled via Task Scheduler; returns non-zero exit codes on failure.

### 🛡️ Quality and Reliability

- Preview mode (`-n`) shows what will happen without downloading anything.
- Pre-flight checks (login, workspace) with hints for common errors (SSL, login, trust, connection).
- Non-zero exit codes when sync, restore checks/downloads, or `p4 edit` fail.

---

## 📥 8. Download & User Guides

### 📦 Tool Information

| Item | Details |
|---|---|
| Tool Name | Perforce Update Helper |
| Version | v1.1.0 (see CHANGELOG.md) |
| Supported Platform | Windows (Python 3.9+ & Perforce CLI) |
| Supported Revisions | `#head`, `@CL`, `@YYYY/MM/DD` |
| Developer / Owner | Ardi Putra |
| Download Link | _<paste download URL here>_ |

### 💻 Installation

1. Install **Python 3.9+** (verify: `python --version`).
2. Install the **Perforce CLI (Helix Core Command-Line Client)** and ensure `p4` is in `PATH` (verify: `p4 -V`). Open a new terminal after install.
3. Ensure you have a Perforce workspace (client).
4. Configure `p4` (run `p4 info` to verify `User name`, `Client name`, `Server address`).

### ⚙️ Configuration Setup

Open `perforce_update_helper.py` and edit the **SETTING DEFAULT** block at the top of the file.

#### Step 1: Connection & Location

| Setting | Status | Description |
|---|---|---|
| `DEFAULT_DEPOT_PATH` | **Required** | Depot folder path on the server (starts with `//`), e.g. `//depot/project/folder`. Do not append `/...`; the script adds it. |
| `DEFAULT_USER` | Optional | Perforce username. Empty = use `P4USER` from system. |
| `DEFAULT_CLIENT` | **Required** (unless `P4CLIENT` set) | Workspace/client name. Empty = use `P4CLIENT`. |
| `DEFAULT_PORT` | Optional (recommended empty) | Server address `host:port`. Empty = use `P4PORT`. |
| `DEFAULT_REVISION` | Optional | `#head` (default), `@12345`, or `@2026/10/27`. |

#### Step 2: Options (`True` / `False`)

| Setting | Default | Description | CLI Flag |
|---|---|---|---|
| `DEFAULT_PREVIEW` | `False` | Preview only, no download. | `-n` / `--preview` / `--no-preview` |
| `DEFAULT_RESTORE_MISSING` | `False` | Re-download locally deleted files. | `-m` / `--restore-missing` / `--no-restore-missing` |
| `DEFAULT_FORCE` | `False` | Force re-download all files (use with care). | `-f` / `--force` / `--no-force` |
| `DEFAULT_QUIET` | `False` | Reduce output (`p4 sync -q`); not applied during preview. | `-q` / `--quiet` / `--no-quiet` |
| `DEFAULT_EDIT` | `False` | Checkout all files (`p4 edit`) after sync. | `--edit` / `--no-edit` |

> 💡 **Tip:** CLI arguments always override values set in the script.

#### Step 3: Configure `P4PORT` (once, at system level)

```bash
p4 set P4PORT=ssl:namaserver.perusahaan.com:1667
```

- Format must be `host:port`. A bare port (e.g. `1667`) is treated as `localhost` → connection refused.
- SSL servers **require** the `ssl:` prefix.
- First SSL connection may require `p4 trust -y`.
- Expired session: run `p4 login`.

### 📄 Complete Configuration Example

```python
DEFAULT_DEPOT_PATH = "//depot/project/folder"
DEFAULT_USER = "nama.user"
DEFAULT_CLIENT = "nama.user_PC_project_1234"
DEFAULT_PORT = ""
DEFAULT_REVISION = "#head"

DEFAULT_PREVIEW = False
DEFAULT_RESTORE_MISSING = True   # auto-restore deleted files
DEFAULT_FORCE = False
DEFAULT_QUIET = False
DEFAULT_EDIT = False
```

### 📖 Configuration Reference (CLI)

| Argument | Description |
|---|---|
| `-d` / `--depot` | Depot folder path (e.g. `//depot/project/folder`) |
| `-u` / `--user` | Perforce username |
| `-c` / `--client` | Workspace/client name |
| `-p` / `--port` | P4PORT (server address) |
| `-r` / `--rev` | Revision spec (`#head`, `@CL`, `@date`) |

### ⚠️ Important Configuration Notes

- Ensure `Source` (depot path) and workspace (`client`) are correct before running.
- Review options carefully; `DEFAULT_FORCE = True` overwrites local changes.
- Always run a Preview (`-n`) after creating or modifying settings.

### 🚀 One-Click / Automated Execution

**Option A — One click via `.bat`:**

Create `sync.bat` in the same folder as the script:

```bat
@echo off
cd /d "%~dp0"
python perforce_update_helper.py
pause
```

Double-click `sync.bat` to run. Place a shortcut on the Desktop if desired.

**Option B — Scheduled (Task Scheduler):**

1. Open **Task Scheduler** → **Create Basic Task**.
2. Choose trigger (e.g. *When I log on* or a daily time).
3. Action: *Start a program*.
   - Program: `python`
   - Arguments: `C:\path\to\perforce_update_helper.py -q`
   - Start in: `C:\path\to\`
4. Ensure the Perforce login ticket does not expire; ask the Perforce admin about long-lived tickets if needed.

The script returns a **non-zero exit code** on failure, so Task Scheduler can mark the task as failed.

---

## 🏁 9. Conclusion

The Perforce Update Helper reduces the manual steps needed to keep a local folder in sync with a Perforce depot.

By combining `p4 sync`, targeted restore of deleted files (`-m`), and a preview-first workflow (`-n`), the tool aims to:

- Reduce repeated P4V clicks for routine updates.
- Help recover files deleted locally outside Perforce.
- Make updates reviewable before running.

**Perforce Update Helper — Reliable. Simple. Consistent.**
Automate. Synchronize. Validate.
One script. One command.

---

## 📚 Appendix — Flow & Troubleshooting

### Troubleshooting

| Error | Cause | Solution |
|---|---|---|
| `Client 'NAMA-PC' unknown` | `DEFAULT_CLIENT` empty and `P4CLIENT` not set | Set `DEFAULT_CLIENT` or run `p4 set P4CLIENT=...` |
| `Failed client connect, server using SSL` | `P4PORT` without `ssl:` prefix | Use `ssl:host:port` |
| `TCP connect to 1667 failed` / `connection refused` | `P4PORT` is only a port (treated as localhost) | Use full `host:port` format |
| `Connect to server failed` / `No such host is known` | Wrong host / no network / VPN off | Check `p4 set P4PORT`, enable VPN, check DNS |
| `Perforce password (P4PASSWD) invalid or unset` | Login session expired | Run `p4 login` |
| Trust fingerprint requested | First SSL connection | Run `p4 trust -y` |
| Deleted file not re-downloaded | Server still thinks file exists (have list) | Run with `-m` |
| `AttributeError: BooleanOptionalAction` | Python below 3.9 | Upgrade Python |
| `'p4' is not recognized` / `[ERROR] Perintah 'p4' tidak ditemukan` | Perforce CLI not in PATH, or old terminal | Install Helix CLI, open a **new** terminal, check `p4 -V` |
| `argument -r/--rev: expected one argument` | `@12345` consumed by PowerShell | Use quotes: `-r "@12345"`, or `-r 12345` |
| `[SELESAI] Ada langkah yang gagal` | Restore or `p4 edit` failed | Review the `[ERROR]` lines above |

### Important Notes

- Files deleted locally are re-downloaded to the **same revision** as the main sync (e.g. `-m -r "@12345"` restores to changelist 12345, not `#head`).
- Files currently opened for **delete** or **move/delete** via `p4` are **skipped**, so intentionally removed/moved files are not restored.
- If the missing-file check (`p4 diff -sd` / `p4 opened`) fails, restore is **aborted** and the script exits non-zero.
- If the re-download fails, the script still completes other steps (including `p4 edit` if active), then exits non-zero.

---

*Perforce Update Helper — Reliable. Simple. Consistent.*