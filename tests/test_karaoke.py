from urllib.parse import urlparse, parse_qs
import pytest
from app.karaoke_links import search_links

def test_search_links():
    youtube, google = search_links(' Killer Queen ', ' Queen ')
    assert parse_qs(urlparse(youtube).query)['search_query'] == ['Killer Queen Queen karaoke']
    assert parse_qs(urlparse(google).query)['q'] == ['Killer Queen Queen lyrics']

def test_special_characters():
    youtube, _ = search_links('A&B #1', 'Björk')
    assert parse_qs(urlparse(youtube).query)['search_query'] == ['A&B #1 Björk karaoke']

def test_blank():
    with pytest.raises(ValueError): search_links(' ', 'Queen')
