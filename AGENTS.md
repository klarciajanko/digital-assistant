# Digital Assistant — instructions for coding agents

These are persistent repository instructions for Codex and other coding agents. Owner: Klara. Working-tree baseline documented 12 December 2026, V0.7.1 (interrupted, verification pending). Read this file; consult `docs/HANDOVER.md` when resuming unfinished work or establishing an unfamiliar baseline. Consult only relevant documentation sections. The checked-out source and the owner's newest instructions override historical descriptions; do not silently treat roadmap ideas as implemented features.

## Mission and collaboration

- Build a genuinely useful personal Windows assistant, not a generic catalogue of utilities. Optimise for frequent real use, minimal friction, a clean launcher, reliable automation and learnable software architecture. See `docs/PROJECT_VISION.md` and `docs/REQUIREMENTS.md`.
- Klara is learning software engineering and wants to understand the project, even though AI is expected to write roughly 90% of the code. For substantive changes, explain why a change is needed, what files/classes are involved, how data flows and how to test it. Avoid unexplained jargon; define prerequisites when relevant. Do not turn every small change into a lecture.
- Use practical, direct UK English. Give exact PowerShell commands, paths and expected outputs when user action is required; explain unfamiliar commands briefly. Prefer small, sequential setup steps for OAuth/API configuration, with clear checkpoints and actionable errors. Never assume an API key or account connection exists. Do not ask the owner to paste a credential into chat or commit it.
- The owner likes backend logic, Windows automation, APIs, OOP and architecture; dislikes tedious front-end work and no-code approaches. Take ownership of UI implementation while offering concrete designs for meaningful choices. Avoid repeated questionnaires when requirements already exist. Ask a focused question only for consequential unresolved choices, or state a safe reversible assumption.
- Develop in the existing Windows repo (known local path `C:\Personal-projects\digital-assistant`). Personal laptop only; no access to or automation of the work laptop. No workplace systems/records except the user's explicitly authorised personal apprenticeship portal workflow.

## Working method

1. Inspect `git status` before edits and use task-specific searches of source, tests, README and commit history as needed. Preserve local changes; do not overwrite them or blindly regenerate the app. Establish the actual baseline rather than assuming every past patch is installed.
2. For milestone work read the target checkpoint in `docs/ROADMAP.md`; consult relevant requirements, design rules and known issues only. Make a short implementation plan. Keep one coherent checkpoint per change; V0.6.2 is authentication, not the entire Calendar feature set.
3. Keep changes narrowly scoped. Reuse Qt widgets, pure model functions, storage APIs, theme tokens and launch abstractions. Avoid adding dependencies without a clear need, documenting installation and impact. Do not introduce a web frontend or rewrite the application without approval.
4. Preserve existing settings and user data with additive, validated migrations. Use temporary directories and synthetic fixtures for tests. Back up local settings before schema upgrades; never reset pins, notes, semester presets, shortcuts, workspaces or themes just to simplify implementation.
5. Run targeted tests for routine changes; for substantial changes, shared infrastructure changes and release checkpoints also run the full suite (`.\.venv\Scripts\python.exe -m pytest -q`). Launch (`.\.venv\Scripts\python.exe main.py`) and check actual layout on Windows when possible. GUI tests should process Qt events before checking visibility; don't weaken assertions to make failures disappear. Offscreen tests are not visual QA.
6. Report changed files, material design decisions, test counts, failures/skips, unverified behaviours, and necessary manual steps concisely. Never report a mocked launch, mock Chromium form or unexecuted GUI test as live verification. Check the owner is satisfied before calling a checkpoint accepted.
7. Update documentation and changelog for substantive changes. Keep roadmap status labels honest. Ask before committing/pushing, irreversible operations, spending money, changing external account settings, or accessing live personal data unless explicitly authorised. Never force-push, reset, delete unrelated files, or expose secrets.

## Non-negotiable safety / regression constraints

- Protect the working OneAdvanced automation (`app/oneadvanced.py`). Do not modify its selectors, browser lifecycle, message protocol or typing/verification unless an explicitly approved OTJ automation task requires it. Do not restore the old URL-query drawer check. Preserve `app/otj_ui.py` for unrelated changes. The V0.6.1 code is the known working baseline.
- OTJ must prepare genuine completed eligible learning only. No fabricated descriptions, backfilled hours without evidence, automatic submit or fake live test data. A filled draft is not a submitted record; user reviews/submits or cancels manually in OneAdvanced. Warn before retrying uncertain submissions. Bulk dates and duplicate detection are deferred.
- Google Sheets activity logger is separate from OTJ and Calendar. Preserve header/column/category validation, no local activity log, service-account credentials outside repo and explicit Save. Never test by writing to the owner's real sheet. No automatic uploads or data collection.
- Do not read, print, move into the repo or include in releases real settings, API keys, OAuth tokens, credentials or browser profile. Use only dummy values in tests. Existing browser profile and Google service-account files must remain intact. Review ignore rules before adding OAuth token handling; `.gitignore` currently does not guarantee arbitrary secret JSON files are excluded.
- Launch trusted local resources only on deliberate user action. Validate paths/URLs, use argument lists and `shell=False`, avoid eval/arbitrary shell strings. Future automation must preview side effects, offer cancellation, and not execute untrusted imported scripts.
- Keep Calendar optional. Use least-privilege OAuth scopes appropriate to the agreed features, protect tokens at rest, separate account identity from sheet credentials, avoid accidental duplicates, never claim events were created until confirmed. No background notifications when app is fully closed until explicitly supported by desktop integration.

## UI standards

For UI changes consult relevant sections of `docs/DESIGN_GUIDELINES.md`. Approved direction: colourful rounded app icons on theme-aware, mostly flat surfaces; launcher + modular dashboard, not a wall of identical bordered cards. Use strong hierarchy, selective information, usable typography, small popups for quick tasks and full pages/larger views for complex ones. Maintain all four themes, keyboard navigation, accessible names, text labels, and narrow laptop layouts. In Manage mode ensure icon, wrapped label and pin/edit controls never overlap (current issue). Avoid another wholesale redesign unless requested.

## Documentation index

- [Vision](docs/PROJECT_VISION.md) — goals, learning preferences and exclusions.
- [Requirements](docs/REQUIREMENTS.md) — current behaviours and planned acceptance criteria.
- [Roadmap](docs/ROADMAP.md) — milestone order and post-V1 ideas.
- [Design](docs/DESIGN_GUIDELINES.md) — UI decisions and questionnaire results.
- [Architecture](docs/ARCHITECTURE.md) — verified module/data contracts and proposed future boundaries.
- [Decisions](docs/DECISIONS.md) — rationale and constraints.
- [Changelog](docs/CHANGELOG.md) — source/release evidence, test history.
- [Known issues](docs/KNOWN_ISSUES.md) — unresolved issues and limits.
- [Handover](docs/HANDOVER.md) — where to start, verification and next checkpoint.

- [Feature backlog](docs/FEATURE_BACKLOG.md) — postponed, rejected and unapproved ideas; not implementation authority.

## Resource efficiency and roadmap authority

- Work on one requested checkpoint at a time. Use targeted searches and file ranges; avoid repeated reads, broad scans, verbose logs, parallel agents for simple tasks and unrelated refactoring.
- Start new threads for unrelated milestones; persist material decisions and progress in the appropriate document without duplicating it.
- ROADMAP.md records the latest owner-approved scope and supersedes older planning statements in other docs, but does not override existing functional or safety requirements. Backlog entries require fresh approval. Approval is not evidence of implementation.
- Token risk is qualitative, not a quota guarantee. Split high-risk checkpoints into independently testable stages; stop at the requested boundary. Never sacrifice security, correctness or necessary testing to save tokens.
