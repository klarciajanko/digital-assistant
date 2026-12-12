from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from unittest.mock import Mock

import pytest
from app.agenda import entry
from app.reminders import DEFAULTS, due_events, notification_text, preferences
from app.storage import Store

UK = ZoneInfo('Europe/London')
NOW = datetime(2026, 12, 12, 8, 50, tzinfo=UK)
ON = dict(DEFAULTS, enabled=True)


def meeting(start, ident='example'):
    return entry(dict(id=ident, summary='Private session', start={'dateTime': start.isoformat()},
                      end={'dateTime': (start + timedelta(hours=1)).isoformat()}))


def test_privacy_and_simultaneous_events():
    events = [meeting(NOW + timedelta(minutes=10), i) for i in ('one', 'two')]
    assert not due_events(events, NOW, DEFAULTS, {})
    due = due_events(events, NOW, ON, {})
    assert len(due) == 2
    assert not due_events(events, NOW, ON, due)
    assert 'Private' not in notification_text(events[:1], False)
    assert 'Private' in notification_text(events[:1], True)
    assert '2 calendar reminders' in notification_text(events, True)


@pytest.mark.parametrize('offset, expected', [(-1, False), (0, True), (299, True), (300, False), (601, False)])
def test_missed_window(offset, expected):
    event = meeting(NOW + timedelta(minutes=10))
    assert bool(due_events([event], NOW + timedelta(seconds=offset), ON, {})) == expected


def test_at_start_and_rescheduled_instance():
    event = meeting(NOW)
    prefs = dict(ON, minutes=[0])
    due = due_events([event], NOW, prefs, {})
    assert due and not due_events([event], NOW + timedelta(minutes=1), prefs, {})
    moved = NOW + timedelta(hours=1)
    assert due_events([meeting(moved)], moved, prefs, due)


@pytest.mark.parametrize('day,offset', [('2026-03-29', '+01:00'), ('2026-10-25', '+00:00')])
def test_elapsed_lead_across_uk_clock_change(day, offset):
    event = meeting(datetime.fromisoformat(day + 'T02:15:00' + offset))
    now = datetime.fromtimestamp(event.starts_at.timestamp() - 3600, UK)
    assert due_events([event], now, dict(ON, minutes=[60]), {})


def test_multiple_alerts_for_same_event():
    start = NOW + timedelta(minutes=5)
    event = meeting(start)
    prefs = dict(ON, minutes=[0, 5])
    first = due_events([event], NOW, prefs, {})
    assert len(first) == 1
    assert not due_events([event], NOW + timedelta(seconds=15), prefs, first)
    second = due_events([event], start, prefs, first)
    assert len(second) == 1 and first.keys().isdisjoint(second)
    assert not due_events([event], start, prefs, {**first, **second})


def test_upgrade_keeps_previously_sent_alert():
    from hashlib import sha256
    event = meeting(NOW + timedelta(minutes=30))
    prefs = preferences(dict(ON, minutes=30))
    assert prefs['minutes'] == [30]
    prefs['minutes'] = [0, 30]
    legacy_key = sha256(f'{event.event_id}|{event.starts_at.timestamp()}'.encode()).hexdigest()
    assert not due_events([event], NOW, prefs, {legacy_key})
    assert due_events([event], event.starts_at, prefs, {legacy_key})


def test_all_day_only_first_day():
    event = entry(dict(id='holiday', start={'date':'2026-12-12'}, end={'date':'2026-12-16'}))
    start = NOW.replace(hour=9, minute=0)
    assert due_events([event], start, ON, {})
    assert not due_events([event], start + timedelta(days=1), ON, {})
    assert not due_events([event], start, dict(ON, all_day=False), {})
    assert due_events([event], NOW, dict(ON, clock='08:50'), {})


@pytest.mark.parametrize('day,actual', [('2026-03-29', '02:30:00+01:00'),
                                        ('2026-10-25', '01:30:00+01:00')])
def test_all_day_clock_change(day, actual):
    event = entry(dict(id='birthday', start={'date':day}, end={'date':day[:8]+'30'}))
    prefs = dict(ON, clock='01:30')
    now = datetime.fromisoformat(day + 'T' + actual).astimezone(UK)
    due = due_events([event], now, prefs, {})
    assert due
    assert not due_events([event], datetime.fromtimestamp(now.timestamp()+3600, UK), prefs, due)


@pytest.mark.parametrize('bad', [None, [], {'enabled': 'yes'}, {'enabled': 1},
                                  dict(ON, minutes=13), dict(ON, clock='25:00')])
def test_invalid_settings_fail_closed(bad):
    assert preferences(bad) == DEFAULTS


def test_backup_and_rollback(tmp_path, monkeypatch):
    store = Store(tmp_path/'settings.json')
    store.save()
    before = store.path.read_bytes()
    store.set_reminders(ON)
    assert (tmp_path/'settings.before-reminders.json').read_bytes() == before
    assert Store(store.path).data['desktop_reminders'] == ON
    monkeypatch.setattr(store, 'save', Mock(side_effect=PermissionError()))
    with pytest.raises(PermissionError):
        store.set_reminders(DEFAULTS)
    assert store.data['desktop_reminders'] == ON
