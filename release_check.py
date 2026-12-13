"""Read-only check of files that could be included in a Digital Assistant release."""

import argparse
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import subprocess


ROOT = Path(__file__).resolve().parent
MAX_BYTES = 4 * 1024 * 1024
PRIVATE_DIRECTORIES = {'digitalassistant', 'credentials', 'secrets', 'browser-profile'}
PRIVATE_FILES = {
    'cookies', 'cookies-journal', 'login data', 'login data-journal', 'local state',
    'web data', 'settings.tmp', 'diagnose_otj.py',
}
PRIVATE_NAMES = re.compile(
    r'^(?:[.]env(?:[.]|$)|settings[.]json(?:[.]|$)|settings[.]before-.*[.]json|'
    r'sent-reminders[.]json|calendar-token[.]dpapi|(?:calendar-client|google-sheets|secrets|tokens?)[.]json)|'
    r'(?:client[_-]secret|credentials|service[_-]account).*?[.]json|[.](?:pem|key|p12|pfx|bak|backup|dpapi)$'
)
SIGNATURES = {
    'private key': r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----',
    'GitHub token': r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b',
    'Google key or token': r'\b(?:AIza[A-Za-z0-9_-]{35}|GOCSPX-[A-Za-z0-9_-]{18,}|ya29[.][A-Za-z0-9_-]{20,})\b',
    'AWS key ID': r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
    'Slack token': r'\bxox[baprs]-[A-Za-z0-9-]{20,}\b',
    'JWT': r'\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}\b',
    'Google service-account JSON': r'"type"\s*:\s*"service_account"',
    'credential value': r'''["'](?:private_key|client_secret|refresh_token|access_token|api_key|password)["']\s*[:=]\s*["'][A-Za-z0-9_./+=-]{16,}["']''',
    'URL with credentials': r'''https?://[^/\s:@'"]+:[^/\s@'"]+@[^\s/'"<>]+''',
}
URL_FIXTURES = {
    ('tests/test_core.py', 'https://user:' 'pass@example.com'),
    ('tests/test_git_dashboard.py', 'https://user:' 'secret@github.com'),
}


def git(*args):
    env = {**os.environ, 'GIT_ALLOW_PROTOCOL': '', 'GIT_NO_LAZY_FETCH': '1', 'GIT_TERMINAL_PROMPT': '0'}
    result = subprocess.run(['git', *args], cwd=ROOT, env=env, capture_output=True, check=True)
    return result.stdout


def path_issue(name):
    path = PurePosixPath(name.casefold())
    if (PRIVATE_DIRECTORIES.intersection(path.parts[:-1]) or path.name in PRIVATE_FILES
            or PRIVATE_NAMES.search(path.name)):
        return 'sensitive path'
    if path.suffix in {'.zip', '.7z', '.rar', '.tar', '.gz', '.tgz', '.bz2', '.xz'}:
        return 'archive needs separate inspection'
    return None


def credential_issues(name, content):
    # Credential files can be copied with a different filename or saved as UTF-16.
    encoding = 'utf-16' if content.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    text = content.decode(encoding)
    if '\x00' in text:
        return ['binary file needs separate inspection']
    return [
        category for category, pattern in SIGNATURES.items()
        if any((name, match.group()) not in URL_FIXTURES for match in re.finditer(pattern, text))
    ]


def inspect_content(name, content):
    if len(content) > MAX_BYTES:
        return ['file exceeds automated inspection limit']
    try:
        findings = credential_issues(name, content)
    except UnicodeError:
        return ['non-text file needs separate inspection']
    try:
        config = json.loads(content)
    except (ValueError, RecursionError):
        return findings
    if isinstance(config, dict):
        if isinstance(config.get('shortcuts'), list) and isinstance(config.get('recent'), list):
            findings.append('Digital Assistant settings JSON')
        for kind in ('installed', 'web'):
            client = config.get(kind)
            if isinstance(client, dict) and {'client_id', 'client_secret'} <= client.keys():
                findings.append('OAuth client JSON')
                break
    return findings


def check(staged=False):
    findings = []
    if staged:
        entries = git('ls-files', '--stage', '-z').decode('utf-8').split('\0')
        for item in filter(None, entries):
            header, name = item.split('\t', 1)
            mode, oid, stage = header.split()
            issue = path_issue(name)
            if issue or stage != '0' or mode not in {'100644', '100755'}:
                findings.append((name, issue or 'unmerged or non-regular Git entry'))
                continue
            if int(git('cat-file', '-s', oid)) > MAX_BYTES:
                findings.append((name, 'file exceeds automated inspection limit'))
                continue
            findings.extend((name, issue) for issue in inspect_content(name, git('cat-file', 'blob', oid)))
        return findings

    names = git('ls-files', '--cached', '--others', '--exclude-standard', '-z').decode('utf-8').split('\0')
    for name in sorted(set(filter(None, names))):
        path = ROOT / name
        relative = Path(name)
        if any((ROOT / part).is_symlink() or (ROOT / part).is_junction() for part in (relative, *relative.parents)):
            findings.append((name, 'link needs separate inspection'))
            continue
        try:
            metadata = path.stat()
        except FileNotFoundError:
            continue  # A tracked file deleted in the working tree.
        issue = path_issue(name)
        if issue or not stat.S_ISREG(metadata.st_mode) or metadata.st_size > MAX_BYTES:
            findings.append((name, issue or 'non-regular file or file exceeds automated inspection limit'))
            continue
        findings.extend((name, issue) for issue in inspect_content(name, path.read_bytes()))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--staged', action='store_true', help='check the complete Git index instead of working files')
    args = parser.parse_args()
    try:
        findings = check(args.staged)
    except (OSError, ValueError, subprocess.CalledProcessError):
        print('Release check could not inspect the source. Check Git and file access.')
        return 2
    for name, category in findings:
        # Escape control characters and suppress filenames that themselves contain credentials.
        label = '[redacted filename]' if credential_issues('', name.encode('utf-8')) else ascii(name)
        print(f'{label}: {category}')
    if findings:
        print('Release check failed. Review the flagged paths before committing.')
        return 1
    print('Release check passed for the Git index.' if args.staged else 'Release check passed for working files.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
