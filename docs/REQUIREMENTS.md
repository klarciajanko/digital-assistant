# Requirements and acceptance criteria

Status convention: **I** = implemented in inspected V0.6.1 source (not necessarily live tested); **A** = agreed/planned requirement, not yet implemented; **P** = proposed/optional, confirm before committing scope; **U** = unresolved detail. See `HANDOVER.md` for evidence and actual test status. Do not mistake historical mockups for screenshots.

## R1 — Launcher, preferences, workspace basics (I)

- Create/edit/delete named shortcuts with category, type, target, custom emoji and favourite flag. Types of ordinary shortcut: Website, Folder, Application (.exe); arbitrary files are workspace resources, not ordinary shortcut types. Validate http/https URLs without embedded credentials, existing folders and full executable paths. Open default browser, Windows folder or trusted executable. Search names, categories and types, filter categories, track last ten shortcut IDs. Homepage shows up to four recent shortcuts if enabled. User can favourite/unfavourite and add resources without editing code.
- Existing categories: Development, Entertainment, Everyday, Finance, Health, Household, Shopping, System, Transport, Travel, University, Other; existing saved categories also appear. Defaults include GitHub, QMplus, National Rail, Personal projects, Calendar, Theatre tickets, Downloads. Do not assume the user's actual settings are identical to these defaults.
- All six built-in tools are pinned by default on new/migrated installations without a pin list; pins are separate from shortcut favourites. Unpinned/hidden tools remain searchable. Manage mode reveals editing controls, Tools exposes pins, Workspaces page management menu. Sidebar collapses/expands and persists. Search on Home covers shortcuts, tools, note text/title, workspace/resource names. Current search is not a global OS hotkey or command palette.
- Four selectable persisted themes: Soft Dark (default), Clean Light, Sage, Midnight Blue. Local settings path, additive migrations, error reporting and preservation of existing data. No cloud sync. Notes and workspaces stored locally. No change to existing credential/profile locations.
- V0.6.1 homepage: colourful app icons with labels, no always-visible border per tile; responsive 3–8 columns; separate grouped surfaces for workspaces and pinned notes, side-by-side when enough width. Preferences for Quick actions, Workspaces, Pinned notes, Favourites, Recently used (last one off by default). Empty notes/workspaces hidden. Hidden items searchable, don't delete pins on hide. Retain keyboard navigation/accessible labels and all themes. Fix Manage alignment issue before or alongside next checkpoint.

## R2 — Notes, Workspace links and simple utilities (I)

- Notes manager: create, edit title/body, autosave, search title/body, pin to Home, delete with confirmation. Save failures retain pending draft; retry before switching/closing. Plain local text, not encrypted or synchronised. New compact quick-note capture from Home: optional title, body, pin, Save or Cancel; a single atomic write on Save, no empty draft created simply by opening. Manage notes opens larger dialog when draft empty. Tools/search/pinned notes lead to existing manager. Do not lose draft on failure or save twice.
- Google Workspace quick popup: open Docs, Sheets, Slides, Forms, Drive and Calendar; create blank Docs/Sheets/Slides/Forms through `.new` links. Uses existing default browser sign-in; no API permission. Open specific docs with ordinary URL shortcuts. Google Workspace is distinct from grouped Workspaces.
- Calculator: arithmetic expression, keyboard/button input, copy result, clear. Support + − × ÷, parentheses, powers, modulo (%) not percentage; use division by 100 for percentages. AST whitelist, not `eval`, restrict length/exponents/results. No full scientific calculator requested.
- Karaoke: song AND artist required, open YouTube karaoke search and Google lyrics search with unquoted, URL-encoded terms. No lyric scraping or playback service.

## R3 — Workspaces (I)

- Create named ordered collection of websites, local .exe applications, files, folders, VS Code project folder or `.code-workspace`. Examples: university project = VS Code project folder + Streamlit docs + relevant datasets + ChatGPT + local assessment brief. Personal development or travel planning also possible.
- Add, edit, remove, reorder resources; copy existing shortcut targets into collection (independent copies); duplicate workspace with new IDs and unpinned default, rename/edit, reorder workspaces, pin/unpin and delete only definition (not actual files). Launch all or choose individual resources first. Preserve sequence; report each failed launch but attempt remaining resources. Browser new tabs requested, actual tab/window placement controlled by browser. Launching means request accepted, not proof external app loaded.
- VS Code discovery through PATH and standard Windows installation paths; use argument list `--new-window` and absolute project target. No shell interpolation. Use standard file associations for files/folders; do not launch untrusted imported targets. Nonstandard VS Code path support not yet implemented for project type.
- Acceptance: save, restart, edit, reorder, duplicate, pin, search, selectively launch and verify correct project in VS Code; all other existing data retained. Mock tests cannot establish Windows executable discovery/file association behaviour on owner machine.

## R4 — Technical activity logger (I)

Separate from OTJ. User's spreadsheet tracks Date, Thing, Category (e.g. technical projects, networking, maintenance). Current UI asks sheet URL, worksheet (default Sheet1), Connect/refresh categories, date, activity description, and dropdown category. Store URL and sheet title after connection. No local copy of activity history; no invented category taxonomy. Read existing validation dropdown in D3 (list or range); validate `B2:D2` header names case-insensitively; append into B–D after last populated row (not overwrite an existing row or other columns). Copy validation to new row if needed, set date format `dd/MM/yyyy`, write literal text, fail clearly on missing headers/empty categories/no space. If result uncertain, check real sheet before retrying; no dummy live writes. Service account already used; credential JSON at `%LOCALAPPDATA%\DigitalAssistant\credentials\google-sheets.json`, never committed. User must share target sheet with service account and enable suitable API permissions during setup if needed; do not reuse this account for personal Calendar OAuth.

## R5 — OTJ assistant (I; advanced bulk A/deferred)

- Explicit goal: reduce repetitive OneAdvanced entry, not generate records automatically. Only completed training, real learning impact, manually reviewed/submitted or cancelled. No eligibility/duplicate-check confirmation checkbox on initial form (owner asked to remove it in V0.4); session selection remains; existing confirmation for previous entry when continuing is deliberate safety. Do not fabricate log entries or bypass portal controls.
- Four stages (V0.5): Activity (semester or single entry, date, manage saved presets), Details (select attended sessions, timing/type normally hidden for semester, shown for individual, actual learning impact), Review (all fields, totals, validation), Log (open visible browser, user opens Add Hours, explicit Fill open form, progress, manual submission). Back preserves information unless timetable changed; no editing while subprocess active. If unsure about any submission, inspect Timelog before retry.
- Semester A: source default morning 09:30–12:30 and afternoon 14:00–17:00, both 3 h, Traditional face-to-face session. Owner's saved names previously Fundamentals programming lecture and QDD lecture; do not replace saved values. Semester B exactly:

| Time | Session | Duration |
|---|---|---:|
| 10:00–11:30 | IOT4000U Software Engineering Tools, Techniques, and Practice — Lecture | 1h30 |
| 11:30–13:00 | IOT4000U Software Engineering Tools, Techniques, and Practice — Lab | 1h30 |
| 14:00–15:30 | IOT453U Quality Driven Development — Lecture | 1h30 |
| 15:30–16:30 | IOT4000U Software Engineering Tools, Techniques, and Practice — Lab | 1h |

Total B 5h30. Semester C unknown, empty until configured by user. Saved overrides in `otj_semesters`; retain legacy `otj_presets`. Default activity Traditional face-to-face session. Exact supported options in `app/otj.py::ACTIVITIES`. Single entry default 09:00, 1h, user edits.
- Validate positive duration, hours 0–23, minutes 0–59, valid date/start/type, completed by now, within same day, non-overlapping selected sessions, nonblank actual impact <=2000 UTF-16 units. At least one selected. Do not weaken validation to enable false records.
- Browser contract: see Architecture. Open a fresh Add Hours drawer manually on Timelog; fill six fields only after explicit command; verify them; refuse populated form, retain same entry on errors. User reviews/submits/cancels manually. Draft progress is not submission progress. No automatic duplicate detection or bulk multi-day support. Do not reintroduce URL query-based drawer check.
- Future advanced OTJ (A, V0.13): choose multiple dates/weeks, timetable generation, holiday/sickness/non-teaching exclusions, duplicate detection against existing entries, editable review table, progress/hours tracking, more reliable automatic drawer opening if safe, technical activity history, CSV exports, custom activity logging templates. Keep manual confirmation of submission unless owner explicitly revisits safety and portal rules; no fake hours. Semester boundaries and holidays must be verified with owner before generation. No mandatory feature now.

## R6 — Calendar (A; next release V0.6.2–0.6.5)

Owner primarily uses Google Calendar for annual leave, birthdays, social events, travel and holidays. One personal Google account only. Wants quick creation, today's events, upcoming events, reminders and desktop notifications. Small popup with four immediately visible fields: event name, date, start/end time, all-day toggle. Default event duration 1 hour. Main goal fewer clicks than Google Calendar; all three goals (quick entry, UI improvement, useful dashboard) equally important. Big update welcomed but split into checkpoints.

### R6a — Authentication (A, V0.6.2)

- Use Google Calendar API and personal Google OAuth desktop flow, not service account or prefilled browser URL as primary implementation. Optional integration; rest of app must work disconnected/offline. Sign-in in normal browser, grant appropriate minimum scopes, store tokens securely outside Git, refresh where permitted. Connection status, account identity where feasible, disconnect control; meaningful errors including denied/cancelled login, missing client configuration, expiry and network failure. Never ask for password or secrets in chat. Guide owner through Google Cloud setup using current official instructions at implementation time; specific client/scopes/storage mechanism not chosen yet.
- Keep auth/data retrieval separate from UI; avoid blocking GUI thread; mock API/credential store, no live calendar writes during tests. First checkpoint establishes read capability, not event creation. Plan scopes for later event creation without unnecessary calendar management permissions. Explicitly document whether disconnect means local token removal and/or remote revocation.

### R6b — Quick events (A, V0.6.3)

| Preset | Default | Recurrence / extra |
|---|---|---|
| Standard | 1 hour | none |
| Birthday | all day | annual |
| Full day off | all day | none; suggested title Day off |
| Half day off — AM | configurable morning hours | none |
| Half day off — PM | configurable afternoon hours | none |
| Holiday | multiple full days | inclusive first/last dates in UI |
| Appointment | 1 hour | none |
| University deadline | all day | none |
| Social event | 1 hour | none |

Nine presets including Standard. User chose other eight explicitly; standard is agreed baseline. Selecting preset applies defaults, not hard-coded employer hours. Start/end and all-day editable; exact leave hours, default colour/reminder and naming conventions unresolved. Proposed optional auto-append Birthday suffix; don't assume exact desired naming. Editable preset defaults in Settings; custom user-created presets were proposed earlier but not explicitly selected in questionnaire, confirm scope before expanding. More options hides recurrence (none/daily/weekly/monthly/yearly), location, description, reminder settings and potentially calendar/colour selection. One primary calendar/account default; selection among calendars not explicitly requested. Use timezone-aware date-times (owner in UK; handle DST), Calendar all-day exclusive end dates (convert from inclusive UI), recurrence semantics and sensible handling of midnight/invalid ranges. Validate title/time/date, guard repeated clicks, do not claim success without API confirmation. For uncertain network result reconcile before retry; prefer idempotency strategy where feasible. No full edit/delete UI or natural-language parsing in V0.6.

### R6c — Agenda and dashboard (A, V0.6.4)

Dedicated Calendar page for today/upcoming, quick creation and open existing events in Google Calendar. Small month navigator/date picker concept; don't build elaborate weekly editor. Home modular Your day card with today's events and coming up; hidden/compact when disconnected, no invented example events in production. Integrate existing homepage visibility settings. Expand recurring instances accurately, show all-day vs timed/multiday, timezone handling. Clear loading/empty/disconnected/error states. Cache upcoming events as appropriate, show last-updated/stale label and no claim of live data when offline. Cache privacy/retention/size TBD. No agenda/API code in V0.6.1.

### R6d — Reminders (A, V0.6.5)

Calendar reminder defaults or overrides at event creation (example choices none, 10 min, 1h, 1 day; actual defaults configurable). Desktop notifications while app running, avoid repeats; account for timezones and past events; handle permission/error. Closed-app background notification support deferred until tray/startup V0.10; do not claim alerts while app fully closed. Google Calendar's own reminders remain independent. Notification privacy and exact scheduling implementation TBD.

## R7 — Developer centre (A, V0.7)

High enthusiasm from owner. Git dashboard: discover repos within configurable personal projects root (default known C:\Personal-projects), show branch, working-tree changes, last commit, unpushed commits, remote status, changed files/history, open VS Code/GitHub. Read-only first; actual remote freshness distinguish from cached tracking refs, no automatic fetch/push or credential prompt by default. Optional commit/pull/push controls require review/explicit action; do not bypass Git hooks (owner has used a separate project commit report hook). Project creator: name and language/framework (Python, Streamlit, JS and other templates), generate folders, starter files, README, `.gitignore`, initialise Git, optional venv and VS Code, matching workspace. Avoid overwrite, path traversal, arbitrary shell, and installing dependencies without disclosure/consent. Exact templates/UI TBD.

## R8 — System centre (A, V0.8)

PC monitor: live CPU, RAM, disk, battery, graphs, hardware specs, uptime, top processes; GPU/temperature when supported. Show unsupported metrics as unavailable, avoid unnecessary admin access and high idle cost. Network diagnostics: Wi-Fi signal, band/frequency/channel, local IP/gateway/DNS, latency, loss, internet/DNS reachability, network usage, useful layered explanations and exportable report. User has previously investigated Wi-Fi and home streaming; useful for distinguishing router/Wi-Fi/DNS/internet issues. Do not collect passwords or silently transmit sensitive network details. No destructive changes. Exact dependencies/platform metric APIs TBD.

## R9 — Utilities (A, V0.9)

PDF toolbox: locally merge, split, extract, reorder, rotate pages; convert images to PDF; extract text; compress when supported; preview and export. No third-party upload. Preserve originals unless explicitly requested; warn on encrypted/unreadable files. Clipboard: searchable text history, pinned snippets, click to copy, configurable retention, pause/clear sensitive entries, exclusions if feasible. Privacy default and encryption decision required before implementation; no secret harvesting or syncing by default. Clipboard manager should be compact popup, PDF complex full page.

## R10 — Windows integration (A, V0.10)

Optional system tray/start on login, global hotkey, searchable command palette, quick note/event/tool popups without main window, minimise to tray vs quit, recently used items, configurable shortcuts, background reminder support, low-resource idle mode. Respect explicit quit and user control over startup; no unsolicited autorun. Handle shortcut conflicts and notification permissions.

## R11 — Travel and information (A, V0.11)

Integrate existing separate National Rail project: live railway departures, station search, favourites, New Malden (NEM) ↔ Waterloo (WAT) direction toggle, delays/cancellations/platforms, automatic refresh (existing project target 60 s) and countdown/manual refresh, homepage train widget, local forecast and optional disruption alerts. Reuse ideas from separate working Streamlit/National Rail API project; don't assume its source/key is in this repo. API provider/rate limits/credentials need current verification. Don't fabricate trains or weather; handle empty data, no network, stale timestamps. Weather provider not chosen.

## R12 — Customisation (A, V0.12)

Reorder homepage sections/widgets (drag/drop), widget sizes/show-hide (basic visibility already I), custom accent colours, additional themes, custom icons, adjustable font size, to-do/checklists, countdown, focus timer, import/export appearance. Preserve UI simplicity and accessibility; exact layout editing design unresolved.

## R13 — Automation engine (A, V0.14)

Visual multi-step workflows, schedule/time/recurrence and weekday workspace launch, optional delays/conditional actions, approved scripts, templates, desktop notifications, execution history, retries/cancel/failure reports. Scope each trigger/action, dry run where practical, explicit user authorisation, no untrusted shell or silent destructive actions, transparent background execution. Not implemented.

## R14 — V1.0 distribution (A)

Standalone Windows installer, no Python needed for end user, first-run onboarding, optional integrations, secure credential storage, automatic settings backup, import/export data, shareable workspaces/workflow templates without credentials, update checking, documentation, accessibility and performance review, regression/manual testing. Packaging/signing/update mechanism TBD. No mandatory online account just to launch. Release should be useful without every proposed future integration.

## R15 — Not planned for V1.0

**P:** custom API dashboard, AI natural-language assistant, cross-device sync, mobile companion, plugin architecture, community templates, file organiser. **Rejected/deprioritised:** text formatter, unit converter, dedicated quick search, screenshot utility. No separate full calendar editor, multiple Google accounts or natural-language event parsing in V0.6. No application rewrite to a different framework agreed.
