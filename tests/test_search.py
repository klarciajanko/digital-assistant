from app.search import SearchResult, completion_suffix, ranked_results


def test_ranking_prefers_exact_and_prefix_matches_to_partial_and_fuzzy_matches():
    candidates = [
        SearchResult('Notes', 'Note', lambda: None, 'My calculator notes'),
        SearchResult('Calculator guide', 'Note', lambda: None),
        SearchResult('Calcluator', 'Shortcut', lambda: None),
        SearchResult('Currency calculator', 'Shortcut', lambda: None),
        SearchResult('Calculator', 'Tool', lambda: None),
        SearchResult('My minicALCULATOR', 'Shortcut', lambda: None),
        SearchResult('Calendar', 'Page', lambda: None),
    ]
    assert [result.title for result in ranked_results('  CALCULATOR  ', candidates)] == [
        'Calculator', 'Calculator guide', 'Currency calculator', 'My minicALCULATOR',
        'Notes', 'Calcluator',
    ]
    assert [result.title for result in ranked_results('lcul', candidates)][:2] == [
        'Calculator', 'Calculator guide',
    ]
    assert ranked_results('no such result', candidates) == []
    assert ranked_results(' ', candidates) == []


def test_completion_requires_a_literal_prefix_and_keeps_the_original_suffix():
    assert completion_suffix('cAL', 'Calculator') == 'culator'
    assert completion_suffix('Q', 'Quick notes') == 'uick notes'
    assert completion_suffix('STRASS', 'Straße') == 'e'
    assert completion_suffix('STRAS', 'Straße') == ''
    assert completion_suffix('ALC', 'Calculator') == ''
    assert completion_suffix('Calculator', 'Calculator') == ''
