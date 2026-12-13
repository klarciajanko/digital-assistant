import json

import pytest

import release_check


@pytest.mark.parametrize('name', [
    'export/DigitalAssistant/settings.json',
    'copies/settings.before-calendar-presets.json',
    'settings.json.backup-example',
    'temp/browser-profile/Default/Cookies',
    'copy/calendar-token.dpapi',
    'exports/service-account-key.json',
])
def test_sensitive_paths(name):
    assert release_check.path_issue(name) == 'sensitive path'


def test_arbitrary_credential_filename_and_encoding():
    content = json.dumps({'type': 'service_account', 'example': 'synthetic'}).encode('utf-16')
    assert release_check.inspect_content('downloads/example.json', content) == ['Google service-account JSON']


@pytest.mark.parametrize(('payload', 'finding'), [
    ({'shortcuts': [], 'recent': []}, 'Digital Assistant settings JSON'),
    ({'installed': {'client_id': 'example', 'client_secret': 'dummy'}}, 'OAuth client JSON'),
])
def test_renamed_settings_and_oauth_files(payload, finding):
    assert release_check.inspect_content('exports/example.json', json.dumps(payload).encode()) == [finding]


def test_staged_secret_is_detected_without_reading_worktree(monkeypatch, capsys):
    token = 'ghp_' + 'x' * 36
    answers = {
        ('ls-files', '--stage', '-z'): b'100644 object-id 0\tcandidate.py\0',
        ('cat-file', '-s', 'object-id'): b'40\n',
        ('cat-file', 'blob', 'object-id'): token.encode(),
    }
    monkeypatch.setattr(release_check, 'git', lambda *args: answers[args])
    monkeypatch.setattr('sys.argv', ['release_check.py', '--staged'])

    assert release_check.main() == 1
    output = capsys.readouterr().out
    assert 'candidate.py' in output
    assert 'GitHub token' in output
    assert token not in output


def test_working_tree_skips_tracked_deletion_but_flags_private_copies(tmp_path, monkeypatch):
    monkeypatch.setattr(release_check, 'ROOT', tmp_path)
    monkeypatch.setattr(release_check, 'git', lambda *args: b'removed.py\0README.md\0settings.json\0')
    (tmp_path / 'README.md').write_text('# Example\n', encoding='utf-8')
    (tmp_path / 'settings.json').write_text('synthetic', encoding='utf-8')
    assert release_check.check() == [('settings.json', 'sensitive path')]
