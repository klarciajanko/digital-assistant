# Digital Assistant · V0.7.2

Digital Assistant is a Windows desktop app built with Python. It launches groups of files, websites and apps, keeps local notes, shows Google Calendar events and checks the status of local Git repositories. It also logs technical activities to Google Sheets and fills OneAdvanced training drafts for manual review and submission.

## Install and open

1. Extract the source ZIP to a writable folder on Windows 11. Open the folder containing `setup.bat`.
2. Install the [Python Install Manager](https://docs.python.org/3.14/using/windows.html), open PowerShell, and run `py install 3.14`. Check that `py -3.14 --version` prints `Python 3.14.x`.
3. Double-click **setup.bat** with an internet connection. It creates a local `.venv`, installs the Python packages and downloads Playwright Chromium. From PowerShell you can run `.\setup.bat` to keep the output visible. Look for **Setup complete**.
4. Double-click **Launch DA.bat**. Home opens without an account. Try the calculator or save a note, then add your own local shortcuts in **Shortcuts**.

For updates, close the app, back up your settings and run **setup.bat** again from the updated folder. The app continues to use your existing Windows user data.

## Where to find things

| Page | Features |
| --- | --- |
| **Home** | Launch pinned tools, open favourite shortcuts, view pinned notes and workspaces, and optionally see recent shortcuts and the agenda. |
| **Calendar** | Check the connected account’s primary Google calendar, browse dates, open events in the browser and create an event. |
| **Workspaces** | Save a group of resources for a task and open all or selected resources. |
| **Shortcuts** | Add, edit, categorise, favourite or delete links to websites, local folders and Windows applications. Optionally assign an emoji to each shortcut. |
| **Tools** | Find all seven tools, including unpinned tools. Click a star to change which tools appear on Home. |
| **Developer** | Scan the configured projects folder, review changed files, and open a repository in VS Code or on GitHub. |
| **Settings** | Change the theme and Home sections, manage Calendar access and event presets, and configure desktop reminders. |

## Home and navigation

- **Global search** is available on every page. It finds pages, tools, shortcuts by name, type or category, note titles and text, and workspaces by name or resource. Use Up and Down to select a suggestion, Enter to open it, Tab to accept the inline preview, and Escape to dismiss suggestions. Hiding a Home section leaves its contents searchable.
- **Manage** reveals pin and edit controls. Tool pins and shortcut favourites are independent. The launcher also works with the keyboard using Tab, Enter and Space.
- **Settings → Homepage** controls Quick actions, Your day, Workspaces, Pinned notes, Favourites and Recently used. Your day and Recently used start hidden. The app remembers the last ten shortcut IDs and shows up to four on Home.
- **Appearance** offers Soft Dark, Clean Light, Sage and Midnight Blue. The app remembers the selected theme and whether the sidebar is collapsed.

## The seven tools

| Tool | What it does |
| --- | --- |
| **New event** | Choose a preset, enter a name, set dates and times, then review before saving to Google Calendar. |
| **Quick notes** | Capture a note from Home with Save or Cancel. Open the full manager from Tools to search, edit, pin and delete notes. The manager autosaves edits. |
| **Google Workspace** | Open Docs, Sheets, Slides, Forms, Drive or Calendar in the browser. Create blank documents, spreadsheets, presentations and forms using the browser’s Google sign-in. |
| **Calculator** | Type an expression or use the buttons, then copy the result or clear it. Supports parentheses, powers and remainders. The `%` operator gives the remainder after division. |
| **Karaoke** | Enter a song and artist to open a YouTube karaoke search and a Google lyrics search. Playback happens in the browser. |
| **Log technical activity** | Choose a date, describe the activity and select a category from the configured Google Sheet. Save adds a row to the sheet. |
| **OTJ assistant** | Prepare off-the-job training entries for OneAdvanced from a single activity or saved semester timetable. Review the entries and total hours before filling each draft. |

## Git dashboard

Install [Git for Windows](https://git-scm.com/install/win) and run `git --version` in a new PowerShell window to check it is on PATH. Open **Developer → Choose folder** to select a local folder containing your repositories. The app remembers it. Use **Scan folder** to refresh. Discovery stops at each working tree and skips dependency folders and linked directories.

- The table shows each repository’s current branch and working-tree status. The change count includes tracked changes and individual untracked files. Each detected rename counts once. **Clean** means no changes were counted.
- Select a row to see the repository path, latest commit and **Local tracking data**. Ahead and behind counts use the upstream ref already on disk. Scanning is read-only and works without a GitHub sign-in. Use a Git client to fetch fresh remote information.
- **Changed files** shows paths relative to the selected repository, with staged, unstaged, untracked and conflict statuses. Renames show the original and current paths. Use **Scan folder** to refresh the list and count together.
- Click **Open in VS Code** to open the selected folder. **Open on GitHub** appears when the repository’s `origin` points to a recognised GitHub URL.

## Workspaces

For example, a study workspace could include a VS Code project, a PDF assignment brief, a folder of lecture notes and a course website. Click the workspace to choose what to launch, or use **Launch all**. The app requests each resource in order and reports failures individually.

Add, edit, remove and reorder resources, copy targets from shortcuts, and duplicate, rename, reorder, pin or delete workspaces. Copied targets are independent. Deleting a workspace leaves the files on disk.

Only add trusted resources. Files use Windows file associations. VS Code projects can be folders or `.code-workspace` files. The app looks for VS Code on PATH and in standard Windows installation folders. Browser settings control where tabs open.

## Optional integrations

The **Google Workspace** launcher uses the sign-in in your default browser. Use the steps below for the separate Calendar and Sheets integrations. Keep credential files in your Windows profile.

### Google Calendar

1. Follow the [Calendar setup guide](docs/CALENDAR_SETUP.md) to enable the Calendar API, configure a test user and create a **Desktop app** OAuth client.
2. Save the downloaded JSON as `%LOCALAPPDATA%\DigitalAssistant\credentials\calendar-client.json`. Create the `credentials` folder if needed.
3. In **Settings → Google Calendar**, choose **Connect read-only** and complete sign-in in the browser. Choose **Check access** to verify the connection. Use **Enable event creation** if you want to save events from the app.

- **Calendar** shows the selected day and the next seven days in UK time, including recurring, all-day and multi-day events. Use the date picker, **Today**, **Refresh** or **Open**. The Calendar website shortcut opens the browser.
- **Your day** is an optional Home panel with up to two entries for today and two coming up. Enable it under **Settings → Homepage**. It can load event titles when the app starts. The app keeps recent results in memory and displays a timestamp and warning if a refresh fails.
- **New event** uses the selected date. Choose Standard, Birthday, Full day off, Half day off AM, Half day off PM, Holiday, Appointment, University deadline or Social event. The half-day defaults are 09:00–13:00 and 13:00–17:00. Holiday end dates are inclusive. Birthdays repeat yearly.
- **Optional details** include repeats, a Google reminder, location and description. **Back** preserves the draft. Only **Save to Google Calendar** sends it. Check Google Calendar before retrying an uncertain save. Duplicate checks cover repeat attempts from this app using the same name and start.
- **Settings → Edit event presets** changes the defaults. Use Google Calendar itself to edit or delete existing events.
### Windows desktop reminders

Go to **Settings → Desktop reminders** to enable alerts while the app is open. Choose one or more timings for timed events, such as **5 minutes before** and **At start**. All-day events can alert at a separate UK time on the first day. Click **Save reminders** to apply the selected settings.

Alerts are off by default. Event titles are hidden unless enabled in reminder settings. When enabled, the app checks the primary calendar about every five minutes and pauses alerts if the schedule is stale. **Test notification** requests a Windows banner without creating an event. [Desktop reminder setup](docs/CALENDAR_SETUP.md#v065--desktop-reminders)

### Google Sheets activity logger

1. In your Google Cloud project, enable the **Google Sheets API** and create a [service-account JSON key](https://docs.cloud.google.com/iam/docs/keys-create-delete).
2. Save the key as `%LOCALAPPDATA%\DigitalAssistant\credentials\google-sheets.json`. Share the target spreadsheet with the service-account email as **Editor**.
3. Put **Date**, **Thing** and **Category** in B2, C2 and D2, and add a category dropdown in D3.
4. Open **Tools → Log technical activity**. Enter the spreadsheet URL and exact worksheet tab name, then choose **Connect / refresh categories**. Confirm the dialog shows the worksheet and category count before saving an activity.

The app remembers the sheet details and keeps no local activity history. If a save is uncertain, check the sheet before retrying.

### OneAdvanced

Open **Tools → OTJ assistant**. A new profile starts in **Single entry** with empty semester timetables. To create a timetable, select a semester and choose **Manage saved timetable**. Select only sessions attended, enter the actual learning impact and review the times and total.

Existing saved timetables carry forward. If you still use the old built-in Semester B timetable, open the previous app version before upgrading, choose **Semester B → Manage saved timetable**, then click **Save**. This saves those sessions in your local settings. You can also recreate your timetable through the same editor after upgrading.

For autofill, choose **Open OneAdvanced** and sign in to the supported MyWorkplace Timelog in the dedicated Chromium window. Open **Add Hours** manually and click **Fill open form**. Review and submit or cancel each draft in OneAdvanced. The progress bar counts drafts filled. If anything is uncertain, check Timelog before retrying.

## Local data and privacy

Settings, notes, shortcuts, workspaces, presets and the chosen projects folder live in `%LOCALAPPDATA%\DigitalAssistant\settings.json`. This file is plain text. Run one copy of the app at a time. Close it and back up settings before upgrading. Keep local settings, backups, browser profiles and credentials out of Git and shared copies.

Calendar tokens are encrypted for the current Windows account. The downloaded client JSON is a separate file. **Disconnect** removes the saved Calendar sign-in on this PC. Google account permissions can be revoked separately.

## Tests and project notes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use temporary settings and Git repositories, simulated Google responses and a local Chromium form. Check real Windows launches, browser behaviour and account connections separately. Never send test records to a live sheet or training portal.

Before preparing a release, run `.\.venv\Scripts\python.exe release_check.py` from the checkout. After staging is approved, run it with `--staged` to check the exact Git index. The checker reports filenames and categories for sensitive paths or recognised credential patterns. Review the release contents and Git commit identity separately. Git archives of older revisions can still contain material removed from the current tree.

See [requirements](docs/REQUIREMENTS.md), [architecture](docs/ARCHITECTURE.md), [known issues](docs/KNOWN_ISSUES.md), [release history](docs/CHANGELOG.md) and the [roadmap](docs/ROADMAP.md).
