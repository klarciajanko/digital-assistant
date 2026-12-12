# Architecture — inspected V0.6.1

Evidence: reconstructed snapshot from `digital-assistant-v0.5-source.zip` + `digital-assistant-v0.6.1-update.zip`. These are source archives, not the live checkout; compare local Git state before changing. No application source was modified for handover.

## Stack and entry point

Python desktop, PySide6/Qt Widgets (Fusion style), native Windows paths/process launches; no server/frontend framework/database. `main.py` builds QApplication, chooses installed font, creates Store and saves additive migrations, applies theme, builds/shows MainWindow, applies title-bar theme where supported, enters Qt event loop. Startup exception is shown as critical message. Requirements as inspected: `PySide6>=6.8,<7`, `pytest>=8,<10`, `openpyxl>=3.1,<4`, `gspread>=6,<7`, `playwright` (unpinned). `openpyxl` remains listed despite current Google Sheets approach; don't remove without usage check. Actual local Python version not verified. No Google Calendar OAuth dependency yet. Playwright Chromium browser installation required for OTJ.

```text
main.py → Store / theme → MainWindow (app/ui.py)
                         ├─ actions.py → browser / os.startfile / subprocess
                         ├─ group_ui.py → workspaces.py → actions / VS Code
                         ├─ notes_ui.py → notes.py / Store
                         ├─ workspace_ui.py → Google Workspace URLs
                         ├─ tools_ui.py → calculator.py / spreadsheet.py → gspread
                         ├─ karaoke.py → karaoke_links.py → browser
                         └─ otj_ui.py → otj.py / otj_review.py → QProcess
                              └─ python -u -m app.oneadvanced → Playwright Chromium
```

## Module map

| File | Role / relevant contract |
|---|---|
| `main.py` | QApplication and startup, settings save, theme and MainWindow |
| `app/ui.py` | MainWindow navigation/render/search, ShortcutDialog, ShortcutTile keyboard/mouse, launcher tile/grid, manage pins/menus, Home sections, tools routing, sidebar persistence |
| `app/storage.py` | Store, defaults/new_shortcut, validation, migration, JSON persistence, settings/notes/workspace operations |
| `app/actions.py` | BaseAction, WebsiteAction, FolderAction, ApplicationAction, ACTIONS, launch |
| `app/dashboard.py` | HOME_SECTIONS, default preferences, APP_COLOURS/SHORTCUT_COLOURS, launcher_columns, shortcut_colour |
| `app/icons.py` | Theme-aware navigation glyphs, colourful app pixmaps (Qt drawing) |
| `app/theme.py` | THEMES/DEFAULT_THEME, stylesheet, apply_theme |
| `app/productivity.py` | TOOLS registry (six IDs), DEFAULT_PINNED, WORKSPACE URL tuples |
| `app/notes.py` | Pure note model, timestamps, search/title helpers |
| `app/notes_ui.py` | NotesDialog autosave manager, QuickNoteDialog explicit capture |
| `app/workspaces.py` | Resource/workspace records, validation, duplicate/reorder, VS Code discovery, launch_selected outcomes |
| `app/group_ui.py` | ResourceDialog, GroupDialog, LaunchDialog (grouped Workspaces) |
| `app/workspace_ui.py` | WorkspaceDialog (Google Workspace, NOT grouped workspaces) |
| `app/tools_ui.py` | ActivityDialog/CalculatorDialog |
| `app/spreadsheet.py` | gspread connection, categories/data validation, append_activity |
| `app/calculator.py` | AST arithmetic evaluator |
| `app/karaoke.py`, `app/karaoke_links.py` | Karaoke dialog, pure URL builder |
| `app/otj.py`, `app/otj_review.py` | Semester presets, validate/batch, review text/total |
| `app/otj_ui.py` | Session editor, 4-stage OTJDialog, QProcess orchestration/progress |
| `app/oneadvanced.py` | Protected browser autofill subprocess; stdin/stdout protocol |
| `diagnose_otj.py` | Diagnostic helper from earlier troubleshooting; inspect before use, do not use on live account without consent |
| `tests/` | Core and feature regressions, mock browser fixture, Qt offscreen smoke tests |

## Storage and migration

`Store(path=None)` uses `%LOCALAPPDATA%\DigitalAssistant\settings.json` on Windows; fallback `~/.local/share/DigitalAssistant/settings.json`. The real user settings were intentionally not supplied or inspected. `Store.save()` writes UTF-8 JSON to `.tmp` sibling then replaces target. No multi-instance locking; run one app against a settings file. `_replace(key,value)` rolls back in-memory value on save failure, used by newer settings/notes/workspaces; older shortcut operations mutate before save (don't claim universally transactional). Startup checks root/shortcut structure, normalises known theme and pins, validates notes/workspaces, adds default home prefs and collapsed flag. Invalid config can raise, original file preserved by failing before save. Unknown settings keys retained; unknown pin IDs removed; home preferences retains unknown future keys. Back up settings before changing schema. No automatic backups yet.

| Key | Structure / meaning |
|---|---|
| `shortcuts` | list `{id,name,category,kind,target,icon,favourite}`, UUID IDs |
| `recent` | list of shortcut IDs, max 10 on record; Home shows up to 4 |
| `theme` | string among four theme names |
| `pinned_tools` | tool IDs (`notes`, `workspace`, `calculator`, `activity`, `karaoke`, `otj`) |
| `notes` | list `{id,title,body,created,updated,pinned}`; plain text; unique IDs |
| `workspaces` | list `{id,name,pinned,resources:[{id,name,kind,target}]}`; independent copies of shortcut targets |
| `sidebar_collapsed` | bool |
| `home_sections` | bool map `actions`, `workspaces`, `notes`, `favourites`, `recent` (default false for recent only) |
| `activity_google_url`, `activity_google_sheet` | configured sheet URL/title; no local activity data |
| `otj_presets` | legacy Semester A session presets |
| `otj_semesters` | per-semester overrides with `{name,start,hours,minutes,activity}` lists |

No Calendar tokens, account settings, event cache, workflow store, monitoring service or database exists. Keep future credentials and sensitive cached data separate from general settings, choose and document protection and lifecycle. Do not commit real data. Notes currently not encrypted. `.gitignore` excludes `.env`, `.venv` etc. but not arbitrary token JSON; improve secret ignore strategy before OAuth.

## UI/data flow

`MainWindow` renders contents into scroll area using page and current search. `navigate` clears search/category and Manage state; `render` rebuilds widgets, not a virtualised model. Home search matches all tools/notes/workspaces/shortcuts irrespective of visibility. `launcher_tile` creates vertical Qt layout icon/title plus optional controls in Manage or Tools; `launcher_grid` responsive column calculation, `resizeEvent` rerenders when width bucket changes. Use `ShortcutTile` accessible name, mouse release and Enter/Space. Grouped widget surfaces for notes/workspaces. Tool factories in `open_tool` open modal QDialogs; Home empty search notes route to `QuickNoteDialog`, manager via Tools/search/pinned notes. New features should avoid concentrating business logic in MainWindow. Qt events may be deferred; test after event processing.

## Launch and external write contracts

`actions.WebsiteAction` validates http/https and rejects embedded credentials; default browser. Folder uses `os.startfile`; Application existing absolute `.exe`, `subprocess.Popen([target], cwd=parent, shell=False)`. Workspaces support `Website`, `Application`, `File`, `Folder`, `VS Code project`; `launch_selected` iterates stored order, catches per-resource errors, returns `(name, error_or_None)` list. VS Code finder checks PATH (`Code.exe`, `code`, `code.cmd`, related Code.exe) and LOCALAPPDATA/ProgramFiles/ProgramFiles(x86) standard folders; uses `--new-window` and resolved target. No guarantee of app load after accepted launch. Resource schema doesn't enforce target existence when loading saved data, but validation on save/launch does. No arbitrary shell strings.

Google Workspace links open normal browser (Docs/Sheets/Slides/Forms `.new`; Drive/Calendar existing service). No OAuth yet. Karaoke builds YouTube `search_query=song artist karaoke` and Google `q=song artist lyrics` encoded, both required. Calculator AST whitelisted number/unary/binary operations, max length 200, abs exponent <=100, finite result <=1e100; never eval.

Sheets: `connect(url,title)` uses gspread service account JSON `%LOCALAPPDATA%\DigitalAssistant\credentials\google-sheets.json` with spreadsheets scope and 20s timeout. `validate_headers` checks B2:D2; `categories` reads D3 rule ONE_OF_LIST or ONE_OF_RANGE, dedupes options. `append_activity` finds last nonempty B3:D row using FORMULA render, checks next row exists and empty, copies D3 validation when absent, writes number serial date and literal strings in B–D and date formatting through batch_update. Not a cross-client transaction; a concurrent writer can race. Warn on ambiguous write; no automatic retry. Current connection/save synchronous in ActivityDialog; possible UI blocking (future improvement).

## Protected OTJ integration (important)

Working baseline SHA-256 of `app/oneadvanced.py`: `bf19916cc5ffe87bf89351147f56b32de1e6055f70a02fe5a9da1eb9eb170028`; `app/otj_ui.py`: `ee6d1a48b5a3b486217d1f157f43d4c8502fb731fbbc4358a7b9da330d638396`. Compare on Windows via Get-FileHash if unsure. These hashes identify inspected baseline, not a rule against approved future changes.

- OTJDialog collects selected session entries `{name,date,start,hours,minutes,activity,impact}`; `validate_batch` and `review_text` before process start. QProcess uses current Python (python.exe instead of pythonw when possible), `-u -m app.oneadvanced`, repo working directory, merged channels. First stdin line JSON array. `next\n` requests explicit fill; `finish\n` closes. Worker validates again, reads commands on daemon thread into queue, launches visible persistent Chromium profile `%LOCALAPPDATA%\DigitalAssistant\browser-profile`, navigates to `https://myworkplace.oneadvanced.com/cloud-education/timelog`. User logs in manually if needed.
- Worker waits for command, dispatches pending events `page.wait_for_timeout(100)`, selects exactly one nonclosed tab by live `tab.evaluate('location.href').startswith(URL)`. Do NOT reintroduce query check for `showOffTheJobDrawer=true`; old cached `page.url` check rejected genuinely open drawer. Exact hotfix retained. Portal UI may update; don't change selectors speculatively.
- `DRAWER = ".mds-drawer[role='complementary']"`. Wait for visible `#activity-date`. Check fresh fields `#activity-date`, `#activity-start-time`, `#hours input`, `#minutes input`, `#impact`; only empty/default placeholders accepted. Scoped activity label `.mds-select .mds-select__label` must be empty/Select.../Select…. Header selector constant `.mds-page-header button[aria-label='Add Hours']` exists but manual opening is current behaviour. For date DD/MM/YYYY, time HH:MM, hours/minutes: click, Ctrl+A, Backspace, press_sequentially delay=40ms, Tab; assert actual value. Click scoped activity label and exact option by role/name; verify text. Fill impact and verify. No submit selector or automatic submit.
- stdout `Ready:` enables Fill, `Entry i/n filled` advances draft count, error prints Ready and retries same entry on explicit request, `Autofill stopped` stops, final waits for close. GUI confirms user manually reviewed/submitted or cancelled previous form before next. Close sends finish; process closes browser context. If fill requested/partially completed, prompt to check Timelog before retry. Count drafts, never claim records submitted. Exact live portal behaviour last confirmed by owner after hotfix; mock fixture only tests synthetic page. See Known Issues.

## Tests / extension approach

Use pure models and injectable launchers/service boundaries, fake sheets and mock HTTP, temp Store, Qt offscreen smoke tests where available. Test files: `test_core.py`, `test_karaoke.py`, `test_oneadvanced_drawer.py`, `test_otj.py`, `test_otj_browser_fixture.py`, `test_productivity.py`, `test_revised_tools.py`, `test_v04_gui.py`, `test_v05_gui.py`, `test_v05_workspaces.py`, `test_v061_dashboard.py`, `test_v061_gui.py`. Browser fixture local Chromium; no external account. GUI tests skip if PySide6 unavailable; ensure event processing in visibility tests. No live account writes by tests. Run `python -m pytest -q` in venv.

### Proposed Calendar architecture (not implemented)

Design separate auth/token store, Calendar API adapter, pure event/preset validation and mapping, UI dialogs/views, optional cache and reminders service. Prefer injected clients and testable pure mapping functions. Keep blocking OAuth/API calls off GUI thread with safe Qt signals/cancellation. Choose libraries/scopes after checking official Google docs; do not use Google Sheets service account. Secure token persistence and disconnect semantics need decisions, not claimed existing. For date/time use timezone-aware UK/default calendar zone handling and explicit inclusive-to-exclusive all-day conversion. Separate event creation from read-only auth checkpoint. No process/service changes to OTJ.
