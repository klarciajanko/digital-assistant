"""Optional, user-initiated access to the primary Google calendar."""
import ctypes
from datetime import datetime, timezone
import json
from tempfile import NamedTemporaryFile
from pathlib import Path

SCOPE = 'https://www.googleapis.com/auth/calendar.events.owned.readonly'
WRITE_SCOPE = 'https://www.googleapis.com/auth/calendar.events.owned'
EVENTS = 'https://www.googleapis.com/calendar/v3/calendars/primary/events'


class CalendarError(Exception):
    """A safe message for display, without OAuth or API response details."""


class _Blob(ctypes.Structure):
    _fields_ = [('size', ctypes.c_uint32), ('data', ctypes.c_void_p)]


def _dpapi(data, *, decrypt=False):
    """Windows Data Protection API, current user only, no interactive prompts."""
    buffer = ctypes.create_string_buffer(data)
    source = _Blob(len(data), ctypes.addressof(buffer))
    result = _Blob()
    crypt = ctypes.windll.crypt32
    operation = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    if not operation(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(result)):
        raise ctypes.WinError()
    try:
        return ctypes.string_at(result.data, result.size)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(result.data))


class TokenStore:
    def __init__(self, path):
        self.path = path

    def load(self):
        return json.loads(_dpapi(self.path.read_bytes(), decrypt=True))

    def save(self, credentials):
        encrypted = _dpapi(credentials.to_json().encode())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self.path.parent, delete=False) as file:
            temp = Path(file.name)
        try:
            temp.write_bytes(encrypted)
            temp.replace(self.path)
        finally:
            temp.unlink(missing_ok=True)


class CalendarService:
    def __init__(self, directory):
        self.client = directory / 'calendar-client.json'
        self.tokens = TokenStore(directory / 'calendar-token.dpapi')

    def disconnect(self):
        self.tokens.path.unlink(missing_ok=True)
        return 'Disconnected on this PC. Google account permissions are unchanged.'

    def _authorise(self, scope):
        from google_auth_oauthlib.flow import InstalledAppFlow, WSGITimeoutError
        from oauthlib.oauth2 import AccessDeniedError

        try:
            config = json.loads(self.client.read_text(encoding='utf-8'))['installed']
            client = {key: config[key] for key in ('client_id', 'client_secret')}
            if not all(isinstance(v, str) and v.strip() for v in client.values()):
                raise ValueError
        except (OSError, ValueError, KeyError, TypeError):
            raise CalendarError(f'Save a Google Desktop app OAuth JSON file as {self.client}.') from None

        # Only use Google's endpoints, regardless of URLs in the downloaded file.
        client.update(auth_uri='https://accounts.google.com/o/oauth2/v2/auth',
                      token_uri='https://oauth2.googleapis.com/token')
        flow = InstalledAppFlow.from_client_config(
            {'installed': client}, [scope], autogenerate_code_verifier=True)
        try:
            credentials = flow.run_local_server(
                host='127.0.0.1', port=0, timeout_seconds=120,
                authorization_prompt_message=None, prompt='select_account consent',
                success_message='Return to Digital Assistant to check the connection.')
        except AccessDeniedError:
            raise CalendarError('Permission declined. You can try Connect again.') from None
        except WSGITimeoutError:
            raise CalendarError('Sign-in cancelled or timed out. Try Connect again.') from None
        granted = credentials.granted_scopes
        if not credentials.refresh_token or not credentials.has_scopes([scope]) or (granted and scope not in granted):
            raise CalendarError('Permission incomplete. Reconnect and grant Calendar access.')
        return credentials

    def _headers(self, connect=False, write=False):
        import requests
        from google.auth.exceptions import RefreshError, TransportError
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials

        try:
            if connect:
                credentials = self._authorise(WRITE_SCOPE if write else SCOPE)
            else:
                try:
                    info = self.tokens.load()
                    scope = WRITE_SCOPE if WRITE_SCOPE in info.get('scopes', []) else SCOPE
                    if write and scope != WRITE_SCOPE:
                        raise CalendarError('In Settings choose Enable event creation, then try again.')
                    credentials = Credentials.from_authorized_user_info(info, [scope])
                except (OSError, ValueError, KeyError, TypeError):
                    raise CalendarError('Cannot open the saved sign-in. Reconnect on this PC.') from None
            save = connect or not credentials.valid
            if not credentials.valid:
                credentials.refresh(Request())
            if save:
                self.tokens.save(credentials)
            return {'Authorization': 'Bearer ' + credentials.token}
        except RefreshError:
            raise CalendarError('Could not renew access. Reconnect in Settings.') from None
        except (requests.RequestException, TransportError):
            raise CalendarError('Cannot reach Google. Check your internet connection and retry.') from None

    def check(self, connect=False, write=False):
        import requests
        headers = self._headers(connect, write)
        try:
            response = requests.get(EVENTS, headers=headers,
                                    params={'timeMin': datetime.now(timezone.utc).isoformat(),
                                            'singleEvents': 'true', 'orderBy': 'startTime',
                                            'maxResults': 5, 'fields': 'items(start),nextPageToken'},
                                    timeout=15, allow_redirects=False)
        except requests.RequestException:
            raise CalendarError('Cannot reach Google. Check your internet connection and retry.') from None
        if response.status_code == 401:
            raise CalendarError('Access expired or was revoked. Reconnect to continue.')
        if response.status_code == 403:
            raise CalendarError('Access refused. Check Calendar API is enabled and permission granted.')
        if response.status_code != 200:
            raise CalendarError('Google Calendar is unavailable. Try Check access later.')
        data = response.json()
        count = len(data.get('items', []))
        suffix = '+' if data.get('nextPageToken') else ''
        permission = ' Event creation enabled.' if connect and write else ''
        return f'Connected to your primary calendar. Current or upcoming events found: {count}{suffix}.{permission}'

    def agenda(self, day):
        from .agenda import fetch_agenda
        return fetch_agenda(day, self._headers())

    def create(self, body):
        """Look up the stable ID before each attempt. Never automatically repeat POST."""
        import requests
        headers = self._headers(write=True)
        ident = body['id']
        options = dict(headers=headers, timeout=15, allow_redirects=False,
                       params={'fields': 'id,status,extendedProperties(private)'})
        uncertain = 'Save unconfirmed. Check Google Calendar before retrying the same event.'

        def lookup():
            try:
                return requests.get(EVENTS + '/' + ident, **options)
            except requests.RequestException:
                raise CalendarError('Cannot check for an existing event. Check your connection.') from None

        def confirmed(response):
            try:
                data = response.json()
                return (data.get('id') == ident and data.get('status') == 'confirmed'
                        and data.get('extendedProperties', {}).get('private', {}).get('assistantDigest')
                        == body['extendedProperties']['private']['assistantDigest'])
            except (ValueError, AttributeError):
                return False

        existing = lookup()
        if existing.status_code == 200:
            if confirmed(existing):
                return 'Already saved in Google Calendar. No duplicate created.'
            raise CalendarError('This name and start already exist or were deleted. Check Google Calendar.')
        if existing.status_code != 404:
            raise CalendarError('Cannot verify this event. Check access in Settings and your Google Calendar.')
        try:
            result = requests.post(EVENTS, json=body, **options)
        except requests.RequestException:
            result = None
        if result is not None:
            if result.status_code in (200, 201) and confirmed(result):
                return 'Event created in Google Calendar.'
            if result.status_code in (401, 403):
                raise CalendarError('Google refused the save. Enable event creation in Settings.')
            if result.status_code == 400:
                raise CalendarError('Google rejected the event. Review the dates and options.')
        try:
            result = lookup()
        except CalendarError:
            raise CalendarError(uncertain) from None
        if result.status_code == 200 and confirmed(result):
            return 'Event confirmed in Google Calendar.'
        raise CalendarError(uncertain)
