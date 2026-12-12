# Known issues, verification gaps and deferred work

Last updated 12 Dec 2026. Labels distinguish observed defect, verified code limitation, possible risk and unimplemented feature. Do not present possible risks as confirmed bugs.

## KI-01 — Manage-mode launcher label overlaps icon (observed, open)

Owner's latest screenshot (12 Dec, V0.6.1) shows Quick actions in Manage mode. The two-line Google Workspace text touches/overlaps lower edge of blue app icon; other single-line labels and stars have different vertical alignment. Owner says other than this, good. Reproduce on real Windows in Sage; also test all four themes, Tools page (always has pins), Favourites in Manage, long/wrapped labels, minimum width, normal width, expanded/collapsed sidebar, DPI/text scaling. Compare normal and Manage mode.

Relevant source: `app/ui.py` `launcher_tile` (46px icon; word-wrapped title max width108; tile min height96; vertical margins7+7, spacing6), `tool_section` adds star control, `section` adds favourite/menu row, `launcher_grid` and `resizeEvent`; `app/theme.py` QSS. Hypothesis: layout compresses wrapped label/children because height allocation doesn't account for optional controls; exact cause not established. Measure Qt widget geometries and size hints; ensure icon/title/pin rectangles don't intersect, reserve consistent two-line label height where appropriate, use size policies/minimums, retain compact non-manage mode. Add real regression assertion after event processing; manually inspect screenshot. Do not simply remove text, pin controls or tests. No fix applied during handover.

## KI-02 — Current GUI test count not confirmed (verification gap)

V0.5 88/88 on owner Windows after test-only visibility timing fix. V0.6.1 prior build 92 non-GUI, 16 GUI cases not executed (three modules). Reconstructed handover run `python -m pytest -q`: 92 passed, 3 skipped. Owner marked acceptance checklist complete and says other than Manage issue good, but no explicit final V0.6.1 full pytest output in available history. Run 108 expected tests locally; report actual results. Offscreen Qt doesn't prove visual quality. Prior failed visibility tests needed Qt event processing, not assertion removal. Mock launch doesn't prove actual Windows paths or browser tab placement.

## KI-03 — OneAdvanced fragility (historical fixed issue + ongoing integration risk)

Old URL-query drawer guard fixed after repeated failures. Preserve protected source and tests. Portal selectors, authentication, field formatting and default values can change externally. Current browser tests use local mock HTML, not live portal. User confirmed actual autofill after hotfix, not every future portal state. Live multi-entry submission history not independently inspected. Current code requires exactly one Timelog tab, a fresh drawer, manual Add Hours and review/submission. If partial fill fails, cancel and reopen fresh, retry same entry. If browser closes/response uncertain, check Timelog before retry. Never submit test records. Advanced duplicate detection and automatic drawer opening deferred. Semester C unconfigured.

## KI-04 — Calendar not yet implemented (planned work, not a defect)

No Calendar API/auth/token storage/event creation/agenda/notifications. Existing Calendar links open browser. OAuth setup, client ID/consent screen/scopes, token storage, default half-day hours, naming/preset colours/reminders, cache and duplicate strategy unresolved. No automatic notifications when app closed; tray later. Do not assume Sheets service account provides access. Avoid prompting for passwords or storing tokens in repo.

## KI-05 — Persistence and privacy limitations (source verified)

Local JSON settings contain plain note text, URL/path metadata and other preferences. Not encrypted/synced. No multi-instance locking or automatic backup. Atomic temp replacement and `_replace` rollback newer keys; older shortcut save/delete/record mutate in memory before save, so failure handling not uniformly transactional. Do not run parallel instances with same settings. Invalid settings validation can stop startup; preserve original and back up. `.gitignore` has generic `.env`/venv exclusions, no blanket protection for arbitrary secrets JSON. Keep credential files outside repo, don't upload actual settings/profile. Address token storage before Calendar. Automatic backup and export planned V1.0.

## KI-06 — External actions and Google Sheets limits (source verified / risk)

Browser controls new tab placement. `os.startfile` Windows only; VS Code discovery may fail for nonstandard installs (add normal app shortcut as workaround, project folder opening needs discoverable executable). Launch success is OS/browser acceptance, not proof loaded. Google Sheets logger synchronous requests can temporarily block UI, uses B–D with expected headers and D3 dropdown, no local history. Concurrent external sheet writers may race despite next-row check, and a network error can leave ambiguous write result: verify sheet before retry. No live service account/sheet tested in this handover. Don't change to automatic retries. No external credential files supplied.

## KI-07 — UX remaining gaps (known scope)

Current larger notes manager/OTJ are modal dialogs not embedded pages, despite long-term preference for complex tools in main window. No global shortcut/command palette or tray yet. Homepage visibility toggles exist but no drag/drop, widget sizing, user font size/accent customization. Do not reintroduce full-wall cards. System category empty. Workspaces and Google Workspace naming collision internally (`workspace` tool vs grouped Workspaces) can be confusing; retain identifiers/data compatibility, consider clearer user-facing text only with approval.

## KI-08 — Scope/evidence limits

Handover assembled from source archives and available conversations, not actual owner filesystem/settings/Git history. Earlier full transcript before V0.3.3 only partially recoverable; early archive lists and retrieval used, missing details marked. No source changes performed. Read local code and `git status` before implementing. Proposed roadmap features and example screen data not implemented or real user data. See Handover for baseline hashes and setup.
