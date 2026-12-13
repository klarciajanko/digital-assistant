import json
import sys
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest
import requests
from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow, WSGITimeoutError
from oauthlib.oauth2 import AccessDeniedError

from app.calendar_service import CalendarService, CalendarError, EVENTS, SCOPE, WRITE_SCOPE


def dummy():
    expiry = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=1)
    return Credentials('dummy-access', refresh_token='dummy-refresh', client_id='dummy-id',
                       client_secret='dummy-secret', token_uri='https://oauth2.googleapis.com/token',
                       scopes=[SCOPE], expiry=expiry)


@pytest.fixture
def service(tmp_path, monkeypatch):
    result = CalendarService(tmp_path)
    result.client.write_text(json.dumps({'installed': {'client_id': 'dummy-id',
                                                      'client_secret': 'dummy-secret'}}))
    monkeypatch.setattr(requests.Session, 'request', Mock(side_effect=AssertionError('Unexpected network')))
    monkeypatch.setattr(InstalledAppFlow, 'run_local_server', Mock(return_value=dummy()))
    monkeypatch.setattr(requests, 'get', Mock(return_value=Mock(status_code=200, json=lambda: {'items': [{}]})))
    return result


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows DPAPI')
def test_connect_read_restart_disconnect(service):
    assert 'found: 1.' in service.check(connect=True)
    assert InstalledAppFlow.run_local_server.call_args.kwargs['host'] == '127.0.0.1'
    assert b'dummy' not in service.tokens.path.read_bytes()
    assert service.tokens.load()['scopes'] == [SCOPE]
    restarted = CalendarService(service.client.parent)
    restarted.check()
    InstalledAppFlow.run_local_server.assert_called_once()
    args, kwargs = requests.get.call_args
    assert args == (EVENTS,)
    assert kwargs['params']['fields'] == 'items(start),nextPageToken'
    assert kwargs['headers']['Authorization'] == 'Bearer dummy-access'
    restarted.disconnect()
    assert service.client.exists() and not service.tokens.path.exists()


@pytest.mark.parametrize('error, message', [(AccessDeniedError(), 'declined'),
                                            (WSGITimeoutError(), 'timed out')])
def test_cancelled(service, error, message):
    InstalledAppFlow.run_local_server.side_effect = error
    with pytest.raises(CalendarError, match=message):
        service.check(connect=True)
    requests.get.assert_not_called()
    assert not service.tokens.path.exists()


def test_explicit_upgrade(service):
    service.tokens = Mock()
    with pytest.raises(CalendarError, match='Permission incomplete'):
        service.check(connect=True, write=True)
    service.tokens.save.assert_not_called()
    credential = Credentials('fake', refresh_token='refresh', client_id='id',
                             client_secret='secret', scopes=[WRITE_SCOPE], expiry=dummy().expiry)
    InstalledAppFlow.run_local_server.return_value = credential
    assert 'creation enabled' in service.check(connect=True, write=True)
    service.tokens.save.assert_called_once_with(credential)


def test_missing_and_wrong_client(service):
    service.client.unlink()
    for value in (None, json.dumps({'type': 'service_account'}), 'bad json'):
        if value:
            service.client.write_text(value)
        with pytest.raises(CalendarError, match='Desktop app'):
            service.check(connect=True)
    InstalledAppFlow.run_local_server.assert_not_called()


def test_refresh_and_revocation(service, monkeypatch):
    info = json.loads(dummy().to_json())
    info['expiry'] = '2000-01-01T00:00:00Z'
    service.tokens = Mock()
    service.tokens.load.return_value = info

    def renew(credentials, request):
        credentials.token = 'renewed'

    monkeypatch.setattr(Credentials, 'refresh', renew)
    service.check()
    assert service.tokens.save.call_args.args[0].token == 'renewed'
    assert requests.get.call_args.kwargs['headers']['Authorization'] == 'Bearer renewed'
    monkeypatch.setattr(Credentials, 'refresh', Mock(side_effect=RefreshError('dummy-secret')))
    with pytest.raises(CalendarError, match='Reconnect') as error:
        service.check()
    assert 'dummy-secret' not in str(error.value)


@pytest.mark.parametrize('status, message', [(401, 'expired'), (403, 'API'), (503, 'unavailable'),
                                             (None, 'internet')])
def test_read_failures(service, status, message):
    service.tokens = Mock()
    service.tokens.load.return_value = json.loads(dummy().to_json())
    if status:
        requests.get.return_value.status_code = status
    else:
        requests.get.side_effect = requests.Timeout()
    with pytest.raises(CalendarError, match=message):
        service.check()
