# Architecture — V0.7.2

This describes the Windows working tree. See [Handover](HANDOVER.md) for the earlier archive baseline.

## Stack and entry point

Python desktop, PySide6/Qt Widgets (Fusion style), native Windows paths/process launches; no server/frontend framework/database. `main.py` builds QApplication, chooses installed font, creates Store and saves additive migrations, applies theme, builds/shows MainWindow, applies title-bar theme where supported, enters Qt event loop. Startup exception is shown as critical message. [requirements.txt](../requirements.txt) lists the dependencies, including Google auth libraries, requests and tzdata. OTJ uses Playwright Chromium.

```text
main.py → Store / theme → MainWindow (app/ui.py)
                         ├─ agenda_ui.py → calendar_service.py → agenda.py → Google Calendar
                         ├─ event_ui.py → calendar_events.py / calendar_service.py
                         ├─ calendar_ui.py → calendar_service.py → Google OAuth / Windows DPAPI
                         ├─ developer_ui.py → git_dashboard.py → local Git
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
| `app/search.py`, `app/search_ui.py` | Pure ranking and prefix completion, Qt suggestion list and inline preview |
| `app/storage.py` | Store, defaults/new_shortcut, validation, migration, JSON persistence, settings/notes/workspace operations |
| `app/actions.py` | BaseAction, WebsiteAction, FolderAction, ApplicationAction, ACTIONS, launch |
| `app/dashboard.py` | HOME_SECTIONS, default preferences, APP_COLOURS/SHORTCUT_COLOURS, launcher_columns, shortcut_colour |
| `app/icons.py` | Theme-aware navigation glyphs, colourful app pixmaps (Qt drawing) |
| `app/theme.py` | THEMES/DEFAULT_THEME, stylesheet, apply_theme |
| `app/productivity.py` | TOOLS registry (seven IDs), DEFAULT_PINNED, WORKSPACE URL tuples |
| `app/calendar_ui.py`, `app/calendar_service.py` | Connection controls, encrypted token storage, Google reads and saves |
| `app/event_ui.py`, `app/calendar_events.py` | Staged editor, preset defaults, UK time validation and event mapping |
| `app/agenda_ui.py`, `app/agenda.py` | Shared agenda state, Home and Calendar views, instance retrieval and UK date boundaries |
| `app/calendar_picker.py` | Shared Qt date editor and themed month popup for the agenda and event form |
| `app/developer_ui.py`, `app/git_dashboard.py` | Developer page, background repository discovery and read-only Git snapshots |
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

`Store(path=None)` uses `%LOCALAPPDATA%\DigitalAssistant\settings.json` on Windows; fallback `~/.local/share/DigitalAssistant/settings.json`. The real user settings were intentionally not supplied or inspected. `Store.save()` writes UTF-8 JSON to `.tmp` sibling then replaces target. No multi-instance locking; run one app against a settings file. `_replace(key,value)` rolls back in-memory value on save failure, used by newer settings/notes/workspaces; older shortcut operations mutate before save (don't claim universally transactional). Startup checks root/shortcut structure, normalises known theme and pins, validates notes/workspaces, adds default home prefs and collapsed flag. Invalid config can raise, original file preserved by failing before save. Unknown settings keys retained; unknown pin IDs removed; home preferences retains unknown future keys. Back up settings before changing schema. The first save that adds the agenda preference copies the existing settings to `settings.before-agenda.json`. The first custom event preset can also trigger a one-off backup.

| Key | Structure / meaning |
|---|---|
| `shortcuts` | list `{id,name,category,kind,target,icon,favourite}`, UUID IDs |
| `recent` | list of shortcut IDs, max 10 on record; Home shows up to 4 |
| `theme` | string among four theme names |
| `pinned_tools` | tool IDs (`event`, `notes`, `workspace`, `calculator`, `activity`, `karaoke`, `otj`) |
| `notes` | list `{id,title,body,created,updated,pinned}`; plain text; unique IDs |
| `workspaces` | list `{id,name,pinned,resources:[{id,name,kind,target}]}`; independent copies of shortcut targets |
| `sidebar_collapsed` | bool |
| `home_sections` | Boolean flags for `actions`, `agenda`, `workspaces`, `notes`, `favourites` and `recent`. Agenda and recent default to hidden. |
| `desktop_reminders` | Optional local preferences for enabled state, lead minutes, all-day switch, UK clock time and title visibility. |
| `event_presets` | Optional overrides for the nine event presets, including suggested titles, timing, recurrence and reminders. |
| `projects_folder` | Optional absolute path for Developer scans. First save backs up existing settings to `settings.before-developer.json`. |
| `activity_google_url`, `activity_google_sheet` | configured sheet URL/title; no local activity data |
| `otj_presets` | legacy Semester A session presets |
| `otj_semesters` | per-semester overrides with `{name,start,hours,minutes,activity}` lists |

Calendar credentials live under the app’s local `credentials` folder. Saved tokens use Windows Data Protection API (DPAPI) encryption. Notes, settings and their backups remain plain text. Never commit local data.

## UI/data flow

`MainWindow` renders contents into the scroll area using the current page and the search filter on Home, Shortcuts and Workspaces. `navigate` clears search/category and Manage state; `render` rebuilds widgets, not a virtualised model. On every page, `SearchField` ranks candidates supplied by `MainWindow` irrespective of Home visibility and invokes the existing open action for the selected result. The inline suffix is painted separately and inserted by Tab. `launcher_tile` creates vertical Qt layout icon/title plus optional controls in Manage or Tools; `launcher_grid` responsive column calculation, `resizeEvent` rerenders when width bucket changes. Use `ShortcutTile` accessible name, mouse release and Enter/Space. Grouped widget surfaces for notes/workspaces. Tool factories in `open_tool` open modal QDialogs; Home empty search notes route to `QuickNoteDialog`, manager via Tools/search/pinned notes. New features should avoid concentrating business logic in MainWindow. Qt events may be deferred; test after event processing.

The Developer panel sends scan requests to `GitDashboard`, which runs discovery and Git commands on a worker thread. `git_dashboard.py` reads the NUL-delimited porcelain status into one snapshot with branch metadata and changed-file records. A Qt signal returns the snapshots to the panel. Each repository’s count comes from its changed-file records, and selecting a row displays those records immediately. Ahead and behind counts come from local refs. Selected rows supply launch targets to the shared workspace launcher.

## Launch and external write contracts

`actions.WebsiteAction` validates http/https and rejects embedded credentials; default browser. Folder uses `os.startfile`; Application existing absolute `.exe`, `subprocess.Popen([target], cwd=parent, shell=False)`. Workspaces support `Website`, `Application`, `File`, `Folder`, `VS Code project`; `launch_selected` iterates stored order, catches per-resource errors, returns `(name, error_or_None)` list. VS Code finder checks PATH (`Code.exe`, `code`, `code.cmd`, related Code.exe) and LOCALAPPDATA/ProgramFiles/ProgramFiles(x86) standard folders; uses `--new-window` and resolved target. No guarantee of app load after accepted launch. Resource schema doesn't enforce target existence when loading saved data, but validation on save/launch does. No arbitrary shell strings.

Google Workspace links open normal browser (Docs/Sheets/Slides/Forms `.new`; Drive/Calendar existing service). These links use browser sign-in. Karaoke builds YouTube `search_query=song artist karaoke` and Google `q=song artist lyrics` encoded, both required. Calculator AST whitelisted number/unary/binary operations, max length 200, abs exponent <=100, finite result <=1e100; never eval.

Sheets: `connect(url,title)` uses gspread service account JSON `%LOCALAPPDATA%\DigitalAssistant\credentials\google-sheets.json` with spreadsheets scope and 20s timeout. `validate_headers` checks B2:D2; `categories` reads D3 rule ONE_OF_LIST or ONE_OF_RANGE, dedupes options. `append_activity` finds last nonempty B3:D row using FORMULA render, checks next row exists and empty, copies D3 validation when absent, writes number serial date and literal strings in B–D and date formatting through batch_update. Not a cross-client transaction; a concurrent writer can race. Warn on ambiguous write; no automatic retry. Current connection/save synchronous in ActivityDialog; possible UI blocking (future improvement).

## Protected OTJ integration (important)

Working baseline SHA-256 of `app/oneadvanced.py`: `bf19916cc5ffe87bf89351147f56b32de1e6055f70a02fe5a9da1eb9eb170028`; `app/otj_ui.py`: `ee6d1a48b5a3b486217d1f157f43d4c8502fb731fbbc4358a7b9da330d638396`. Compare on Windows via Get-FileHash if unsure. These hashes identify inspected baseline, not a rule against approved future changes.

- OTJDialog collects selected session entries `{name,date,start,hours,minutes,activity,impact}`; `validate_batch` and `review_text` before process start. QProcess uses current Python (python.exe instead of pythonw when possible), `-u -m app.oneadvanced`, repo working directory, merged channels. First stdin line JSON array. `next\n` requests explicit fill; `finish\n` closes. Worker validates again, reads commands on daemon thread into queue, launches visible persistent Chromium profile `%LOCALAPPDATA%\DigitalAssistant\browser-profile`, navigates to `https://myworkplace.oneadvanced.com/cloud-education/timelog`. User logs in manually if needed.
- Worker waits for command, dispatches pending events `page.wait_for_timeout(100)`, selects exactly one nonclosed tab by live `tab.evaluate('location.href').startswith(URL)`. Do NOT reintroduce query check for `showOffTheJobDrawer=true`; old cached `page.url` check rejected genuinely open drawer. Exact hotfix retained. Portal UI may update; don't change selectors speculatively.
- `DRAWER = ".mds-drawer[role='complementary']"`. Wait for visible `#activity-date`. Check fresh fields `#activity-date`, `#activity-start-time`, `#hours input`, `#minutes input`, `#impact`; only empty/default placeholders accepted. Scoped activity label `.mds-select .mds-select__label` must be empty/Select.../Select…. Header selector constant `.mds-page-header button[aria-label='Add Hours']` exists but manual opening is current behaviour. For date DD/MM/YYYY, time HH:MM, hours/minutes: click, Ctrl+A, Backspace, press_sequentially delay=40ms, Tab; assert actual value. Click scoped activity label and exact option by role/name; verify text. Fill impact and verify. No submit selector or automatic submit.
- stdout `Ready:` enables Fill, `Entry i/n filled` advances draft count, error prints Ready and retries same entry on explicit request, `Autofill stopped` stops, final waits for close. GUI confirms user manually reviewed/submitted or cancelled previous form before next. Close sends finish; process closes browser context. If fill requested/partially completed, prompt to check Timelog before retry. Count drafts, never claim records submitted. Exact live portal behaviour last confirmed by owner after hotfix; mock fixture only tests synthetic page. See Known Issues.

## Tests / extension approach

Use pure models and injectable launchers/service boundaries, fake sheets and mock HTTP, temp Store, Qt offscreen smoke tests where available. Calendar tests cover the service, event mapping, agenda and both Qt flows. Browser fixture local Chromium; no external account. GUI tests skip if PySide6 unavailable; ensure event processing in visibility tests. No live account writes by tests. Run `python -m pytest -q` in venv.

### Calendar data flow

- `CalendarController` in `calendar_ui.py` manages sign-in, checking access and local disconnect. `CalendarService` handles OAuth, token renewal and Google requests. The [setup guide](CALENDAR_SETUP.md) explains permissions and local files.
- `EventDialog` in `event_ui.py` collects the preset and name, timing and optional details, then displays a review. `calendar_events.py` validates London times and converts inclusive last dates to exclusive end dates. After explicit Save, the service looks up a stable ID derived from title and start. It checks the event again after an uncertain response. It does not automatically repeat the insert.
- `agenda.py` requests the selected UK day and seven following days, handles pagination, maps recurring instances expanded by Google and checks event links. `Agenda` in `agenda_ui.py` shares in-memory results between Calendar and Home. It tracks the latest date requested while a read is running. Failed refreshes retain a labelled previous result if available. Confirmed saves and connection changes invalidate the cache.
- OAuth, event submission and agenda reads run on worker threads. Qt signals carry results back to the interface. The existing Sheets logger uses a separate service account.
### Windows reminders

`app/reminders.py` validates preferences and computes due occurrences using elapsed seconds and London dates. `app/reminder_ui.py` owns the settings panel, timers, Windows delivery and local duplicate suppression. It reuses the agenda worker and cache for today while preserving the selected date. Timers stop on window close. Qt requests a message through a temporary system tray icon. Delivery is subject to Windows notification settings. See [behaviour and storage](CALENDAR_SETUP.md#v065--desktop-reminders).
