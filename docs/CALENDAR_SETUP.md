# Google Calendar setup and use · V0.6.5

Already connected? Go to [event creation](#v063--enable-event-creation) or the [agenda](#v064--agenda). Steps 1–4 cover the initial read-only setup.

Calendar is optional. Use your personal Google account. Keep the downloaded JSON, sign-in links and tokens private. The Sheets service account is separate.

## 1. Enable the API

In [Google Cloud Console](https://console.cloud.google.com/), use the project selector to create a project such as **Digital Assistant Calendar**. Select it, open the [Google Calendar API](https://console.cloud.google.com/apis/library/calendar-json.googleapis.com) and click **Enable**. Check that the project name is correct and the API is enabled.

## 2. Configure consent

1. Open [Google Auth Platform](https://console.cloud.google.com/auth/branding). If prompted, choose **Get started**. Set the app name to **Digital Assistant** and use your personal email for support and contact details.
2. Choose **External** for a personal account. Review the terms and finish creating the configuration.
3. Under **Audience**, keep the app in **Testing**. In **Test users**, add your own Google account and save.
4. Under **Data Access → Add or remove scopes**, select and save only `https://www.googleapis.com/auth/calendar.events.owned.readonly`. This allows reading events on calendars you own. The app only queries your primary calendar.

See Google's [consent guide](https://developers.google.com/workspace/guides/configure-oauth-consent) and [event list permissions](https://developers.google.com/workspace/calendar/api/v3/reference/events/list).

## 3. Create the desktop client

Under **Clients → Create client**, choose **Desktop app**, name it **Digital Assistant Windows** and click **Create**. Download the JSON while it is offered. See Google's [desktop setup](https://developers.google.com/workspace/calendar/api/quickstart/python).

Open the destination folder in PowerShell.

```powershell
$folder = Join-Path $env:LOCALAPPDATA 'DigitalAssistant\credentials'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
Invoke-Item -LiteralPath $folder
```

Move the downloaded file here and rename it **calendar-client.json**. Enable file name extensions in Explorer to avoid a double .json extension. Leave google-sheets.json untouched. Check the following returns True.

```powershell
Test-Path -LiteralPath (Join-Path $folder 'calendar-client.json')
```

## 4. Verify access

```powershell
Set-Location C:\Personal-projects\digital-assistant
.\.venv\Scripts\python.exe main.py
```

1. Choose **Settings → Google Calendar → Connect read-only**. Select your personal test account in the browser. Check the app name and requested read permission before consenting. Decline if unexpected. Closing the tab without responding leaves the app waiting for up to two minutes.
2. Expect a count of current or upcoming events. Zero is valid. The request reads up to five start times. A plus sign indicates another page. No event details are saved.
3. Restart and click **Check access** to verify the saved sign-in. Access tokens renew on demand. With an External app in Testing, Google [expires refresh tokens after seven days](https://developers.google.com/identity/protocols/oauth2#expiration). Use **Reconnect read-only** for read access, or **Enable event creation** if you also need to save events.
4. **Disconnect** deletes calendar-token.dpapi on this PC. To withdraw consent at Google, separately review [Google Account connections](https://myaccount.google.com/connections). The desktop client file remains available for reconnection.

If access is denied, check the selected Cloud project, API status and test account. For network errors retry **Check access** once online. To switch accounts, disconnect first. The app requests no profile or email permission, so confirm your identity in the browser.

## V0.6.3 — Enable event creation

Existing read-only connections keep working. To create events, keep your desktop client and use the same personal account.

1. In [Google Auth Platform → Data Access](https://console.cloud.google.com/auth/scopes), select your Calendar project. Under **Add or remove scopes**, keep the read-only scope and add `https://www.googleapis.com/auth/calendar.events.owned`. Update and save. This [permission](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert) allows reading, creating, changing and deleting events on calendars you own. Digital Assistant only uses the primary calendar and has no edit or delete action.
2. Restart the updated app. Choose **Settings → Google Calendar → Enable event creation**. Review the account and permissions before consenting. Expect **Event creation enabled** after a successful connection. Use this button again to renew write access if consent expires. The read-only button requests read access instead.
3. Open **Tools → New event**. Use the star to add it to Home if needed. Existing pins are preserved. Choose **Settings → Edit event presets** to change a preset. Saving a default stores its title, schedule, repeat and reminder locally. Keep sensitive details out of preset names.
4. Choose a preset, enter a name and click **Continue**. Check both dates. All-day end dates are inclusive. Timed events use UK local time. Choose the following end date for overnight events. The app rejects ambiguous and skipped clock-change times. Use **Repeat, reminder, location or description…** for optional details. Repeats continue until cancelled.
5. Click **Review event**. **Back** keeps your entries. **Cancel** discards the draft. Only **Save to Google Calendar** requests creation. Use an event you genuinely want and check it in Google Calendar.

If a save is uncertain, check Google Calendar first. Retry with unchanged details. A stable ID derived from the title and start prevents repeated submissions through this app, including after a restart. A changed title or start produces a new ID. Events created elsewhere are not matched. If a matching event has been changed or deleted, review it in Google Calendar. The app never overwrites a matching event.

## V0.6.4 — Agenda

Both existing connection modes can read your primary calendar. No extra scope is required. The sidebar Calendar page is separate from the existing Calendar website shortcut.

1. Open Calendar. Compare Today and Coming up with Google Calendar, including an all-day or repeating event if available. Ongoing events appear on the selected day. An overnight event ending exactly at midnight belongs to the previous day.
2. Use the date picker to navigate. **Today** returns to the current UK day. **Open** launches the event page in your default browser when Google supplies a recognised link.
3. On a future date, try **New event** and check that date in the timing step. Cancel to discard the draft. Confirmed saves clear cached lists and refresh the visible agenda.
4. Optionally enable **Settings → Homepage → Your day**. Home shows up to two entries from today and two from the following week. **View calendar** opens the full agenda for today. Turn off the preference to hide event titles on Home.
5. After a successful load, try **Refresh** while offline. Expect the last known schedule with a warning and timestamp. Reconnect and refresh again.

Opening the page or displaying the enabled Home widget requests events when connected, including on app startup with the widget enabled. The app reuses recent results for five minutes, then marks them as last known. Refresh requests a new copy. The current day rolls over at UK midnight. Visible agenda panels automatically refresh stale data, even if reminders are off. Enabling reminders also checks today while other pages are open. Only the current Home and selected date windows are cached in memory. Closing the app or disconnecting clears them. No agenda entries are written to settings.

## V0.6.5 — Desktop reminders

1. Go to **Settings → Desktop reminders → Test notification**. This requests a generic Windows banner and shows a status message in the app. It needs no Calendar connection and creates no event. Windows may suppress a banner. Check **Windows Settings → System → Notifications** and Do not disturb if it does not appear.
2. Tick **Remind me while Digital Assistant is open**. Both existing Calendar connection modes support this. No extra Google permission is required.
3. Tick each time you want for timed events. For two alerts, select **5 minutes before** and **At start**. Clear any other ticks. Leaving every timing unticked skips timed events. All-day events have a separate UK time on the first day. The defaults are ten minutes before and 09:00. Event titles stay private unless you enable them. Windows may keep notifications in its history.
4. Click **Save reminders**. Confirm that the panel says reminders are on. To switch them off, untick the first box and save again. Closing the app stops all checks. Minimising it keeps them running.

These settings apply to primary Calendar events independently of Google’s per-event reminders. Both systems can alert you. Use **No reminder** in the event editor to disable Google’s reminder for a new event. That choice does not mute the app’s desktop reminder.

While enabled, the app checks the current schedule about every five minutes across pages. It checks due times every 15 seconds. A late pre-alert can be delivered within five minutes of its due time if the event has not started. At-start alerts allow up to one minute. Older missed alerts are skipped. Reminders pause when the schedule is stale or a refresh fails. The next automatic check retries. Simultaneous alerts are grouped.

The app uses a temporary Windows notification icon and the status line. It cannot confirm that Windows displayed a banner. Use an existing upcoming event to verify delivery while minimised. Check that reopening the app during the same reminder window does not repeat the alert.

To suppress repeats, `sent-reminders.json` beside settings holds hashes derived from event IDs and start times, with the day of the alert. No titles or descriptions are saved there. The next successful scheduling check removes records older than yesterday. The first save of reminder preferences backs up existing settings to `settings.before-reminders.json`.

## Implementation

`app/calendar_ui.py` runs sign-in and reads on a worker thread. `app/calendar_service.py` uses the [desktop OAuth flow](https://developers.google.com/identity/protocols/oauth2/native-app) with a temporary loopback listener and PKCE, which ties the sign-in response to the app that started it. Windows DPAPI encrypts saved credentials for the current Windows user. Other software running as that user may also decrypt them. The downloaded client JSON remains a separate file. No credentials are stored in preferences.
