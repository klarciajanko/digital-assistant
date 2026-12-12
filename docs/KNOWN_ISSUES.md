# Known issues, verification gaps and deferred work

Last updated 12 Dec 2026. Labels distinguish observed defect, verified code limitation, possible risk and unimplemented feature. Do not present possible risks as confirmed bugs.

## KI-01 — Manage-mode launcher label overlaps icon (fix awaiting owner review)

The original report involved the wrapped Google Workspace label in Manage mode. Offscreen measurements reproduced a 15 px difference in pin alignment. The launcher now allows two lines above controls and more for longer titles. Native Windows checks passed in four themes at 125% Qt scale. The original overlap was not independently reproduced. Recheck at the owner’s normal scale if it recurs.

## KI-02 — Windows test count confirmed

The Windows virtual environment passed 108 tests before the launcher fix and 112 after it. The V0.6.4 suite passed 164 with no skips. See [Changelog](CHANGELOG.md) for test history and live verification limits.

## KI-03 — OneAdvanced fragility (historical fixed issue + ongoing integration risk)

Old URL-query drawer guard fixed after repeated failures. Preserve protected source and tests. Portal selectors, authentication, field formatting and default values can change externally. Current browser tests use local mock HTML, not live portal. User confirmed actual autofill after hotfix, not every future portal state. Live multi-entry submission history not independently inspected. Current code requires exactly one Timelog tab, a fresh drawer, manual Add Hours and review/submission. If partial fill fails, cancel and reopen fresh, retry same entry. If browser closes/response uncertain, check Timelog before retry. Never submit test records. Advanced duplicate detection and automatic drawer opening deferred. Semester C unconfigured.

## KI-04 — Calendar verification and limits

Klara verified live sign-in and read access after restarting V0.6.2. Klara also confirmed event creation and accepted the staged popup. Her agenda screenshots showed events blending together. Klara accepted the revised layout and month picker. A restart can reuse a valid access token. Renewal after expiry and [local disconnect](CALENDAR_SETUP.md) remain unverified with a live account.

The agenda reads the primary calendar only. The app keeps a previous result in memory if refresh fails. Closing the app clears the cache. Repeat insert checks use the event name and start time. They cannot detect every duplicate, especially events created elsewhere. Check Google Calendar before retrying an uncertain save. Google event reminders are available. V0.6.5 can request Windows notifications while open. Windows reported message support during native testing. Actual banner delivery, Do not disturb behaviour and live scheduling still require owner verification. Stale schedules pause reminders. See [test steps](CALENDAR_SETUP.md#v065--desktop-reminders).

## KI-05 — Persistence and privacy limitations (source verified)

Local JSON settings contain plain note text, URL/path metadata and other preferences. Not encrypted/synced. No multi-instance locking. The app makes one-off backups for the first preset and agenda migrations. There are no scheduled backups. Atomic temp replacement and `_replace` rollback newer keys; older shortcut save/delete/record mutate in memory before save, so failure handling not uniformly transactional. Do not run parallel instances with same settings. Invalid settings validation can stop startup; preserve original and back up. The ignore rules cover known credential filenames but arbitrary JSON can still be tracked. Keep credentials, browser profiles, settings and backups outside Git. Calendar tokens are encrypted for the current Windows user.

## KI-06 — External actions and Google Sheets limits (source verified / risk)

Browser controls new tab placement. `os.startfile` Windows only; VS Code discovery may fail for nonstandard installs (add normal app shortcut as workaround, project folder opening needs discoverable executable). Launch success is OS/browser acceptance, not proof loaded. Google Sheets logger synchronous requests can temporarily block UI, uses B–D with expected headers and D3 dropdown, no local history. Concurrent external sheet writers may race despite next-row check, and a network error can leave ambiguous write result: verify sheet before retry. No live service account/sheet tested in this handover. Don't change to automatic retries. No external credential files supplied.

## KI-07 — UX remaining gaps (known scope)

Current larger notes manager/OTJ are modal dialogs not embedded pages, despite long-term preference for complex tools in main window. No global shortcut/command palette or tray yet. Homepage visibility toggles exist but no drag/drop, widget sizing, user font size/accent customization. Do not reintroduce full-wall cards. System category empty. Workspaces and Google Workspace naming collision internally (`workspace` tool vs grouped Workspaces) can be confusing; retain identifiers/data compatibility, consider clearer user-facing text only with approval.

## KI-08 — Historical evidence limits for V0.6.1

Handover assembled from source archives and available conversations, not actual owner filesystem/settings/Git history. Earlier full transcript before V0.3.3 only partially recoverable; early archive lists and retrieval used, missing details marked. That original handover covered documentation only. Later changes are recorded in the changelog. Read local code and `git status` before implementing. Proposed roadmap features and example screen data not implemented or real user data. See Handover for baseline hashes and setup.
