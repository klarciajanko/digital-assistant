"""Local notes model. UI-independent, with plain-text content and stable IDs."""
from datetime import datetime, timezone
from uuid import uuid4


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec='microseconds')


def new_note():
    now = timestamp()
    return dict(id=str(uuid4()), title='', body='', pinned=False, created=now, updated=now)


def display_title(note):
    return note['title'].strip() or next((line.strip() for line in note['body'].splitlines() if line.strip()), 'Untitled note')


def find_notes(notes, query=''):
    terms = query.casefold().split()
    matches = [n for n in notes if all(t in (n['title']+'\n'+n['body']).casefold() for t in terms)]
    return sorted(matches, key=lambda n:(n['pinned'], n['updated']), reverse=True)
