# Changelog

## Unreleased — Global search and release privacy

- Global search suggests pages, tools, shortcuts, notes and workspaces as you type. Exact and prefix matches rank ahead of partial and fuzzy matches, and existing shortcut and workspace filters remain available.
- The top result is highlighted automatically. Use Up and Down to select a result, Enter to open it, Tab to accept the inline preview, and Escape to dismiss suggestions.
- The Windows suite passed 234 tests with no skips. Eleven search GUI regressions also passed under native Windows Qt. The search layout was checked at minimum width in all four themes, and Enter opened Calculator from a temporary profile.

- Removed workstation-specific documentation and the legacy live OTJ diagnostic. Semester B now reads saved local timetables without a bundled course-specific fallback.
- Expanded ignore rules and added a read-only release check for sensitive paths and credential patterns in the working tree or Git index.
- The updated Windows suite passed 221 tests with no skips using temporary app data. The working-tree release check passed.

## V0.7.2 — Changed-file details and first-run setup

- Select a repository in Developer to see its changed paths, staged and unstaged changes, untracked files and merge conflicts. Detected renames show both paths and count as one change.
- The changed-file list and count refresh together from the same local Git status snapshot. The view shows distinct messages for clean and unreadable repositories.
- New profiles start with generic shortcuts, no projects folder and an empty OTJ timetable in Single entry mode. Saved shortcuts, chosen folders and existing OTJ defaults and presets carry forward.
- Added Windows setup and launch scripts. Calendar and Sheets show the expected credential file and setup instructions when a key is missing.
- The first-run update passed 210 tests with no skips in a fresh Windows virtual environment. Both batch scripts ran from a path with spaces. A native Windows smoke test started with empty app data and checked the new defaults, note persistence and missing-credential messages. Google and OneAdvanced checks used test fixtures.
- The Windows suite passed 206 tests with no skips. The Developer page was checked in native Windows Qt with temporary repositories and settings, including minimum-width layout and keyboard scrolling across all four themes. Owner acceptance is pending.

## V0.7.1 — Git dashboard

Developer scans a chosen local projects folder on a worker thread. Select a repository to see its branch, changed-file count, latest commit and locally recorded upstream comparison. Launch actions reuse the existing VS Code and browser helpers. Repository tests use temporary working trees.

- Repository details and launch buttons follow the highlighted row. Both launch buttons fit side by side at minimum window width.
- Scans flag damaged Git folders instead of showing the enclosing repository’s status. Commit subjects display in UTF-8 regardless of Git’s log encoding preference.
- The Windows suite passed 203 tests with no skips. All four Git dashboard tests also passed with native Windows Qt. The app was visually checked with temporary repositories in Sage at minimum width and Midnight Blue at default width. Live launch and owner acceptance remain pending.

## V0.6.5 follow-up — multiple desktop reminder times

Timed events can trigger an alert at each selected lead time, including the start. Existing installations keep their saved timing and recent reminder history.

## V0.6.5 — Desktop reminders and agenda refresh

- Owner accepted the revised V0.6.4 layout. Added optional Windows reminders with configurable timing, private titles by default, a test button and duplicate suppression across restarts. No new dependencies or Google permissions.
- Visible agenda panels refresh stale data. Enabled reminders also refresh today across pages. Offline or stale data pauses scheduling. Closing the app stops checks.
- Windows suite passed 197 tests with no skips. Ten reminder GUI tests also passed on native Windows. Sage settings inspected at minimum width. Notification delivery and Google responses were simulated. Live banner and scheduling checks remain pending.

## V0.6.4 visual follow-up

- Grouped each event title and time, added date badges and dividers, and reclaimed empty space on Your day. Calendar and New event now share a themed Monday-first month picker.
- Windows suite passed 168 tests without skips. All 18 agenda and event GUI checks also passed on native Windows. Sage previews used temporary sample events. Owner review pending.

## V0.6.4 documentation refresh

- Reorganised the [README](../README.md) around the six pages and seven tools. Added a short overview for friends. Updated Calendar setup, feature status, architecture and handover notes. No application behaviour changed.

## V0.6.4 — Calendar and optional Home agenda

- The owner accepted the staged event popup. Added a primary Calendar page, date picker, event links, selected-date creation and a compact Your day widget. The Home widget is off by default.
- Added an in-memory agenda with a five-minute freshness window and last-known display after refresh failure. The first settings save backs up the pre-agenda file beside settings.json.
- 164 Windows tests passed without skips, including 20 new agenda checks. Six agenda GUI cases also passed on native Windows with synthetic data. Sage layouts inspected at 760×500 and 1120×720. No live Google data accessed.

## V0.6.3 follow-up — staged event entry

- The owner confirmed live creation with the original form. New event now separates preset and name, timing with optional details, and review. Back preserves the draft. Settings keeps the existing preset editor.
- 144 Windows tests passed with no skips. Seven event GUI tests also passed on native Windows. Inspected the Sage flow with sample data. No live writes during this follow-up.

## V0.6.3 — 12 Dec 2026 — quick events

- Added New event under Tools, nine editable presets, explicit review and save, and separate opt-in event permission. Preserved existing pins. Half-day defaults are 09:00–13:00 and 13:00–17:00.
- Added tzdata for UK time validation, inclusive all-day dates, Google reminders and recurring events. Stable IDs support checking uncertain saves without automatic resubmission.
- Windows suite passed 143 tests with no skips. Six event GUI cases also passed on native Windows. Live write consent and creation remain unverified.

## V0.6.2 — 12 Dec 2026 — Calendar read access

- The owner confirmed live sign-in and successful Check access after restarting the app. Live token renewal after expiry and local disconnect remain unverified.

- Added optional Settings controls for desktop OAuth, read-only primary calendar checks, on-demand renewal and local disconnect. Windows DPAPI protects saved tokens. No settings migration.
- Declared Google auth, OAuth and requests dependencies already installed in the Windows environment. Added ignore rules for local credential files.
- Windows venv suite passed 122 tests without skips, including dummy DPAPI storage and mocked OAuth, API and GUI checks. No live Google account used.

History reconstructed from archived release file listings, latest source, README, conversation and retrieved early project context. Older version labels are known; exact historical commit hashes/dates are unavailable. Where only archive contents are evidence, describe the changes conservatively. No claim that every early patch was independently retested in this handover.

## V0.6.1 follow-up — 12 Dec 2026 — launcher spacing

- Centred titles across the available tile width and reserved two lines above pin and edit controls. Longer labels can grow. Normal Home keeps a content-based title height.
- Windows venv baseline 108 passed, updated suite 112 passed with no skips. Four theme cases also passed with native Windows Qt at 125% scale using temporary settings. Sage preview inspected. Owner review pending.

## V0.6.1 — 12 Dec 2026 — visual foundation

- Colourful responsive app launcher (no repetitive persistent tile borders), grouped pinned workspaces/notes, hidden empty groups, Recently used hidden by default; homepage settings and search independent of visibility.
- Additive `home_sections` settings; preserve all existing pins, shortcut emojis, themes, notes and workspaces. Notes capture popup with Save/Cancel/Manage; compact simple tool dialogs. Navigation remains theme-aware and collapsible.
- `oneadvanced.py` and `otj_ui.py` unchanged from V0.5; no Calendar auth/API, agenda, event creation or notifications yet.
- Prior build reported 92 non-GUI tests passed and 16 GUI cases pending (3 modules). Handover rerun independently: 92 passed, 3 skipped in 2.79s. PySide6 unavailable. Owner says good except Manage-mode visual issue; checklist all checked, no explicit V0.6.1 pytest transcript in available conversation. Expected total 108, not confirmed.

## V0.5 + test hotfix — 11–12 Dec 2026

- Grouped Workspaces: websites, apps, files/folders, VS Code projects, create/edit/duplicate/reorder/pin/selective and full launch, copy shortcut targets, per-resource failure handling.
- Compact horizontal cards, theme-aware outline icons, Manage mode, collapsible persistent sidebar, Personal/Development/System categories. New settings `workspaces`, `sidebar_collapsed`.
- Four-stage OTJ wizard, validation/review totals, process progress; browser file unchanged. No advanced bulk dates.
- Build 76 non-GUI tests passed, 12 Qt cases pending. Owner's Windows run: 86 passed, 2 failed (`test_manage_mode_and_sidebar`, `test_workspace_navigation_pin_search_and_edit`); immediate widget visibility assertions. Test-only hotfix processed Qt events and strengthened checks; owner confirmed all passing (88). Visual feedback: still wall of buttons, drove V0.6.1.

## V0.4 — 11 Dec 2026

- Notes manager autosave/search/pin/delete, Google Workspace popup with direct links, homepage tool pinning/search, four themes and typography, remove initial OTJ checkbox. Additive `theme`, `pinned_tools`, `notes`; preserve prior settings.
- Prior build 48 non-GUI tests including 27 original and mock browser, 6 Qt tests pending; owner reported everything working, liked Sage but found interface messy. No external Calendar API. Browser file unchanged.

## V0.3.3 + OTJ hotfix — 11 Dec 2026

- Semester preset support: A two blocks, B four sessions, C empty; manual Add Hours flow, explicit fill and verification. V0.3.3 still failed when drawer was open because URL-query guard rejected actual state. Standalone diagnostic manually typed all six fields correctly (test-only; cancel).
- Hotfix `app/oneadvanced.py` removed `showOffTheJobDrawer` query requirement, used live browser location for Timelog and tab selection, dispatched pending browser events. Owner confirmed working. This is a particularly important regression boundary. Prior baseline suite reported 27 passes before V0.4.

## V0.3.2 — earlier OTJ/karaoke corrections

Archive modifies `oneadvanced.py`, `otj_ui.py`, `karaoke_links.py`, `ui.py`, tests for karaoke and drawer. Work focused on correct drawer scope/portal typing and link query behaviour. Exact sequence of all intermediate fixes/owner test outcomes not retained in accessible context; later hotfix is authoritative.

## V0.3.1 — karaoke and browser iteration

Archive adds `karaoke.py`, `karaoke_links.py`, karaoke tests and modifies UI/browser module. Song/artist link generation evolved to final unquoted searches. No claim this intermediate OTJ implementation was reliable.

## V0.3.0 — OTJ initial integration

Archive introduces `otj.py`, `otj_ui.py`, `oneadvanced.py`, OTJ tests and UI routing. Goal: draft OneAdvanced entries via visible Playwright session, never submit automatically. Subsequent failures required several iterations; do not reuse old automation over hotfix.

## V0.2.2 — Google Sheets and calculator revision

Named `digital-assistant-v0.2.2-google-sheets.zip`; updates `calculator.py`, `spreadsheet.py`, `tools_ui.py`, `ui.py`, revised-tool tests. Current source uses gspread service account and existing sheet validation, not a local activity log. Exact intermediate changes not fully preserved.

## V0.2.1 — revised tools

Archive includes UI, tools UI, spreadsheet and calculator logic, revised-tool tests. Earlier V0.2 introduced activity modules; current source supersedes them. No current `activity.py`/`activity_ui.py` in V0.6.1 reconstructed snapshot.

## V0.2 — activity tooling

Archive includes `activity.py`, `activity_ui.py`, `tools_ui.py`, UI and activity tests. Historical implementation, not the current source of truth.

## V0.1.1 — initial launcher refinement

Archive modifies UI, storage, theme and main entrypoint. Exact visual differences not asserted without further historical comparison.

## V0.1 — initial usable launcher

Archive contains Python/PySide6 main entrypoint, actions, storage, theme, UI, requirements, README, core tests. Foundation: personal Windows shortcuts, categories/favourites and local configuration. Initial discovery prioritised useful first version within one evening.

## Planned (not releases)

V0.6.2 Google OAuth, V0.6.3 event creation, V0.6.4 agenda, V0.6.5 notifications. See Roadmap for later developer/system/utility/desktop/travel/personalisation/OTJ/workflow/distribution checkpoints. Update this file after real implementation rather than pre-announcing release completion.
