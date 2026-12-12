"""Desktop reminder policy. Google Calendar's own reminder settings are independent."""
from datetime import datetime, time
from hashlib import sha256
from zoneinfo import ZoneInfo

from .calendar_events import ZONE


LEADS = {'At start': 0, '5 minutes before': 5, '10 minutes before': 10,
         '15 minutes before': 15, '30 minutes before': 30, '1 hour before': 60,
         '1 day before': 1440}
DEFAULTS = dict(enabled=False, minutes=[10], all_day=True, clock='09:00', titles=False)


def preferences(value):
    if not isinstance(value, dict):
        return DEFAULTS.copy()
    result = {**DEFAULTS, **value}
    if type(result['minutes']) is int:
        # Existing history used a single occurrence key for this user's saved timing.
        result['legacy_minutes'] = result['minutes']
        result['minutes'] = [result['minutes']]
    if any(type(result[k]) is not type(v) for k, v in DEFAULTS.items()):
        return DEFAULTS.copy()
    try:
        clock = time.fromisoformat(result['clock'])
        if (clock.strftime('%H:%M') != result['clock']
                or any(type(m) is not int or m not in LEADS.values() for m in result['minutes'])):
            return DEFAULTS.copy()
        result['minutes'] = sorted(set(result['minutes']))
    except ValueError:
        return DEFAULTS.copy()
    return result


def due_events(entries, now, prefs, sent):
    """Return each due event and timing once, using elapsed seconds across DST."""
    due = {}
    if not prefs['enabled']:
        return due
    for event in entries:
        start = event.starts_at
        if not event.event_id:
            continue
        if start is None:
            if not prefs['all_day']:
                continue
            clock = time.fromisoformat(prefs['clock'])
            target = datetime.combine(event.first, clock, ZoneInfo(ZONE)).timestamp()
            identity = event.first.isoformat()
            windows = [(target, 300, identity)]
        else:
            identity = str(start.timestamp())
            windows = [(start.timestamp() - minutes * 60, 300 if minutes else 60,
                        identity if minutes == prefs.get('legacy_minutes') else f'{identity}|{minutes}')
                       for minutes in prefs['minutes']]
        for target, grace, occurrence in windows:
            if 0 <= now.timestamp() - target < grace:
                key = sha256(f'{event.event_id}|{occurrence}'.encode()).hexdigest()
                if key not in sent:
                    due[key] = event
    return due


def notification_text(events, titles):
    if len(events) > 1:
        return f'{len(events)} calendar reminders. Open Digital Assistant to review them.'
    event = events[0]
    name = event.title[:75] if titles else 'Calendar event'
    when = event.starts_at.strftime('%a %d %b at %H:%M %Z') if event.starts_at else 'All day today'
    return f'{name} · {when}'
