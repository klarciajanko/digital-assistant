"""A primary-calendar window of one UK day and the seven days after it."""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from .calendar_events import ZONE
from .calendar_service import CalendarError, EVENTS

DAYS = 8


def now_uk():
    return datetime.now(ZoneInfo(ZONE))


def event_link(value):
    """Only accept Google Calendar event pages, never arbitrary feed URLs."""
    if not isinstance(value, str) or any(c.isspace() or c in '\\\x00' for c in value):
        return ''
    try:
        url = urlsplit(value)
    except ValueError:
        return ''
    if url.scheme != 'https' or url.netloc not in ('calendar.google.com', 'www.google.com'):
        return ''
    if url.path != '/calendar/event' and not url.path.startswith('/calendar/event/'):
        return ''
    return value


@dataclass(frozen=True)
class Entry:
    title: str
    first: date
    last: date
    timing: str
    link: str
    event_id: str = ''
    starts_at: datetime | None = None


def entry(item):
    start, end = item['start'], item['end']
    starts_at = None
    if 'date' in start:
        first = date.fromisoformat(start['date'])
        last = date.fromisoformat(end['date']) - timedelta(days=1)
        timing = 'All day'
        if first != last:
            timing += f' · {first:%d %b} – {last:%d %b}'
    else:
        def local(point):
            value = datetime.fromisoformat(point['dateTime'].replace('Z', '+00:00'))
            if value.tzinfo is None:
                value = value.replace(tzinfo=ZoneInfo(point.get('timeZone', ZONE)))
            return value.astimezone(ZoneInfo(ZONE))

        a, b = local(start), local(end)
        starts_at = a
        first = a.date()
        last = (b - timedelta(microseconds=1)).date() if b.time() == time.min else b.date()
        last = max(first, last)
        if a.date() == b.date():
            timing = f'{a:%H:%M} – {b:%H:%M}'
        else:
            timing = f'{a:%d %b %H:%M} – {b:%d %b %H:%M}'
    title = ' '.join((item.get('summary') or '').split()) or 'Untitled event'
    return Entry(title, first, last, timing, event_link(item.get('htmlLink')),
                 item.get('id', ''), starts_at)


def fetch_agenda(day, headers):
    import requests

    def midnight(value):
        return datetime.combine(value, time.min, ZoneInfo(ZONE)).isoformat()

    until = day + timedelta(days=DAYS)
    params = dict(timeMin=midnight(day), timeMax=midnight(until), timeZone=ZONE,
                  singleEvents='true', orderBy='startTime', maxResults=100,
                  fields='nextPageToken,items(id,summary,start,end,status,htmlLink)')
    entries = []
    for _ in range(10):
        try:
            response = requests.get(EVENTS, headers=headers, params=params.copy(),
                                    timeout=15, allow_redirects=False)
        except requests.RequestException:
            raise CalendarError('Cannot reach Google. Check your connection and refresh.') from None
        if response.status_code in (401, 403):
            raise CalendarError('Access refused. Check your Calendar connection in Settings.')
        if response.status_code != 200:
            raise CalendarError('Google Calendar is unavailable. Try refreshing later.')
        result = response.json()
        for item in result.get('items', []):
            if item.get('status') == 'cancelled':
                continue
            event = entry(item)
            if event.last >= day and event.first < until:
                entries.append(event)
        if not result.get('nextPageToken'):
            return entries
        params['pageToken'] = result['nextPageToken']
    raise CalendarError('Too many events for this view. Open Google Calendar to see the full list.')
