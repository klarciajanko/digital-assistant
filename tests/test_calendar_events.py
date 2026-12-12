from datetime import date, time
from unittest.mock import Mock
import pytest
import requests

from app.calendar_events import build_event, defaults, PRESETS
from app.calendar_service import CalendarService, CalendarError, WRITE_SCOPE, SCOPE
from app.storage import Store

DAY = date(2026, 12, 31)


def test_holiday_and_repeating_birthday():
    holiday = build_event('Holiday', DAY, date(2027, 1, 2))
    assert holiday['end'] == {'date': '2027-01-03'}
    birthday = build_event('Birthday', DAY, DAY, repeat='Yearly')
    assert birthday['recurrence'] == ['RRULE:FREQ=YEARLY']
    assert birthday['end'] == {'date': '2027-01-01'}


def test_midnight_dst_and_options():
    event = build_event(' Appointment ', date(2026, 3, 28), date(2026, 3, 29),
                        time(23), time(3), 'Weekly', '10 minutes before', ' Room ', 'Notes')
    assert event['start']['dateTime'].endswith('+00:00')
    assert event['end']['dateTime'].endswith('+01:00')
    assert event['end']['timeZone'] == 'Europe/London'
    assert event['location'] == 'Room' and event['description'] == 'Notes'
    assert event['reminders']['overrides'] == [{'method': 'popup', 'minutes': 10}]


@pytest.mark.parametrize('day', [date(2026, 3, 29), date(2026, 10, 25)])
def test_clock_change(day):
    with pytest.raises(ValueError, match='UK time'):
        build_event('Test', day, day, time(1, 30), time(4))


@pytest.mark.parametrize('args', [(' ', DAY, DAY), ('Test', DAY, DAY, time(13), time(13)),
                                  ('Test', DAY, date(2026, 12, 1))])
def test_invalid(args):
    with pytest.raises(ValueError):
        build_event(*args)


def test_preset_persistence(tmp_path):
    store = Store(tmp_path/'settings.json')
    store.data['pinned_tools'] = ['notes']
    store.save()
    original = store.path.read_bytes()
    edited = dict(PRESETS['Standard'], start='11:00', end='12:00')
    store.save_event_preset('Standard', edited)
    assert (tmp_path/'settings.before-calendar-presets.json').read_bytes() == original
    data = Store(store.path).data
    assert data['pinned_tools'] == ['notes']
    assert defaults(data['event_presets'], 'Standard') == edited
    assert defaults({'Standard': dict(edited, start='bad')}, 'Standard') == PRESETS['Standard']


@pytest.fixture
def api(tmp_path, monkeypatch):
    service = CalendarService(tmp_path)
    service.tokens = Mock()
    service.tokens.load.return_value = dict(token='fake', refresh_token='fake', client_id='fake',
        client_secret='fake', expiry='2099-01-01T00:00:00Z', scopes=[WRITE_SCOPE])
    monkeypatch.setattr(requests.Session, 'request', Mock(side_effect=AssertionError('Unexpected HTTP')))
    monkeypatch.setattr(requests, 'get', Mock(return_value=Mock(status_code=404)))
    monkeypatch.setattr(requests, 'post', Mock())
    return service


def response(event):
    return Mock(status_code=200, json=lambda: dict(event, status='confirmed'))


def test_read_only_blocks_insert(api):
    api.tokens.load.return_value['scopes'] = [SCOPE]
    with pytest.raises(CalendarError, match='Enable event creation'):
        api.create(build_event('A', DAY, DAY))
    requests.post.assert_not_called()
    requests.get.assert_not_called()


def test_create_and_repeat(api):
    event = build_event('A', DAY, DAY)
    requests.post.return_value = response(event)
    assert 'created' in api.create(event)
    requests.get.return_value = response(event)
    assert 'Already' in api.create(build_event('A', DAY, DAY))
    with pytest.raises(CalendarError, match='already exist'):
        api.create(build_event('A', DAY, DAY, location='Changed'))
    requests.post.assert_called_once()


@pytest.mark.parametrize('failure', [requests.Timeout(), Mock(status_code=409), Mock(status_code=503)])
def test_reconcile_after_failure(api, failure):
    event = build_event('A', DAY, DAY)
    requests.post.side_effect = [failure]
    requests.get.side_effect = [Mock(status_code=404), response(event)]
    assert 'confirmed' in api.create(event)
    requests.post.assert_called_once()


def test_unknown_result(api):
    requests.post.side_effect = requests.Timeout()
    with pytest.raises(CalendarError, match='unconfirmed'):
        api.create(build_event('A', DAY, DAY))
    requests.post.assert_called_once()
