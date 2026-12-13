"""Offscreen UI regression tests, using only temporary data and mocked actions."""
import os
from unittest.mock import Mock
import pytest
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
pytest.importorskip('PySide6')
from PySide6.QtCore import QCoreApplication,QEvent,Qt
from PySide6.QtWidgets import QApplication,QCheckBox,QLabel,QPushButton,QMessageBox
from PySide6.QtTest import QTest
from app.storage import Store
from app.ui import MainWindow,ShortcutTile
from app.notes_ui import QuickNoteDialog
from app.icons import app_pixmap
from app.theme import apply_theme,THEMES
from app.workspaces import new_workspace,new_resource
from app.productivity import TOOLS

@pytest.fixture
def window(tmp_path):
    app=QApplication.instance() or QApplication([]); app.setStyle('Fusion'); store=Store(tmp_path/'settings.json'); apply_theme(app,store.data['theme']); w=MainWindow(store); w.show(); flush(); yield w
    w.close(); w.deleteLater(); flush()


def flush():
    QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete); QApplication.processEvents(); QTest.qWait(20); QApplication.processEvents()


def visible(w,cls,name):
    return [x for x in w.findChildren(cls) if x.isVisible() and x.accessibleName()==name]


def test_launcher_layout_and_keyboard(window,monkeypatch):
    w=window; open_tool=Mock(); monkeypatch.setattr(w,'open_tool',open_tool)
    w.render(); flush(); tile=visible(w,ShortcutTile,'Open Quick notes')[0]; assert tile.objectName()=='launcherTile'
    QTest.keyClick(tile,Qt.Key.Key_Return); open_tool.assert_called_once_with('notes')
    for width in (760,1120,1400):
        w.resize(width,600); flush(); assert visible(w,ShortcutTile,'Open Calculator')
    assert all(not app_pixmap(k).isNull() for k in TOOLS)


@pytest.mark.parametrize('theme', THEMES)
def test_launcher_spacing(window, theme):
    w = window
    w.store.data['shortcuts'][0].update(name='University projects', favourite=True)
    w.change_theme(theme)
    for width in (760, 1120, 1400):
        w.resize(width, 500)
        for collapsed in (False, True):
            if w.store.data['sidebar_collapsed'] != collapsed:
                w.collapse.click()
            for page, manage in [('Home', False), ('Home', True), ('Tools', False)]:
                w.navigate(page)
                if manage:
                    w.manage_button.click()
                flush()
                names = ['Google Workspace', 'Calculator', 'Log technical activity']
                if page == 'Home':
                    names.append('University projects')
                pin_positions = []
                for name in names:
                    tile = visible(w, ShortcutTile, 'Open ' + name)[0]
                    icon = tile.layout().itemAt(0).widget()
                    title = tile.findChild(QLabel, 'launcherTitle')
                    buttons = tile.findChildren(QPushButton)
                    # The activity title can need a third line on narrow tiles.
                    if buttons and name in ('Google Workspace', 'Calculator'):
                        pin_positions.append(buttons[0].y())
                    assert abs(title.geometry().center().x() - icon.geometry().center().x()) <= 1
                    assert len(buttons) == (2 if name == 'University projects' and manage
                                            else int(manage or page == 'Tools'))
                    assert title.y() >= icon.y() + icon.height() + 6
                    assert title.height() >= title.heightForWidth(title.width())
                    for control in buttons:
                        assert control.y() >= title.y() + title.height() + 6
                        assert tile.rect().contains(control.geometry())
                assert len(set(pin_positions)) <= 1


def test_calendar_settings(window, monkeypatch):
    from app.calendar_ui import CalendarPanel
    w = window
    w.navigate('Settings')
    flush()
    panel = w.findChild(CalendarPanel)
    assert panel.isVisible() and not panel.buttons['check'].isEnabled()
    assert str(w.calendar.service.client) in panel.status.text()
    assert 'Desktop app OAuth client' in panel.status.text()
    panel.buttons['connect'].click()
    assert 'calendar-client.json' in panel.status.text()
    client = w.calendar.service.client
    client.parent.mkdir(exist_ok=True)
    client.write_text('{}')
    check = Mock(return_value='Connected to test account')
    monkeypatch.setattr(w.calendar.service, 'check', check)
    panel.buttons['connect'].click()
    assert not panel.buttons['connect'].isEnabled()
    w.navigate('Home')
    w.navigate('Settings')
    flush()
    for _ in range(100):
        flush()
        if not w.calendar.busy:
            break
    panel = w.findChild(CalendarPanel)
    check.assert_called_once_with(connect=True)
    assert panel.status.text() == 'Connected to test account'
    assert panel.buttons['connect'].isEnabled()
    assert not w.calendar.service.tokens.path.exists()


def test_home_visibility_and_search(window):
    w=window; w.store.record(w.store.data['shortcuts'][0]['id']); w.render(); flush()
    assert not any(l.text()=='Recently used' and l.isVisible() for l in w.findChildren(QLabel))
    w.navigate('Settings'); flush()
    visible(w,QCheckBox,'Show Quick actions')[0].click(); visible(w,QCheckBox,'Show Recently used')[0].click()
    w.navigate('Home'); flush(); assert not visible(w,ShortcutTile,'Open Quick notes')
    assert any(l.text()=='Recently used' and l.isVisible() for l in w.findChildren(QLabel))
    w.search.setText('Quick notes'); flush(); assert visible(w,ShortcutTile,'Open Quick notes')
    assert 'notes' in Store(w.store.path).data['pinned_tools']


def test_widgets_and_manage_mode(window):
    w=window; w.store.create_note(title='Pinned example',body='test',pinned=True); w.store.upsert_workspace(new_workspace('Study',[new_resource('Docs','Website','https://example.com')],True)); w.render(); flush()
    assert visible(w,QPushButton,'Open note Pinned example') and visible(w,ShortcutTile,'Launch Study')
    assert not visible(w,QPushButton,'Manage Study'); w.manage_button.click(); flush(); assert visible(w,QPushButton,'Manage Study')
    w.manage_button.click(); flush(); assert not visible(w,QPushButton,'Manage Study')
    for theme in THEMES:
        w.change_theme(theme); flush(); assert visible(w,ShortcutTile,'Launch Study')


def test_quick_capture_and_failure(window,monkeypatch):
    w=window; d=QuickNoteDialog(w,w.store); assert not d.save_button.isEnabled() and d.manage.isEnabled()
    d.title.setText('Quick capture'); d.text.setPlainText('A draft'); d.pin.setChecked(True)
    assert d.save_button.isEnabled() and not d.manage.isEnabled()
    save=w.store.save; monkeypatch.setattr(w.store,'save',Mock(side_effect=PermissionError('locked'))); monkeypatch.setattr(QMessageBox,'warning',Mock())
    d.show(); d.save_note(); assert d.isVisible() and d.text.toPlainText()=='A draft' and not w.store.data['notes']
    monkeypatch.setattr(w.store,'save',save); d.save_note(); assert not d.isVisible(); n=Store(w.store.path).data['notes'][0]; assert n['body']=='A draft' and n['pinned']
    manager=QuickNoteDialog(w,w.store); manager.open_manager(); assert manager.manage_requested
