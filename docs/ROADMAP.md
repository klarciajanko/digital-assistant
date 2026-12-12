# Roadmap — agreed sequence as of 12 December 2026

Status: **implemented** means present in inspected source; **accepted** means owner reported passing/working; **planned** means not implemented. Scope is flexible; confirm expansions rather than treating all proposals as promises. Version numbering intentionally uses V0.10, V0.11 etc., not decimal numbers.

| Release | Focus | Status |
|---|---|---|
| V0.1–V0.3.3 + hotfix | Core launcher, technical log, karaoke, OTJ | Implemented; working OTJ confirmed after hotfix |
| V0.4 | Notes, Workspace links, tools/pins, themes, remove initial OTJ checkbox | Accepted |
| V0.5 + GUI-test hotfix | Workspaces, staged OTJ, compact cards, tool categories, collapsible sidebar | Accepted; owner reported 88/88 passing |
| V0.6.1 | Colourful launcher, grouped widgets, visibility settings, note capture, popup styling | Implemented; owner says good except Manage-mode layout |
| V0.6.2 | Google Calendar authentication and retrieval | Next; not started |
| V0.6.3 | Quick-add event presets | Planned |
| V0.6.4 | Calendar page, today/upcoming widgets | Planned |
| V0.6.5 | Reminders, cache, reliability, acceptance testing | Planned |
| V0.7 | Developer centre: Git and project creator | Planned; high interest |
| V0.8 | System centre: PC and network | Planned; high interest |
| V0.9 | PDF and clipboard toolbox | Planned |
| V0.10 | Windows tray, hotkeys and command palette | Planned |
| V0.11 | Trains, weather, travel widgets | Planned |
| V0.12 | Dashboard customisation and productivity | Planned |
| V0.13 | Advanced OTJ and activity history | Deferred until later |
| V0.14 | Workflow engine | Planned |
| V1.0 | Distribution and stable release | Planned |
| V1.x | Advanced optional capabilities | Proposed, not committed |

## Immediate sequence

1. Finish V0.6.1: reproduce and correct Manage-mode icon/label overlap, test wide/narrow layouts and all themes. Confirm real Windows test count; don't assume 108 pass merely because previous release did. Commit a stable baseline.
2. V0.6.2: optional personal Google account authentication, browser OAuth, connection/disconnect status, secure token handling, refresh, read access; no quick event creation yet. Verify current official Google Calendar API/OAuth documentation when implementing. Give setup instructions one step at a time. Preserve Sheets service account. Decide scopes, token protection, app configuration and cache before coding; no secrets in Git.
3. V0.6.3: nine presets (standard + eight selected by owner), small popup, name/date/time/all-day, 1h default, editable defaults, recurring events, inclusive multi-day holiday input, optional details/reminders, duplicate prevention. Test date boundaries/DST and failure/retry semantics.
4. V0.6.4: Calendar page with today/upcoming, small date navigator, open in browser, Your day homepage widget and visibility preference. Cache and disconnected states. Don't replicate full Google Calendar.
5. V0.6.5: desktop reminders while running, reliable refresh/caching, errors and integration QA. Background while closed deferred to V0.10. Owner acceptance before moving on.

## Subsequent milestone scope

- **V0.7 Developer centre:** discover repos, branch/status, uncommitted/unpushed counts, last commit, history and changed files, open VS Code/GitHub; optional explicitly triggered Git mutations. Project creator: Python/Streamlit/JS starter templates, directories, README/ignore, Git, venv, VS Code, matching workspace. Read-only Git dashboard first; confirm template choices.
- **V0.8 System centre:** CPU/RAM/disk/battery, graphs, hardware, processes, uptime, storage; optional supported GPU/temps. Wi-Fi signal/frequency/channel, IP/gateway/DNS, latency/loss, internet reachability, network usage, explanations and export. Low resource usage; Windows capability detection.
- **V0.9 Utility toolbox:** local PDF merge/split/extract/reorder/rotate, images→PDF, extract text, preview/compression if supported; searchable clipboard, pinned snippets, one-click copy, retention, pause/clear privacy controls.
- **V0.10 Windows integration:** optional tray/startup, global shortcut(s), command palette, quick popups independent of main window, background Calendar reminders while running in tray, minimise/quit, idle efficiency.
- **V0.11 Travel:** National Rail station search, favourite routes/stations, NEM↔WAT, live departure data and delay/cancellation/platform, auto refresh/countdown, Home widget, weather, optional disruption notifications. Separate train project is a reference, not bundled source.
- **V0.12 Personalisation:** drag/drop homepage, widget size/visibility, accent colours/new themes, icons/font size, to-do/checklists, countdown, focus timer, appearance import/export.
- **V0.13 Apprenticeship centre:** bulk OTJ dates/weeks, real timetable generation, exclusions for holidays/sickness/non-teaching days, duplicate detection, review/edit, safe automatic opening if viable, OTJ totals, technical log history, CSV, custom templates. User explicitly tired of OTJ debugging; do not bring forward unless requested. Preserve manual review/submission.
- **V0.14 Automation:** visual multistep workflows, schedules/weekday triggers, delays/conditions, approved local scripts, templates, notifications, history, retries/cancel and meaningful failure reporting. Design safety/security first.
- **V1.0:** installer without Python prerequisite, onboarding, optional integrations, secure credentials, backups, import/export, shareable templates, update checking, accessibility/performance, documentation and regression tests. Ship when stable and useful; optional features needn't block it.

## Post-V1 / excluded

Custom API dashboard, natural-language AI assistant, cross-device sync, mobile companion, plugin architecture and community templates are proposals. File organiser optional. Text formatter, unit converter, dedicated quick search and screenshot utility dropped/deprioritised. Full calendar editor, multiple accounts and natural-language event entry not V0.6 requirements.

Historical planning estimate for remaining work at V0.6 planning: 37–66 hours of AI-assisted development and owner testing (V0.6 5–9, V0.7 3–5, V0.8 4–6, V0.9 3–5, V0.10 3–5, V0.11 3–5, V0.12 3–5, V0.13 3–6, V0.14 5–10, V1.0 5–10). These were rough estimates, not commitments or evidence of completed work; actual integrations may take considerably longer. No need to use them as delivery deadlines.
