# Decision log

Historical choices and rationale, with implementation status. Dates are approximate release sequence from the conversations of 10–12 December 2026, not Git commit dates. The owner can revisit decisions; avoid reopening settled choices unnecessarily.

| ID | Decision | Rationale and status |
|---|---|---|
| D01 | Personal Windows desktop, Python/PySide6 | Local Windows automation and learning; work laptop not accessible. Implemented. No rewrite approved. |
| D02 | Small first version, incremental milestones, AI-assisted code | Useful quickly, then expand. Owner wants to understand code, especially APIs/OOP/architecture. Existing Git/ZIP checkpoints; moving to Codex local workflow. |
| D03 | Local JSON settings, no backend account | Simple and portable early version. Additive migration, keep user settings out of repo. Implemented. Backup/locking/secure broader storage improvements pending. |
| D04 | Distinguish activity log from OTJ | Technical spreadsheet records activities, not automatic eligibility for apprenticeship hours. Separate UI and validation. Implemented. |
| D05 | Google Sheets, not local activity log | User wanted existing sheet and category dropdown; use B–D, preserve other columns and data validation, service account outside repo. Implemented. Existing openpyxl dependency is historical; not proof of current Excel feature. |
| D06 | Calculator expression parsing | Safe AST whitelist rather than arbitrary evaluation. Modulo semantics explicitly labelled. Implemented. |
| D07 | Karaoke links, not external media integration | Song + artist, YouTube karaoke and Google lyrics, no quoted queries. Implemented. |
| D08 | Visible OneAdvanced browser and manual submit | Owner wants autofill, not automated submissions. Existing portal session persisted locally; explicit fill/review, only genuine learning. Implemented, protected. |
| D09 | Exact working drawer detection | Old query-dependent `page.url` guard failed despite open form. Use visible drawer and live `location.href`, process pending events; verified by owner's “IT WORKS!!!!!”. Don't regress. |
| D10 | User-managed semester timetables | New profiles start with empty timetables. Existing profiles keep saved overrides and legacy Semester A presets. Implemented. |
| D11 | Defer advanced OTJ | Repeated troubleshooting exhausted owner. Prioritise notes, Workspace links, grouped websites and fast calendar. Advanced bulk dates now V0.13. |
| D12 | Remove initial OTJ confirmation checkbox | User explicitly said not needed; retain session selection, validation and manual submission. Implemented V0.4. Subsequent per-entry review confirmation remains for safety. |
| D13 | Four themes, better type | Old UI too dark and font disliked. Soft Dark default, Clean Light, Sage, Midnight Blue; central tokens. Implemented V0.4. |
| D14 | Notes local and plain text, Workspace browser links | No new API credentials just to open docs; `.new` URLs; autosave manager. Implemented V0.4; note capture popup V0.6.1. |
| D15 | Workspace copies independent | Group resources including VS Code project paths; ordering and selective launch; do not mutate original shortcut or delete actual files. Implemented V0.5. |
| D16 | OTJ progressive disclosure | Four stages Activity→Details→Review→Log; avoid musty one-form UI. Keep browser automation unchanged. Implemented V0.5. |
| D17 | Manage mode, category grouping, collapsible sidebar | Hide clutter until needed; separate Personal/Development/System. Implemented V0.5, revised V0.6.1. |
| D18 | Launcher + modular dashboard, colourful icons | V0.4 and V0.5 still felt chaotic; owner questionnaire selected C with B, Google Chrome/Spotify/Apple inspirations, explicitly colourful. Implemented foundation V0.6.1. |
| D19 | Curated Home, visibility controls | No specific mandatory homepage contents, some scrolling okay; hidden recents default; empty groups hidden, search independent. Implemented V0.6.1. Full layout editor later. |
| D20 | Quick popups vs complex pages | Small quick action popups, complex tools full size. Partly implemented; notes manager/OTJ remain dialogs. Calendar page implemented in V0.6.4. |
| D21 | Optional Google Calendar connection | Separate personal OAuth client, Windows-encrypted tokens, separate read and write permission actions. Local disconnect keeps Google consent unchanged. |
| D22 | Nine editable event presets | Owner accepted staged entry. Half days default to 09:00–13:00 and 13:00–17:00. Birthday repeats yearly. Timing, title, repeat and reminder defaults can be edited. |
| D23 | Calendar milestones | Launcher, connection, event creation and agenda implemented. Your day is opt-in. Agenda data stays in memory and becomes stale after five minutes. V0.6.5 added opt-in Windows reminders. |
| D24 | Notifications while running first | Titles hidden by default. Local preferences apply independently of Google reminders. A temporary notification icon supports delivery. Persistent tray operation and startup remain planned for V0.10. |
| D25 | Developer/system tools high priority | Owner loves Git/project creator/PC/network, PDF highly useful, clipboard handy. Roadmap V0.7–0.9. Not implemented. |
| D26 | Drop generic utilities | Text formatter, unit converter, dedicated quick search and screenshot utility judged meh/not useful. File organiser optional. AI/API dashboard/sync beyond V1.0. |
| D27 | V1.0 bounded stable distribution | Installer, secure creds, backups, onboarding, accessibility, settings import/export, docs, testing; no endless feature creep. Planned. |

## Pending choices (do not assume resolved)

- Future Calendar choices include how to handle travel outside the UK. The current app uses the primary calendar and UK time. See [Calendar setup](CALENDAR_SETUP.md).
- Windows popup vs embedded page migration for complex tools, future drag/drop layout, icons/theme expansions, template languages, repo discovery policy, performance polling cadence, system metrics provider, PDF library, clipboard privacy defaults, background workflow security and packaging/signing/update method.
- Any undocumented pre-V0.3 details: early archives exist but full historical conversation unavailable; source supersedes discarded prototypes. Do not invent prior approvals.
