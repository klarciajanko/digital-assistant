# Codex handover — consult when resuming unfinished work

## Latest owner roadmap decisions — 12 December 2026

Use ROADMAP.md for approved checkpoints and FEATURE_BACKLOG.md for postponed/rejected/proposed scope. The Git implementation was interrupted by a Codex usage limit; original prompt not supplied. Verify current read-only dashboard before extending it. Preserve all uncommitted changes. Inspect app/git_dashboard.py, app/developer_ui.py, integration points and relevant tests. Do not commit/push or implement Git mutations. New approved follow-ups: Calendar multi-date selection, Manage-mode reordering and first-launch tutorial. All advanced apprenticeship work is postponed.

The original handover was based on the owner's flattened source ZIP. The current Windows verification is recorded below.

## Current working tree · V0.7.1

The read-only Git overview passed automated and native Windows checks with temporary repositories and settings. Remaining owner checks are scanning the preferred projects folder and opening a repository in VS Code and the browser. V0.7.2 covers changed-file details. The Calendar verification record follows.

Start with the [feature guide](../README.md) and [known issues](KNOWN_ISSUES.md). Klara confirmed live Calendar sign-in, reading after restart and event creation. She accepted the staged popup. Her V0.6.4 feedback led to clearer event rows and a shared month picker. Klara accepted the revised agenda. The V0.6.5 Windows run passed 197 tests. Calendar reads and writes in the automated suite use dummy data.

Native Windows reported tray message support. Automated tests mocked notification calls. Preserve local and untracked changes.

## Historical handover notes

The sections below describe earlier checkpoints. Use the current working tree and roadmap for implementation status.

**V0.6.2 update (12 Dec 2026)** — KI-01 follow-up and optional Calendar read access implemented locally. 122 Windows tests passed. Klara confirmed live sign-in and successful Check access after restart. Live renewal after expiry and disconnect remain unverified. No event writes. The V0.6.1 handover below is historical.

**As of:** 12 December 2026. **Project:** Digital Assistant, V0.6.1. **Owner:** Klara. **Goal:** transfer ongoing development from ChatGPT conversation/ZIP patches to OpenAI Codex in VS Code, with no application source changes in this handover.

## V0.6.1 state

V0.6.1 visual overhaul is installed according to owner feedback: colourful launcher and grouped widgets, homepage section preferences, quick-note popup, all previous tools. Owner reports good except a Manage-mode visual issue: wrapped Google Workspace text overlaps/touches its icon. All 12 acceptance checklist items were marked complete; no actual final V0.6.1 Windows pytest output provided. V0.5 had 88 tests passing after GUI test hotfix. The next approved milestone is V0.6.2 personal Google Calendar OAuth/read access; not implemented. Do not jump to V0.6.3 event writes or overhaul the whole UI.

## Original first task recommendation (historical)

1. Read `AGENTS.md`, this file, `KNOWN_ISSUES.md`, `ARCHITECTURE.md`, `REQUIREMENTS.md` R6 and `DESIGN_GUIDELINES.md`. Check actual working tree and latest commit. Ask only if checkout/version doesn't match. No need to have owner repeat questionnaires.
2. Establish baseline: run full tests in existing Windows venv and record actual results. Launch UI. Inspect Manage mode and repair the icon/label/pin geometry defect (small V0.6.1 follow-up) without changing normal launcher design. Add targeted regression test; check wrapped labels in Tools and Favourites, all themes and window sizes. Preserve settings. Show owner concise result and ask for visual acceptance where needed.
3. Once accepted, plan V0.6.2 as separate checkpoint: optional Google OAuth for one personal account, secure token storage outside repo, sign-in/refresh/read/disconnect state, no live write. Review current official Google docs; explain Cloud project, enable Calendar API, consent screen and desktop client setup step-by-step, including permissions/testing limitations. Do not request private credentials in chat. Use dummy values/fixtures. Design service boundary and choose dependency/scopes with minimal access; avoid blocking GUI. Confirm unresolved choices only when they matter. Do not reuse Sheets credentials.
4. After authentication/read is working, V0.6.3 presets and event creation; V0.6.4 agenda; V0.6.5 reminders and reliability. Full scope in Roadmap and Requirements. Owner is especially looking forward to Git dashboard and project creator after Calendar.

## Original Codex prompt (historical)

> Read AGENTS.md and docs/HANDOVER.md, then the linked docs. Inspect the current repo, Git status and installed V0.6.1 code; do not overwrite local changes. Run the existing tests in my Windows virtual environment. Investigate and fix only the Manage-mode launcher alignment issue described in KNOWN_ISSUES.md KI-01: Google Workspace's two-line label overlaps/touches its icon. Preserve the colourful launcher, all themes, settings and existing features, especially app/oneadvanced.py and app/otj_ui.py. Add a real regression check, report actual tests/skips and tell me how to verify visually. Do not start Google Calendar authentication or commit/push until we agree the fix. Explain changes and any commands I need to run.

For next milestone after acceptance:

> Implement V0.6.2 only, following docs/REQUIREMENTS.md R6a and docs/ROADMAP.md. Plan optional desktop OAuth and read access for my personal Google account, secure local credentials, connection settings and mock tests. Walk me through external Google setup step-by-step, with current official documentation. No event creation, no live test writes, no changes to Sheets credentials or OneAdvanced automation. State decisions and verification limits.

## Local environment / commands

Known project path `C:\Personal-projects\digital-assistant`, personal Windows laptop, VS Code PowerShell. Historical GitHub repo `klarciajanko/digital-assistant` (verify actual remote with `git remote -v`; do not assume access or make pushes). Current environment is `.venv`; use direct Python executable instead of activating PowerShell script (execution policy previously caused problems in other projects). No need for new venv if working.

```powershell
cd C:\Personal-projects\digital-assistant
git status
git log -1 --oneline
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py
```

For fresh environment only, if needed and authorised:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Back up existing settings before upgrades (only if file exists; close app first):

```powershell
$p = "$env:LOCALAPPDATA\DigitalAssistant\settings.json"
if (Test-Path $p) { Copy-Item $p "$p.backup-$(Get-Date -Format yyyyMMdd-HHmmss)" }
```

Configuration lives outside repo. Google Sheets JSON `%LOCALAPPDATA%\DigitalAssistant\credentials\google-sheets.json`; Chromium profile `%LOCALAPPDATA%\DigitalAssistant\browser-profile`. Don't export these. Do not access work laptop. No need to upload source ZIPs each time once Codex can inspect local repo. For backup source export only, `git archive --format=zip --output="$HOME\Downloads\digital-assistant-source.zip" HEAD` contains committed files, including any accidentally committed secrets; check first. Avoid `git add .` blindly; stage reviewed files only. Owner decides commits/pushes.

## Source provenance / verification

Latest full source supplied was `digital-assistant-v0.5-source.zip`, including the V0.5 GUI hotfix. Latest release `digital-assistant-v0.6.1-update.zip` contains changed files only. For this handover, extracted V0.5 archive to a scratch directory and overlaid V0.6.1 patch, then read modules, README, requirements, ignore rules and tests. Earlier archive listings and original conversation/retrieved project context used for history. No live repository access, local settings or credentials supplied. No application source files included or modified. The real checkout may differ if owner made changes after applying patch; compare before coding. No full early transcript could be recovered; early milestones marked conservatively in Changelog. Screenshot inspected directly, symptom documented, no fix attempted.

| Evidence | Result |
|---|---|
| Reconstructed V0.6.1 test run `python -m pytest -q` | 92 passed, 3 skipped in 2.79s |
| Skipped modules | `test_v04_gui.py`, `test_v05_gui.py`, `test_v061_gui.py` (16 GUI cases per release record; PySide6 unavailable) |
| V0.5 Windows result | 88 passed after GUI-test hotfix, owner confirmed |
| V0.6.1 expected Windows count | 108 if all 16 GUI cases execute/pass; not confirmed |
| Live OneAdvanced | Owner confirmed working after V0.3.3 hotfix; source preserved through V0.6.1; no live test in handover |
| Visual V0.6.1 | Owner accepts except Manage mode overlap; screenshot evidence |
| Google Calendar | Not implemented; only browser links |

Protected file hashes in reconstructed baseline (SHA-256):

- `app/oneadvanced.py`: `bf19916cc5ffe87bf89351147f56b32de1e6055f70a02fe5a9da1eb9eb170028`
- `app/otj_ui.py`: `ee6d1a48b5a3b486217d1f157f43d4c8502fb731fbbc4358a7b9da330d638396`

```powershell
Get-FileHash app\oneadvanced.py,app\otj_ui.py -Algorithm SHA256
```

Hash differences are reasons to inspect local modifications, not overwrite them. Keep protected files byte-for-byte for unrelated work. No claim of all Windows behaviour tested in this environment.

## What matters most to the owner

Colourful app icons, fewer boxes, visual hierarchy, fast small popups, optional modular homepage, practical developer/system tools, real utility not bloat. Calendar: one personal account, quick popup with name/date/time/all-day, 1h default, birthdays annual and all-day, leave/full/half-day, multi-day holiday, appointment, deadline, social event. Today/upcoming/reminders, not full calendar clone. OTJ bulk deferred; staged interface already done, working browser precious. Explain code/API setup and commands in manageable steps; owner wants to learn how it works, not just blindly paste. See vision and design questionnaire for details.

## Handover completion and maintenance

Extract this docs-only ZIP into existing repository root, inspect files (merge rather than overwrite any independently created AGENTS.md/docs). Commit documentation separately after review. Codex should keep docs aligned with actual source and new owner decisions. `AGENTS.md` is enduring development guidance; changelog and handover track moving state, requirements and roadmap distinguish approved vs proposed. Avoid documenting sensitive personal data or example records as real data. If something is missing, inspect source or ask a focused question rather than inventing it.
