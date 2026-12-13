"""Qt smoke tests: run on Windows with the project's installed PySide6."""
import os
from unittest.mock import Mock
import pytest

# Offscreen is supported by PySide6; no windows, network or personal settings needed.
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
pytest.importorskip('PySide6',reason='PySide6 is required for GUI smoke tests')
from PySide6.QtWidgets import QApplication,QComboBox,QPushButton,QDialog,QMessageBox
from PySide6.QtCore import Qt,QCoreApplication,QEvent
from app.storage import Store
from app.ui import MainWindow,ShortcutTile
from app.notes_ui import NotesDialog
from app.workspace_ui import WorkspaceDialog
from app.otj_ui import OTJDialog
from app.tools_ui import CalculatorDialog,ActivityDialog
from app.karaoke import KaraokeDialog
from app.theme import THEMES,apply_theme
from app.productivity import TOOLS,WORKSPACE


@pytest.fixture(scope='module')
def qt():
    app=QApplication.instance() or QApplication([]); app.setStyle('Fusion'); yield app


@pytest.fixture
def window(qt,tmp_path):
    store=Store(tmp_path/'settings.json'); store.save(); apply_theme(qt,store.data['theme'])
    w=MainWindow(store); w.show(); qt.processEvents(); yield w
    w.close(); w.deleteLater(); QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)


def flush(qt):
    QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete); qt.processEvents()


def test_navigation_pins_and_theme(window,qt):
    w=window; w.navigate('Tools'); flush(qt)
    names={tile.accessibleName() for tile in w.findChildren(ShortcutTile)}
    assert names=={'Open '+v[0] for v in TOOLS.values()}
    pin=next(b for b in w.findChildren(QPushButton) if b.accessibleName()=='Unpin Quick notes')
    pin.click(); flush(qt); assert 'notes' not in w.store.data['pinned_tools']
    w.navigate('Home'); flush(qt)
    assert 'Open Quick notes' not in {tile.accessibleName() for tile in w.findChildren(ShortcutTile)}
    w.search.setText('quick notes'); flush(qt)
    assert 'Open Quick notes' in {tile.accessibleName() for tile in w.findChildren(ShortcutTile)}
    w.navigate('Settings'); flush(qt)
    combo=next(c for c in w.findChildren(QComboBox) if c.accessibleName()=='Theme')
    for name in THEMES:
        combo.setCurrentText(name); qt.processEvents(); assert Store(w.store.path).data['theme']==name
    w.navigate('Home'); w.resize(760,500); flush(qt); w.resize(1250,720); flush(qt)


def test_notes_dialog_autosave_search_and_pin(window,qt,monkeypatch):
    w=window; d=NotesDialog(w,w.store); d.create_note(); ident=d.current_id
    d.title.setText('Uni project'); d.text.setPlainText('Python dashboard'); d.pin.setChecked(True)
    assert Store(w.store.path).data['notes'][0]['body']=='Python dashboard'
    d.create_note(); d.title.setText('Other'); d.search.setText('dashboard'); assert d.list.count()==1
    d.list.setCurrentRow(0); assert d.current_id==ident; assert d.text.toPlainText()=='Python dashboard'
    d.accept(); w.render(); flush(qt)
    assert any('Uni project' in b.text() for b in w.findChildren(QPushButton))
    reopened=NotesDialog(w,w.store,ident); assert reopened.pin.isChecked()
    monkeypatch.setattr(QMessageBox,'question',lambda *args:QMessageBox.StandardButton.Yes)
    reopened.delete_note(); assert ident not in {n['id'] for n in w.store.data['notes']}; reopened.accept()


def test_notes_save_failure_preserves_editor(window,monkeypatch):
    d=NotesDialog(window,window.store); d.create_note(); save=window.store.save
    monkeypatch.setattr(window.store,'save',Mock(side_effect=PermissionError('test')))
    d.text.setPlainText('Unsaved draft'); assert d.dirty and d.text.toPlainText()=='Unsaved draft'
    monkeypatch.setattr(QMessageBox,'warning',lambda *args:None)
    d.show(); d.accept(); assert d.isVisible()
    monkeypatch.setattr(window.store,'save',save); d.accept(); assert not d.isVisible()
    assert Store(window.store.path).data['notes'][0]['body']=='Unsaved draft'


def test_workspace_buttons_use_expected_urls(window,monkeypatch):
    opened=Mock(return_value=True); monkeypatch.setattr('app.actions.webbrowser.open',opened)
    d=WorkspaceDialog(window)
    for name,home,new in WORKSPACE:
        next(b for b in d.findChildren(QPushButton) if b.text()=='Open '+name).click(); opened.assert_called_with(home)
        if new:
            next(b for b in d.findChildren(QPushButton) if b.accessibleName()=='Create new Google '+name).click(); opened.assert_called_with(new)
    d.accept()


def test_all_existing_tool_dialogs_construct(window):
    calculator=CalculatorDialog(window); calculator.expr.setText('(12+5)×3'); calculator.solve(); assert calculator.result.text()=='51'
    karaoke=KaraokeDialog(window); activity=ActivityDialog(window,window.store); otj=OTJDialog(window,window.store)
    assert not hasattr(otj,'confirm')
    assert otj.mode.currentText()=='Single entry' and len(otj.sessions)==1
    for semester in ('Semester A', 'Semester B', 'Semester C'):
        otj.mode.setCurrentText(semester)
        assert not otj.sessions
        assert 'Manage saved timetable' in otj.mode_hint.text()
    otj.mode.setCurrentText('Single entry'); assert len(otj.sessions)==1
    assert otj.sessions[0].isCheckable() and otj.sessions[0].isChecked()
    for dialog in (calculator,karaoke,activity,otj): dialog.reject()


def test_activity_setup_without_credentials(window):
    dialog = ActivityDialog(window, window.store)
    assert str(window.store.path.parent / 'credentials' / 'google-sheets.json') in dialog.status.text()
    dialog.load()
    assert 'service account as Editor' in dialog.status.text()
    assert not dialog.controls.button(dialog.controls.StandardButton.Save).isEnabled()
    assert 'activity_google_url' not in window.store.data


def test_otj_can_start_without_confirmation_checkbox(window,monkeypatch):
    from PySide6.QtCore import QProcess,QDate
    import json
    process=Mock(); process.state.return_value=QProcess.ProcessState.NotRunning
    class FakeProcess:
        ProcessChannelMode=QProcess.ProcessChannelMode
        def __new__(cls,parent): return process
    monkeypatch.setattr('app.otj_ui.QProcess',FakeProcess)
    dialog=OTJDialog(window,window.store)
    dialog.day.setDate(QDate.currentDate().addDays(-7)); dialog.mode.setCurrentText('Single entry')
    dialog.sessions[0].impact.setPlainText('Learned about programming in a qualifying session.')
    dialog.open_browser(); process.start.assert_called_once(); process.setArguments.assert_called_once_with(['-u','-m','app.oneadvanced'])
    callback=process.started.connect.call_args.args[0]; callback()
    entries=json.loads(process.write.call_args.args[0]); assert len(entries)==1 and entries[0]['impact'].startswith('Learned')
    # The process must still wait for the user's explicit fill command.
    assert process.write.call_count==1
