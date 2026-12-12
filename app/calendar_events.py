"""Event defaults and Google Calendar payloads, independent of Qt and HTTP."""
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import json
from zoneinfo import ZoneInfo

ZONE = 'Europe/London'
REPEATS = ('None', 'Daily', 'Weekly', 'Monthly', 'Yearly')
REMINDERS = {'Calendar default': None, 'No reminder': -1, 'At start': 0,
             '10 minutes before': 10, '30 minutes before': 30,
             '1 hour before': 60, '1 day before': 1440}


def preset(title='', all_day=False, start='', end='', days=1, repeat='None'):
    return dict(title=title, all_day=all_day, start=start, end=end, days=days,
                repeat=repeat, reminder='Calendar default')


PRESETS = {
    'Standard': preset(),
    'Birthday': preset(all_day=True, repeat='Yearly'),
    'Full day off': preset('Day off', True),
    'Half day off – AM': preset('Morning off', start='09:00', end='13:00'),
    'Half day off – PM': preset('Afternoon off', start='13:00', end='17:00'),
    'Holiday': preset('Holiday', True, days=2),
    'Appointment': preset('Appointment'),
    'University deadline': preset(all_day=True),
    'Social event': preset(),
}


def defaults(saved, name):
    base = PRESETS[name]
    value = saved.get(name) if isinstance(saved, dict) else None
    if not isinstance(value, dict) or value.keys() != base.keys():
        return base.copy()
    if any(type(value[k]) is not type(v) for k, v in base.items()):
        return base.copy()
    if (value['repeat'] not in REPEATS or value['reminder'] not in REMINDERS
            or not 1 <= value['days'] <= 366):
        return base.copy()
    if value['start'] or value['end']:
        try:
            for key in ('start', 'end'):
                datetime.strptime(value[key], '%H:%M')
        except ValueError:
            return base.copy()
    return value.copy()


def london(day, clock):
    wall = datetime.combine(day, clock)
    zone = ZoneInfo(ZONE)
    local = wall.replace(tzinfo=zone)
    if local.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) != wall:
        raise ValueError('This UK time is skipped when the clocks go forward. Choose another time.')
    if local.utcoffset() != local.replace(fold=1).utcoffset():
        raise ValueError('This UK time occurs twice when the clocks go back. Choose another time.')
    return local


def build_event(title, first, last, start=None, end=None, repeat='None',
                reminder='Calendar default', location='', description=''):
    title = title.strip()
    if not title:
        raise ValueError('Enter an event name.')
    if last < first:
        raise ValueError('The last date cannot be before the first.')
    if repeat not in REPEATS or reminder not in REMINDERS:
        raise ValueError('Choose a valid repeat and reminder.')
    body = {'summary': title}
    if start is None and end is None:
        if last == date.max:
            raise ValueError('Choose an earlier end date.')
        body['start'] = {'date': first.isoformat()}
        body['end'] = {'date': (last + timedelta(days=1)).isoformat()}
    else:
        if not isinstance(start, time) or not isinstance(end, time):
            raise ValueError('Choose both times.')
        a, b = london(first, start), london(last, end)
        if b <= a:
            raise ValueError('End must follow start. For overnight events change the end date.')
        body['start'] = {'dateTime': a.isoformat(), 'timeZone': ZONE}
        body['end'] = {'dateTime': b.isoformat(), 'timeZone': ZONE}
    if repeat != 'None':
        body['recurrence'] = ['RRULE:FREQ=' + repeat.upper()]
    for key, value in [('location', location), ('description', description)]:
        if value.strip():
            body[key] = value.strip()
    minutes = REMINDERS[reminder]
    if minutes is not None:
        overrides = [] if minutes < 0 else [{'method': 'popup', 'minutes': minutes}]
        body['reminders'] = {'useDefault': False, 'overrides': overrides}

    # Repeat attempts, even after restarting, address the same Google event.
    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()

    body['id'] = digest([title.casefold(), body['start']])
    body['extendedProperties'] = {'private': {'assistantDigest': digest(body)}}
    return body
