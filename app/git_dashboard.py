"""Local working-tree discovery and Git status for the Developer page."""
from dataclasses import dataclass
import os
from pathlib import Path
import re
import shutil
import subprocess


@dataclass(frozen=True)
class ChangedFile:
    path: str
    status: str
    previous_path: str = ''


@dataclass
class Repository:
    path: Path
    branch: str = ''
    tracking: str = 'No upstream'
    commit: str = ''
    github: str = ''
    error: str = ''
    changed_files: tuple[ChangedFile, ...] = ()

    @property
    def changes(self):
        return len(self.changed_files)


def github_url(remote):
    match = re.fullmatch(r'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+)/([\w.-]+)/?', remote, re.ASCII)
    if not match:
        return ''
    owner, project = match.groups()
    project = project.removesuffix('.git')
    if not project or any(part in ('.', '..') for part in (owner, project)):
        return ''
    return f'https://github.com/{owner}/{project}'


def parse_status(status):
    headers, files = {}, []
    records = iter(status.removesuffix('\0').split('\0'))
    for record in records:
        kind = record[:1]
        if kind == '#':
            key, _, value = record[2:].partition(' ')
            headers[key] = value
        elif kind == '1':
            fields = record.split(' ', 8)
            files.append(ChangedFile(fields[8], fields[1]))
        elif kind == '2':
            fields = record.split(' ', 9)
            # Porcelain v2 -z puts the original path in the next record.
            files.append(ChangedFile(fields[9], fields[1], next(records, '')))
        elif kind == 'u':
            fields = record.split(' ', 10)
            files.append(ChangedFile(fields[10], fields[1]))
        elif kind == '?':
            files.append(ChangedFile(record[2:], '??'))
    return headers, tuple(files)


def inspect_repo(path, git):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='', GIT_NO_LAZY_FETCH='1')
    def read(*args, optional=False):
        proc = subprocess.run([git, '--no-optional-locks', '-c', 'core.fsmonitor=false',
                               '-C', str(path), *args], env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=12, shell=False,
                              creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if proc.returncode and not optional:
            raise ValueError('Git could not read this working tree.')
        return proc.stdout.decode('utf-8', 'replace') if proc.returncode == 0 else ''

    repo = Repository(path)
    try:
        # A damaged .git directory can otherwise fall back to an enclosing repository.
        if read('rev-parse', '--show-prefix').rstrip('\r\n'):
            raise ValueError('Git could not read this working tree.')
        status = read('status', '--porcelain=v2', '-z', '--branch', '--renames',
                      '--untracked-files=all', '--ignore-submodules=dirty')
        headers, repo.changed_files = parse_status(status)
        repo.branch = headers.get('branch.head', '')
        head = headers.get('branch.oid', '')
        if repo.branch == '(detached)':
            repo.branch = 'Detached ' + head[:8]
        if 'branch.upstream' in headers:
            repo.tracking = headers['branch.upstream']
            counts = headers.get('branch.ab', '').split()
            if len(counts) == 2:
                repo.tracking += f' · {counts[0][1:]} ahead / {counts[1][1:]} behind'
            else:
                repo.tracking += ' · counts unavailable'
        repo.commit = ('No commits yet' if head == '(initial)' else
                       read('log', '-1', '--no-show-signature', '--encoding=UTF-8',
                            '--format=%h · %cs · %s', head).strip())
        repo.github = github_url(read('config', '--get', 'remote.origin.url', optional=True).strip())
    except subprocess.TimeoutExpired:
        repo.error = 'Git timed out.'
    except (OSError, ValueError) as exc:
        repo.error = 'Cannot run Git.' if isinstance(exc, OSError) else str(exc)
    return repo


def scan(root):
    if not root.is_dir():
        raise ValueError('Choose an existing projects folder.')
    git = shutil.which('git')
    if not git:
        raise ValueError('Git was not found on PATH.')
    repos, skipped = [], []
    excluded = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.tox', '.cache'}
    for folder, dirs, files in os.walk(root, onerror=lambda error: skipped.append(error.filename)):
        path = Path(folder)
        if '.git' in dirs or '.git' in files:
            dirs.clear()
            repos.append(inspect_repo(path, git))
        else:
            dirs[:] = sorted(name for name in dirs if name.lower() not in excluded
                             and not (path/name).is_symlink() and not os.path.isjunction(path/name))
    return repos, len(skipped)
