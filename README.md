# Digital Assistant — V0.5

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

V0.6: Google Calendar quick-add, presets and agenda. Additional system integrations and advanced OTJ logging remain future work.

## V0.5 update

- **Workspaces**: use the new navigation page to create a named collection of websites, Windows applications, files, folders and VS Code project folders or `.code-workspace` files. Add new resources or copy existing shortcut targets into a workspace. Copies are independent: changing a shortcut later does not change the workspace. Use Move up/down to set launch order; the workspace management menu supports Edit, Duplicate, Pin/Unpin, Move up/down and Delete. Clicking a workspace opens a selection dialog; Launch all requests all resources immediately. A failed resource is reported without blocking other resources. Websites request new tabs in the default browser, but browser settings control actual tab/window placement. File opening uses Windows file associations; only add trusted files and applications. VS Code is located via PATH or standard per-user/system installation paths, and opened in a new window using an argument list (not a shell command). A non-standard installation can be added as a regular application resource, but project-folder launching requires a discoverable VS Code executable.
- **Homepage**: compact horizontal tool and shortcut cards, theme-coloured outline icons for navigation and built-in tools, and preservation of explicit saved shortcut emojis. Click Manage to show pin/edit controls on Home or Shortcuts; the Tools page exposes pins and the Workspaces page exposes management menus. Category filters and recent shortcuts are still available. Sidebar collapse/expand state is saved. Tools are grouped under Personal, Development and System (future tools; no new system monitor yet).
- **OTJ wizard**: Activity → Details → Review → Log. Choose semester or individual activity and date, select attended sessions and enter actual learning impact, review all fields and total, then explicitly open OneAdvanced. Back retains entries unless you change the selected timetable. Single-entry timing controls are shown by default; university session timing/type can be expanded as needed. Saved semester management remains available in step 1. Manual Add Hours, explicit fill, manual review/submission, and existing validation remain. The progress bar counts drafts filled, not submissions. If a fill was requested before the browser closes, check Timelog before preparing those entries again. No bulk multi-day logging or automatic submission was added. `app/oneadvanced.py` is unchanged from the V0.4 source.
- **Settings**: two additive keys (`workspaces`, `sidebar_collapsed`); existing values and all four themes are retained. No new dependencies or API credentials. All workspace data is local, in the existing settings file. Do not include credentials or sensitive files in shared workspace definitions.

### V0.5 installation

Close the app. Back up `%LOCALAPPDATA%\DigitalAssistant\settings.json`. Extract the incremental update ZIP over the existing V0.4 project folder. Run `python -m pytest -q` using the project's virtual environment, then launch `main.py` as before. The ZIP does not include settings, credentials, browser profile, Git history or a virtual environment. No reinstall of requirements is needed.

### V0.5 verification

The build environment passed all 76 non-GUI tests (48 prior + 28 new), including the existing local Chromium fixture. Both Qt test modules were skipped because PySide6 is unavailable here and pip could not obtain it. Run the full suite on Windows; the Qt tests use offscreen rendering, temporary settings and mocked launches. They do not test actual Windows file associations, live Google login, the live OneAdvanced portal or visual layout. Verify these manually:

1. Check Home in all four themes, with Manage off/on, sidebar collapsed/expanded, and a narrow window. Restart and verify your chosen theme and sidebar state. Verify existing notes, pins, shortcuts, Sheet settings and semester presets.
2. Create a workspace with a website, a project folder, an existing local file and a VS Code project. Reorder resources, save, duplicate, pin/unpin and search. Launch only one resource, then launch all; verify default browser tabs and the correct VS Code project. Remove a test workspace and confirm its files remain.
3. Run through the OTJ wizard with actual completed activity details. Confirm Back preserves details, review shows each selected entry and total, and an invalid/blank impact blocks progression. If testing the browser, open Add Hours and use a genuine completed activity; cancel a test form rather than submit it. Review any actual submissions manually. Verify the existing calculator, karaoke, notes, Google Workspace and activity logger, without creating fake live records.
4. Commit the update once accepted. V0.6 is the planned Calendar release; no Calendar API or advanced OTJ automation is included here.
