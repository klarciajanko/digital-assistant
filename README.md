# Digital Assistant · V0.7.1

I’m building a Windows desktop app in Python for everyday tasks and my apprenticeship. I use it to open the files, websites and apps I need together, take notes, check my Google Calendar and see which local Git projects have changes. It also helps me log technical activities in a spreadsheet and prepare training records for OneAdvanced. I review and submit those records myself.

## Where to find things

| Page | What you can do |
| --- | --- |
| **Home** | Launch pinned tools, open favourite shortcuts, view pinned notes and workspaces, and optionally see recent shortcuts and your agenda. |
| **Calendar** | Check your primary Google calendar, browse dates, open events in the browser and create an event. |
| **Workspaces** | Save a group of resources for a task and open all or just the ones you select. |
| **Shortcuts** | Add, edit, categorise, favourite or delete links to websites, local folders and Windows applications. Choose an emoji for each shortcut if you like. |
| **Tools** | Find all seven tools, including those you’ve unpinned. Click a star to change which tools appear on Home. |
| **Developer** | Scan your projects folder, check Git status, and open a repository in VS Code or on GitHub. |
| **Settings** | Change the theme and Home sections, manage Calendar access and event presets, and configure desktop reminders. |

## Home and navigation

- **Search** finds shortcuts by name, type or category, tools, note titles and text, workspace names and resources. Hiding a Home section leaves its contents searchable.
- **Manage** reveals pin and edit controls. Tool pins and shortcut favourites are independent. The launcher also works with the keyboard using Tab, Enter and Space.
- **Settings → Homepage** controls Quick actions, Your day, Workspaces, Pinned notes, Favourites and Recently used. Your day and Recently used start hidden. The app remembers the last ten shortcut IDs and shows up to four on Home.
- **Appearance** offers Soft Dark, Clean Light, Sage and Midnight Blue. The app remembers your theme and whether the sidebar is collapsed.

## The seven tools

| Tool | What it does |
| --- | --- |
| **New event** | Choose a preset, enter a name, set dates and times, then review before saving to Google Calendar. |
| **Quick notes** | Capture a note from Home with Save or Cancel. Open the full manager from Tools to search, edit, pin and delete notes. The manager autosaves edits. |
| **Google Workspace** | Open Docs, Sheets, Slides, Forms, Drive or Calendar in your browser. Create blank documents, spreadsheets, presentations and forms using your browser’s Google sign-in. |
| **Calculator** | Type an expression or use the buttons, then copy the result or clear it. Supports parentheses, powers and remainders. The `%` operator gives the remainder after division. |
| **Karaoke** | Enter a song and artist to open a YouTube karaoke search and a Google lyrics search. Playback happens in the browser. |
| **Log technical activity** | Choose a date, describe the activity and select a category from your configured Google Sheet. Save adds a row to the sheet. |
| **OTJ assistant** | Prepare off-the-job training entries for OneAdvanced from a single activity or saved semester timetable. Review the entries and total hours before filling each draft. |

## Git dashboard

Open **Developer → Scan folder** to scan your saved projects folder, which defaults to `C:\Personal-projects`. Use **Choose folder** to scan and remember a different location. Discovery stops at each working tree and skips dependency folders and linked directories. The dashboard needs Git on your PATH. Run `git --version` in PowerShell to check it is available.

- The table shows each repository’s current branch and working-tree status. The change count includes tracked changes and individual untracked files. **Clean** means no changes were counted.
- Select a row to see the repository path, latest commit and **Local tracking data**. Ahead and behind counts use the upstream ref already on disk. Scanning is read-only and works without a GitHub sign-in. Use your usual Git client to fetch fresh remote information.
- Click **Open in VS Code** to open the selected folder. **Open on GitHub** appears when the repository’s `origin` points to a recognised GitHub URL.

## Workspaces

For example, a study workspace could include a VS Code project, a PDF assignment brief, a folder of lecture notes and a course website. Click the workspace to choose what to launch, or use **Launch all**. The app requests each resource in order and reports failures individually.

You can add, edit, remove and reorder resources, copy targets from shortcuts, and duplicate, rename, reorder, pin or delete workspaces. Copied targets are independent. Deleting a workspace leaves the files on disk.

Only add trusted resources. Files use Windows file associations. VS Code projects can be folders or `.code-workspace` files. The app looks for VS Code on PATH and in standard Windows installation folders. Browser settings control where tabs open.

## Google Calendar

The [Calendar setup guide](docs/CALENDAR_SETUP.md) covers connecting one personal account, enabling event creation and checking the agenda. Local tools work without a Google account.

- **Calendar** shows the selected day and the next seven days in UK time, including recurring, all-day and multi-day events. Use the date picker, **Today**, **Refresh** or **Open**. The Calendar website shortcut still opens your browser.
- **Your day** is an optional Home panel with up to two entries for today and two coming up. Enable it under **Settings → Homepage**. It can load event titles when the app starts. The app keeps recent results in memory and displays a timestamp and warning if a refresh fails.
- **New event** uses the date you’re viewing. Choose Standard, Birthday, Full day off, Half day off AM, Half day off PM, Holiday, Appointment, University deadline or Social event. The half-day defaults are 09:00–13:00 and 13:00–17:00. Holiday end dates are inclusive. Birthdays repeat yearly.
- **Optional details** include repeats, a Google reminder, location and description. Back preserves your draft. Only **Save to Google Calendar** sends it. Check Google Calendar before retrying an uncertain save. Duplicate checks cover repeat attempts from this app using the same name and start.
- **Settings → Edit event presets** changes the defaults. Use Google Calendar itself to edit or delete existing events.
### Windows desktop reminders

Go to **Settings → Desktop reminders** to enable alerts while the app is open. Choose one or more timings for timed events, such as **5 minutes before** and **At start**. All-day events can alert at a separate UK time on the first day. Click **Save reminders** to apply your choices.

Alerts are off by default, and event titles stay hidden unless you opt in. When enabled, the app checks the primary calendar about every five minutes and pauses alerts if the schedule is stale. **Test notification** requests a Windows banner without creating an event. [Desktop reminder setup](docs/CALENDAR_SETUP.md#v065--desktop-reminders)

## Activity and training records

**Google Sheets** uses its own service account. Share the target spreadsheet with that account and keep its JSON file at `%LOCALAPPDATA%\DigitalAssistant\credentials\google-sheets.json`. The logger expects Date, Thing and Category in B2–D2 and a category dropdown in D3. Enter the sheet URL and worksheet name, then choose **Connect / refresh categories**. The app remembers the sheet details and keeps no local activity history. If a save is uncertain, check the sheet before retrying.

**OneAdvanced** uses a separate Chromium browser profile. Choose Activity → Details → Review → Log. Select only sessions you attended, enter the actual learning impact and check the times and total. You can edit semester presets. For completed eligible training, open **Add Hours** yourself and request a fill into a fresh form. Review and submit or cancel each draft in OneAdvanced. The progress bar counts drafts filled. If anything is uncertain, check Timelog before retrying.

## Run on Windows

From the project folder in PowerShell, with the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe main.py
```

For a fresh checkout with Python installed, run these commands first:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For OneAdvanced autofill and the local Chromium test fixture, also install Playwright’s browser:

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

## Local data and privacy

Settings, notes, shortcuts, workspaces, presets and the chosen projects folder live in `%LOCALAPPDATA%\DigitalAssistant\settings.json`. This file is plain text. Run one copy of the app at a time. Close it and back up settings before upgrading. Keep local settings, backups, browser profiles and credentials out of Git and shared copies.

Calendar tokens are encrypted for your Windows account. The downloaded client JSON is a separate file. **Disconnect** removes the saved Calendar sign-in on this PC. Google account permissions can be revoked separately.

## Tests and project notes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use temporary settings and Git repositories, simulated Google responses and a local Chromium form. Check real Windows launches, browser behaviour and account connections separately. Never send test records to a live sheet or training portal.

See [requirements](docs/REQUIREMENTS.md), [architecture](docs/ARCHITECTURE.md), [known issues](docs/KNOWN_ISSUES.md), [release history](docs/CHANGELOG.md) and the [roadmap](docs/ROADMAP.md).
