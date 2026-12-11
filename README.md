# Digital Assistant — V0.4

Personal Windows desktop assistant for productivity, shortcuts and automation.

## Run

From the project root in PowerShell:

```powershell
.\.venv\Scripts\python.exe main.py
```

Dependencies are unchanged from V0.3.3. For a fresh installation, create a virtual environment, install `requirements.txt`, and install the Playwright Chromium browser (`python -m playwright install chromium`) if using OTJ autofill.

## V0.4

- **Quick notes:** open from Home or Tools, create notes, edit title/body, search either field, pin notes to Home, and delete after confirmation. Every edit saves locally. Notes are plain text, stored in `settings.json`, not encrypted or synced to Google. If saving fails, the editor keeps the draft and retries before changing notes or closing.
- **Google Workspace:** open Docs, Sheets, Slides, Forms, Drive and Calendar in the default browser. Create new Docs, Sheets, Slides and Forms directly. Google handles authentication using the browser's account; no API setup or new credentials are needed. To open a specific existing document directly, add its URL as an ordinary website shortcut.
- **Quick actions:** all six tools are pinned initially. Click the star on a tool card to toggle its homepage pin. Unpinned tools remain accessible from Tools and Home search. Existing shortcut favourites remain separate.
- **Themes:** Settings → Theme. Soft Dark (default), Clean Light, Sage and Midnight Blue. The choice applies immediately and persists. The Windows title bar follows the theme where supported by Windows.
- **OTJ assistant:** removed the extra eligibility/duplicate-check confirmation checkbox. Individual session selection, validation, manual opening of Add Hours and manual review/submission remain unchanged. No automatic submission or advanced bulk logging added.

Existing user settings are migrated additively at startup. Shortcuts, recent history, Google Sheets settings, and saved OTJ semester presets are retained. Settings are normally in `%LOCALAPPDATA%\DigitalAssistant\settings.json`. Browser profiles and Google credentials remain in their original locations outside this repository. Back up settings before upgrading. Do not run multiple instances against the same settings file.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The suite includes the original tests, model/persistence and migration tests, theme contrast checks, local Chromium form tests, and Qt offscreen smoke tests. GUI tests are skipped when PySide6 is unavailable. They use temporary settings and mocked browser/process launches; they do not write to real Google Sheets or OneAdvanced. The V0.4 build environment lacked PySide6 and could not install it, so the GUI tests must be run on a machine with the existing project environment. The local Chromium fixture verifies autofill and refusal to overwrite a populated form, with a mock HTML form rather than the live portal. Live Google sign-in and OneAdvanced submission are not part of the automated suite.

## Manual Windows smoke check

1. Launch the assistant and confirm existing favourites and shortcuts are present.
2. Open Settings; switch through each theme. Restart and confirm the chosen theme persists.
3. Open Quick notes, create and edit a note, pin it, search by body text, close and reopen. Confirm it appears on Home. Delete your test note.
4. Unpin Calculator from Home, then pin it again from Tools. Open it and evaluate `2+2`.
5. Open Google Workspace, open an existing document list, and create a new blank document if desired. This uses your ordinary browser.
6. Open OTJ Assistant, verify Semester A/B presets and that the extra checkbox is gone. If testing autofill, use actual completed eligible training only, review manually, and cancel rather than submit any test form. Existing browser automation source is unchanged.
7. Check Karaoke and the technical activity logger. Do not write test entries to a real activity sheet.

## Next planned release

V0.5: grouped shortcuts / workspaces. Calendar quick-add, additional system integrations and advanced OTJ logging remain future work.
