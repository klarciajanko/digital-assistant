# Changelog

History reconstructed from archived release file listings, latest source, README, conversation and retrieved early project context. Older version labels are known; exact historical commit hashes/dates are unavailable. Where only archive contents are evidence, describe the changes conservatively. No claim that every early patch was independently retested in this handover.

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
