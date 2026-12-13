# Digital Assistant — approved roadmap (12 December 2026)

Owner decisions supersede older planning text. Existing requirements and safety constraints remain in force. Approved means authorised future scope, not implemented. Version IDs are proposed checkpoint identifiers; gaps are intentional. Implement only the requested checkpoint.

## Usage planning

L = low (roughly under 3% weekly allowance); M = moderate (roughly 3–10%); H = high (could exceed 10%); VH = very high (could exceed 20%). These are subjective planning bands, not measured consumption or guaranteed bounds. Use fresh threads for unrelated features, Sol Low for routine tasks and Medium when warranted; split H/VH into design, core logic, UI and verification checkpoints.

## Historical releases

| Release | Focus | Status |
|---|---|---|
| V0.1–V0.3.3 + hotfix | Core launcher, technical log, karaoke, OTJ | Implemented; working OTJ confirmed after hotfix |
| V0.4 | Notes, Workspace links, tools/pins, themes, remove initial OTJ checkbox | Accepted |
| V0.5 + GUI-test hotfix | Workspaces, staged OTJ, compact cards, tool categories, collapsible sidebar | Accepted; owner reported 88/88 passing |
| V0.6.1 | Colourful launcher, grouped widgets, visibility settings, note capture, popup styling | Launcher spacing fixed and tested. See KI-01 |
| V0.6.2 | Google Calendar authentication and retrieval | Owner verified sign-in and read access after restart |
| V0.6.3 | Quick-add event presets | Owner verified live creation and accepted staged popup |
| V0.6.4 | Calendar page, today/upcoming widgets | Owner accepted revised agenda and month picker |
| V0.6.5 | Reminders, cache, reliability, acceptance testing | Implemented locally. Live notification checks pending |

## Immediate priorities

1. Confirm V0.7.1 on the owner's preferred projects folder and verify the live launch buttons. Automated and native Windows checks used temporary repositories.
2. Verify V0.6.5 live reminder, refresh/privacy/duplicate suppression, renewal and disconnect when authorised.
3. Confirm changed-file details with the owner. Then implement history and branch information, followed by read-only diff.
4. Early follow-ups (IDs proposed):

| Checkpoint | Approved feature | Risk | Acceptance direction |
|---|---|---|---|
| 0.6.6 | Calendar multi-date selection | M | Proposed interpretation: select distinct dates for same event, preview each occurrence, handle timezone/DST and partial failures; confirm whether owner wants separate events or continuous span before implementation. Preserve existing recurrence and multi-day events. |
| 0.6.7 | Reorder tools/shortcuts in Manage mode | L–M | Persist order, preserve pins and categories, provide accessible controls; avoid overlap and data loss. Confirm ordering scope if needed. |

Bring tray support forward if useful; do not require all intervening milestones. V0.13 is entirely postponed. V1.0 need not wait for the complete automation engine.

## V0.7 Developer centre

Keep Git read-only; show local tracking freshness, handle missing Git and non-repositories. Project templates Python/Streamlit/JS: confirm choices, preview paths and commands, avoid overwriting; use explicit consent for Git init and environment setup.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.7.1 | Verify existing read-only repository dashboard | L | Tested on Windows. Owner acceptance pending |
| 0.7.2 | Changed-file details and first-run portability | L | Implemented locally. Owner acceptance pending |
| 0.7.3 | Commit history and branch information | L | Planned |
| 0.7.4 | Visual read-only Git diff viewer | M | Planned |
| 0.7.6 | Project creator with templates | M | Planned |
| 0.7.8 | Project-specific terminal commands | M | Planned |

## V0.8 System centre

Use Windows capability detection, nonblocking sampling, bounded graph history; show unavailable values honestly. Process viewer read-only. Storage scan cancellable; no deletion. Network diagnostics explain results; preserve earlier IP/gateway/DNS, latency/loss and reachability scope.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.8.1 | CPU, RAM and disk monitoring | L | Planned |
| 0.8.2 | Hardware specifications | L | Planned |
| 0.8.3 | Live performance graphs | M | Planned |
| 0.8.4 | Battery health monitoring | M | Planned |
| 0.8.5 | Running process viewer | M | Planned |
| 0.8.6 | Wi-Fi and network information | M | Planned |
| 0.8.7 | Network diagnostics | M | Planned |
| 0.8.9 | Storage analyser | M | Planned |

## V0.9 Utility toolbox

Local processing; never overwrite input by default. Preview page order and rename mappings; handle collisions. Clipboard history opt-in, pause/clear, retention and sensitive-data warnings; no cloud upload.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.9.1 | Merge PDFs | L | Planned |
| 0.9.2 | Split and extract PDF pages | L | Planned |
| 0.9.3 | PDF rotation and reordering | M | Planned |
| 0.9.4 | Image-to-PDF conversion | L | Planned |
| 0.9.5 | PDF text extraction | L | Planned |
| 0.9.7 | Pinned clipboard snippets | L | Planned |
| 0.9.8 | Automatic clipboard history | M | Planned |
| 0.9.9 | Batch file renaming | M | Planned |

## V0.10 Windows integration

Explicit quit stops background work; tray keeps existing reminders running. Startup opt-in; handle hotkey conflicts. Command palette reuses existing actions.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.10.1 | System tray and background operation | M | Planned |
| 0.10.2 | Optional launch on Windows startup | L | Planned |
| 0.10.3 | Global keyboard shortcut | M | Planned |
| 0.10.4 | Searchable command palette | M | Planned |

## V0.11 Travel and live information

Reuse existing National Rail project only when source is provided. Show scheduled/expected departures, platform, refresh status and stale/error states. Favourite routes including NEM–WAT; notification deduplication. Keep keys outside repo; no journey planner.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.11.1 | Live train departure board | M | Planned |
| 0.11.2 | Personal commute homepage widget | L | Planned |
| 0.11.3 | Station search | M | Planned |
| 0.11.4 | Favourite stations and routes | L | Planned |
| 0.11.5 | Train disruption notifications | M | Planned |
| 0.11.6 | Weather and forecasts | L | Planned |
| 0.11.7 | TfL disruption information | M | Planned |

## V0.12 Personal productivity

Persist tasks and preferences with additive migrations. Preserve all four themes and accessibility; distinguish recurring tasks from Calendar events. Dashboard layout must remain usable at narrow widths and have reset option.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.12.1 | To-do lists and checklists | L | Planned |
| 0.12.2 | Deadline countdowns | L | Planned |
| 0.12.3 | Focus timer | L | Planned |
| 0.12.4 | Recurring tasks | M | Planned |
| 0.12.6 | Custom accent colours and fonts | M | Planned |
| 0.12.7 | Reorder homepage sections | M | Planned |
| 0.12.8 | Resizable drag-and-drop widgets | VH | Planned |
| 0.12.9 | Import/export appearance presets | L | Planned |

## V0.14 Automation engine

Start with explicit manual execution and safe action registry; add cancellation, bounded retries and failure reporting before scheduling. Imported templates are data, never automatically trusted scripts. Preview side effects and require approval for sensitive actions.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 0.14.1 | Multi-action workflows | M | Planned |
| 0.14.2 | Run approved local scripts | M | Planned |
| 0.14.3 | Sequential actions and delays | M | Planned |
| 0.14.4 | Scheduled workflows | H | Planned |
| 0.14.5 | Conditional logic | H | Planned |
| 0.14.6 | Workflow history and error handling | H | Planned |
| 0.14.7 | Visual workflow builder | VH | Planned |
| 0.14.8 | Shareable automation templates | H | Planned |

## V1.0 Distribution

Package without Python prerequisite; optional integrations and first-run tutorial, skip/replay proposed defaults. Backups and imports exclude credentials and validate schema. Formal review deferred, but baseline security/accessibility/performance and regression checks remain release gates.

| Checkpoint | Approved scope | Risk | Status |
|---|---|---|---|
| 1.0-A | Standalone Windows executable | M | Planned |
| 1.0-B | First-run onboarding and tutorial | M | Planned |
| 1.0-C | Settings backup and restore | M | Planned |
| 1.0-D | Import/export shortcuts and workspaces | M | Planned |

See [FEATURE_BACKLOG.md](FEATURE_BACKLOG.md) for deferred and rejected scope. Historical roadmap retained in [ROADMAP_HISTORY.md](ROADMAP_HISTORY.md); not current implementation authority.
