import os
from unittest.mock import Mock

import pytest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
pytest.importorskip('PySide6')
from PySide6.QtCore import QCoreApplication, QEvent, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from app.notes import new_note
from app.storage import Store, new_shortcut
from app.theme import THEMES, apply_theme
from app.ui import MainWindow
from app.workspaces import new_resource, new_workspace


@pytest.fixture
def window(tmp_path):
    app = QApplication.instance() or QApplication([])
    app.setStyle('Fusion')
    store = Store(tmp_path / 'settings.json')
    store.data['shortcuts'] = []
    apply_theme(app, store.data['theme'])
    window = MainWindow(store)
    window.show()
    window.activateWindow()
    window.search.setFocus()
    app.processEvents()
    yield window
    window.close()
    window.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


@pytest.mark.parametrize('theme', THEMES)
def test_inline_preview_and_tab_preserve_typed_text(window, theme):
    search = window.search
    window.resize(760, 500)
    apply_theme(QApplication.instance(), theme)
    QTest.keyClicks(search, 'CALC')
    QApplication.processEvents()
    assert search.suggestions.isVisible()
    assert search.suggestions.currentRow() == 0
    assert search.suggestions.currentItem().text().startswith('Calculator')
    assert search.inline_suffix() == 'ulator'
    assert search.text() == 'CALC'

    QTest.keyClick(search, Qt.Key.Key_Left)
    assert search.inline_suffix() == ''
    QTest.keyClicks(search, 'x')
    assert search.text() == 'CALxC'
    QTest.keyClick(search, Qt.Key.Key_Backspace)
    QTest.keyClick(search, Qt.Key.Key_End)
    search.selectAll()
    assert search.inline_suffix() == ''
    search.deselect()
    QTest.keyClick(search, Qt.Key.Key_Tab)
    assert search.hasFocus()
    assert search.text() == 'CALCulator'
    assert search.inline_suffix() == ''


def test_arrows_enter_and_escape(window, monkeypatch):
    search = window.search
    open_tool = Mock()
    monkeypatch.setattr(window, 'open_tool', open_tool)
    QTest.keyClicks(search, 'ca')
    assert search.suggestions.currentItem().text().startswith('Calendar')
    QTest.keyClick(search, Qt.Key.Key_Down)
    assert search.suggestions.currentItem().text().startswith('Calculator')
    assert search.inline_suffix() == 'lculator'
    QTest.keyClick(search, Qt.Key.Key_Up)
    assert search.suggestions.currentRow() == 0
    assert search.inline_suffix() == 'lendar'
    QTest.keyClick(search, Qt.Key.Key_Down)
    QTest.keyClick(search, Qt.Key.Key_Return)
    open_tool.assert_called_once_with('calculator')
    assert not search.suggestions.isVisible()

    QTest.keyClicks(search, 'l')
    assert search.suggestions.isVisible()
    QTest.keyClick(search, Qt.Key.Key_Escape)
    assert not search.suggestions.isVisible()
    assert search.text() == 'cal'
    assert search.inline_suffix() == ''
    QTest.keyClick(search, Qt.Key.Key_Return)
    open_tool.assert_called_once()
    QTest.keyClick(search, Qt.Key.Key_Tab)
    assert not search.hasFocus()


def test_enter_navigates_to_best_match_from_another_page(window):
    window.navigate('Settings')
    search = window.search
    QApplication.processEvents()
    assert search.isVisible()
    search.setFocus()
    QTest.keyClicks(search, 'dev')
    assert search.suggestions.currentItem().text() == 'Developer  ·  Page'
    QTest.keyClick(search, Qt.Key.Key_Enter, Qt.KeyboardModifier.KeypadModifier)
    assert window.page == 'Developer'
    assert search.text() == ''
    assert not search.suggestions.isVisible()


def test_arrow_navigation_scrolls_through_a_long_suggestion_list(window):
    window.resize(760, 500)
    window.store.data['shortcuts'] = [
        new_shortcut(f'Example shortcut {number}', 'Everyday', 'Website', 'https://example.com')
        for number in range(8)
    ]
    search = window.search
    QTest.keyClicks(search, 'example')
    QApplication.processEvents()
    suggestions = search.suggestions
    assert suggestions.viewport().rect().contains(suggestions.visualItemRect(suggestions.item(3)))
    for _ in range(7):
        QTest.keyClick(search, Qt.Key.Key_Down)
    QApplication.processEvents()
    assert suggestions.currentRow() == 7
    assert suggestions.viewport().rect().contains(suggestions.visualItemRect(suggestions.currentItem()))


@pytest.mark.parametrize(('query', 'kind', 'method', 'data_key'), [
    ('household website', 'Shortcut', 'run', 'shortcuts'),
    ('worksheet', 'Workspace', 'launch_workspace', 'workspaces'),
    ('sample body', 'Note', 'open_note', 'notes'),
    ('evaluate an expression', 'Tool', 'open_tool', None),
])
def test_searches_existing_metadata_and_opens_result(window, monkeypatch, query, kind, method, data_key):
    shortcut = new_shortcut('Example portal', 'Household', 'Website', 'https://example.com')
    resource = new_resource('Worksheet', 'Website', 'https://example.com/docs')
    workspace = new_workspace('Example study group', [resource])
    note = dict(new_note(), title='Example diary', body='Some sample body text')
    window.store.data.update(shortcuts=[shortcut], workspaces=[workspace], notes=[note])
    action = Mock()
    monkeypatch.setattr(window, method, action)

    search = window.search
    QTest.keyClicks(search, query)
    assert search.suggestions.currentItem().text().endswith(kind)
    assert search.inline_suffix() == ''
    viewport = search.suggestions.viewport()
    item_rect = search.suggestions.visualItemRect(search.suggestions.currentItem())
    QTest.mouseClick(viewport, Qt.MouseButton.LeftButton, pos=item_rect.center())
    expected = window.store.data[data_key][0] if data_key else 'calculator'
    action.assert_called_once_with(expected['id'] if data_key == 'notes' else expected)
