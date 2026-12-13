"""Run in existing PySide6 environment, with mocked external launches."""
import os
from unittest.mock import Mock
import pytest
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication,QPushButton,QMessageBox
from PySide6.QtCore import QDate,QProcess,Qt,QCoreApplication,QEvent
from PySide6.QtTest import QTest
from app.ui import MainWindow,ShortcutTile,TOOL_CATEGORIES
from app.storage import Store
from app.theme import apply_theme,THEMES
from app.group_ui import GroupDialog,LaunchDialog,ResourceDialog
from app.workspaces import new_workspace,new_resource
from app.otj_ui import OTJDialog
from app.productivity import TOOLS

@pytest.fixture
def window(tmp_path):
    app=QApplication.instance() or QApplication([]); app.setStyle('Fusion'); s=Store(tmp_path/'settings.json'); apply_theme(app,s.data['theme']); w=MainWindow(s); w.show(); app.processEvents(); yield w; w.close(); w.deleteLater(); QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)


def wait_for_ui(predicate, message):
    # Dynamic layout additions can queue QWidget show events. Allow Qt to
    # dispatch them, while keeping the actual visibility assertions intact.
    for _ in range(100):
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        QApplication.processEvents()
        if predicate():
            return
        QTest.qWait(10)
    assert predicate(), message


def visible_named(window, widget_type, name):
    return any(widget.accessibleName() == name and widget.isVisible()
               for widget in window.findChildren(widget_type))


def test_manage_mode_and_sidebar(window):
    w = window
    pin_visible = lambda: visible_named(w, QPushButton, 'Unpin Quick notes')
    assert not pin_visible()
    w.manage_button.click()
    assert w.managing
    wait_for_ui(pin_visible, 'Manage mode did not reveal the Quick notes pin control')
    w.manage_button.click()
    assert not w.managing
    wait_for_ui(lambda: not pin_visible(), 'Leaving Manage mode did not hide pin controls')
    w.collapse.click()
    assert w.sidebar.width() == 58 and Store(w.store.path).data['sidebar_collapsed']
    assert all(not b.text() and not b.icon().isNull() for b in w.nav.buttons())
    w.collapse.click()
    assert w.sidebar.width() == 166
    assert set(i for ids in TOOL_CATEGORIES.values() for i in ids) == set(TOOLS)


def test_workspace_navigation_pin_search_and_edit(window):
    w = window
    r = new_resource('Docs', 'Website', 'https://example.com')
    workspace = new_workspace('Study', [r], True)
    w.store.upsert_workspace(workspace)
    w.render()
    study_visible = lambda: visible_named(w, ShortcutTile, 'Launch Study')
    wait_for_ui(study_visible, 'Pinned Study workspace did not appear on Home')
    w.navigate('Workspaces')
    w.search.setText('Docs')
    wait_for_ui(study_visible, 'Workspace search did not find its Docs resource')
    w.search.setText('no matching workspace')
    wait_for_ui(lambda: not study_visible(), 'Workspace search did not hide nonmatching entries')
    w.search.setText('Docs')
    wait_for_ui(study_visible, 'Workspace search did not restore matching entry')
    d = GroupDialog(w, w.store, workspace)
    d.name.setText('Changed')
    d.pin.setChecked(False)
    d.save()
    w.store.upsert_workspace(d.result_data)
    assert Store(w.store.path).data['workspaces'][0]['name'] == 'Changed'
    assert not w.store.data['workspaces'][0]['pinned']


def test_editor_and_selective_launch(window,monkeypatch):
    a,b=[new_resource('Same','Website','https://example.com/'+i) for i in ('a','b')]; workspace=new_workspace('Study',[a,b],True); d=GroupDialog(window,window.store,workspace); d.list.setCurrentRow(0); d.move(1); assert d.resources[0]['id']==b['id']; d.save(); assert d.result_data['id']==workspace['id']; assert d.result_data['resources'][1]['id']==a['id']
    runner=Mock(return_value=[('Same',None)]); monkeypatch.setattr('app.group_ui.launch_selected',runner); l=LaunchDialog(window,workspace); l.list.item(0).setCheckState(Qt.CheckState.Unchecked); l.launch(); runner.assert_called_once_with(workspace,{b['id']}); assert not l.selected(); assert not l.launch_button.isEnabled()


def test_resource_validation(window,monkeypatch):
    warning=Mock(); monkeypatch.setattr(QMessageBox,'warning',warning); d=ResourceDialog(window); d.name.setText('Website'); d.target.setText('invalid'); d.save(); warning.assert_called_once(); assert d.result_data is None; d.target.setText('https://example.com'); d.save(); assert d.result_data['target']=='https://example.com'


def test_otj_wizard_validation_and_back(window,monkeypatch,example_timetable):
    window.store.data.pop('otj_start_mode')
    window.store.data['otj_semesters'] = {'Semester B': example_timetable}
    d=OTJDialog(window,window.store); warning=Mock(); monkeypatch.setattr(QMessageBox,'warning',warning); d.day.setDate(QDate.currentDate().addDays(-7)); d.mode.setCurrentText('Semester B'); assert d.stage==0; d.go_forward(); assert d.stage==1 and len(d.sessions)==4; d.go_forward(); assert d.stage==1; warning.assert_called_once()
    for s in d.sessions: s.impact.setPlainText('Actual qualifying learning')
    d.sessions[3].setChecked(False); d.go_forward(); assert d.stage==2 and '4h 30m' in d.review_text.toPlainText(); d.go_back(); assert d.stage==1 and d.sessions[0].impact.toPlainText()=='Actual qualifying learning'; d.go_forward(); d.go_forward(); assert d.stage==3 and d.progress.maximum()==3 and d.process is None


def test_otj_process_protocol(window,monkeypatch):
    import json
    d=OTJDialog(window,window.store); d.day.setDate(QDate.currentDate().addDays(-7)); d.mode.setCurrentText('Single entry'); d.go_forward(); d.sessions[0].impact.setPlainText('Real learning'); d.go_forward(); d.go_forward(); p=Mock(); p.state.return_value=QProcess.ProcessState.NotRunning
    class FakeProcess:
        ProcessChannelMode=QProcess.ProcessChannelMode; ProcessState=QProcess.ProcessState
        def __new__(cls,parent): return p
    monkeypatch.setattr('app.otj_ui.QProcess',FakeProcess); d.open_browser(); p.setArguments.assert_called_once_with(['-u','-m','app.oneadvanced']); p.started.connect.call_args.args[0](); assert len(json.loads(p.write.call_args.args[0]))==1
    p.state.return_value=QProcess.ProcessState.Running; p.readAllStandardOutput.return_value=b'Ready: Open form\n'; d.read_output(); assert d.next.isEnabled(); d.advance(); p.write.assert_called_with(b'next\n'); p.readAllStandardOutput.return_value=b'Entry 1/1 filled. Review manually.\n'; d.read_output(); assert d.progress.value()==1 and not d.next.isEnabled(); d.stop(); p.write.assert_called_with(b'finish\n'); p.state.return_value=QProcess.ProcessState.NotRunning; d.ended(); assert d.completed_run and d.start.isHidden()
