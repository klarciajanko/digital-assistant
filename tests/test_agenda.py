import json
from datetime import date
from unittest.mock import Mock
import pytest
import requests

from app.agenda import entry, event_link, fetch_agenda
from app.calendar_service import CalendarError
from app.storage import Store

LINK = 'https://www.google.com/calendar/event?eid=example'


def test_pagination_uk_window_and_recurrences(monkeypatch):
    def instance(day):
        return dict(summary='Class', start={'date': day}, end={'date': day[:8] + '31'})
    pages = [
        {'items': [instance('2026-03-28'), dict(status='cancelled')], 'nextPageToken': 'next'},
        {'items': [instance('2026-03-30')]},
    ]
    get = Mock(side_effect=[Mock(status_code=200, json=Mock(return_value=p)) for p in pages])
    monkeypatch.setattr(requests, 'get', get)
    result = fetch_agenda(date(2026, 3, 28), {})
    assert [e.first.day for e in result] == [28, 30]
    assert result[0].last == date(2026, 3, 30)
    params = get.call_args_list[0].kwargs['params']
    assert params['timeMin'] == '2026-03-28T00:00:00+00:00'
    assert params['timeMax'] == '2026-04-05T00:00:00+01:00'
    assert params['singleEvents'] == 'true' and params['orderBy'] == 'startTime'
    assert get.call_args.kwargs['params']['pageToken'] == 'next'
    assert 'description' not in params['fields']


def test_midnight_and_local_conversion():
    item = dict(start={'dateTime': '2026-06-02T21:30:00Z'}, end={'dateTime': '2026-06-02T23:00:00Z'})
    event = entry(item)
    assert event.first == event.last == date(2026, 6, 2)
    assert '22:30' in event.timing and '00:00' in event.timing
    assert event.title == 'Untitled event'
    item['end']['dateTime'] = '2026-06-03T01:00:00Z'
    assert entry(item).last == date(2026, 6, 3)


@pytest.mark.parametrize('value', ['javascript:example', 'https://www.google.com/url?q=other',
    'https://calendar.google.com@invalid.test/calendar/event', 'https://invalid.test/calendar/event',
    'http://www.google.com/calendar/event', None, 'https://www.google.com/calendar/event?x=\n'])
def test_reject_untrusted_links(value):
    assert not event_link(value)
    assert event_link(LINK) == LINK


@pytest.mark.parametrize('status', [401, 403, 503])
def test_failed_response_is_not_empty(monkeypatch, status):
    monkeypatch.setattr(requests, 'get', Mock(return_value=Mock(status_code=status)))
    with pytest.raises(CalendarError):
        fetch_agenda(date(2026, 7, 1), {})


def test_agenda_opt_in_and_backup(tmp_path):
    path = tmp_path/'settings.json'
    original = Store(path).data
    del original['home_sections']['agenda']
    original['home_sections']['notes'] = False
    path.write_text(json.dumps(original))
    store = Store(path)
    assert not store.data['home_sections']['agenda']
    store.set_home_section('agenda', True)
    assert json.loads((tmp_path/'settings.before-agenda.json').read_text()) == original
    assert Store(path).data['home_sections'] == dict(original['home_sections'], agenda=True)
