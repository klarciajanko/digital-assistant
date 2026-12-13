"""Ranking and inline completion for the launcher search."""
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Callable


@dataclass(frozen=True)
class SearchResult:
    title: str
    kind: str
    open: Callable[[], None]
    details: str = ''


def ranked_results(query, candidates):
    query = query.strip().casefold()
    if not query:
        return []
    terms = query.split()

    def score(result):
        title = result.title.casefold()
        if query == title:
            return (0,)
        if title.startswith(query):
            return (1,)
        if any(word.startswith(query) for word in title.split()):
            return (2,)
        if query in title or all(term in title for term in terms):
            return (3,)
        searchable = title + ' ' + result.details.casefold()
        if all(term in searchable for term in terms):
            return (4,)
        if len(query) >= 4:
            similarity = max(SequenceMatcher(None, query, part).ratio()
                             for part in (title, *title.split()))
            if similarity >= 0.8:
                return (5, -similarity)
        return None

    matches = [(score(result), result) for result in candidates]
    return [result for _, result in sorted(
        (match for match in matches if match[0] is not None),
        key=lambda match: (match[0], len(match[1].title), match[1].title.casefold()),
    )]


def completion_suffix(typed, title):
    if not typed.strip() or '\n' in title or '\r' in title:
        return ''
    prefix = typed.casefold()
    if not title.casefold().startswith(prefix):
        return ''
    # Case folding can expand a character, so find the boundary in the title.
    folded_length = 0
    for index, character in enumerate(title):
        folded_length += len(character.casefold())
        if folded_length >= len(prefix):
            return title[index + 1:] if folded_length == len(prefix) else ''
    return ''
