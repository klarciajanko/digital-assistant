import os
from datetime import timedelta
from threading import Event
from unittest.mock import Mock

import pytest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
pytest.importorskip('PySide6')
from PySide6.QtCore import QDate, QTimer, QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QPushButton, QToolButton
from app.actions import ACTIONS
from app.agenda import Entry, now_uk
from app.agenda_ui import AgendaPanel
from app.calendar_service import CalendarError
from app.event_ui import EventDialog
from app.storage import Store
from app.theme import THEMES, apply_theme
from app.ui import MainWindow

LINK = 'https://calendar.google.com/calendar/event?eid=example'


def sample(day):
    return [Entry('Planning session', day, day, '09:00 – 10:00', LINK),
            Entry('Birthday', day, day, 'All day', ''),
            Entry('Library study group', day + timedelta(days=2), day + timedelta(days=2),
                  '14:30 – 15:30', LINK)]


@pytest.fixture
def window(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    app.setStyle('Fusion')
    w = MainWindow(Store(tmp_path/'settings.json'))
    monkeypatch.setattr(w.calendar.service, 'agenda', Mock(side_effect=sample))
    path = w.calendar.service.tokens.path
    path.parent.mkdir()
    path.write_bytes(b'dummy')
    w.show()
    app.processEvents()
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


def wait_panel(w):
    for _ in range(100):
        QTest.qWait(10)
        if not w.calendar.reading:
            break
    assert not w.calendar.reading
    # Qt posts show and layout events after the worker's completion signal.
    QApplication.processEvents()
    QTest.qWait(30)
    return next(p for p in w.findChildren(AgendaPanel) if p.isVisible())


def texts(w):
    return [l.text() for l in w.findChildren(QLabel) if l.isVisible()]


@pytest.mark.parametrize('theme', THEMES)
def test_home_calendar_and_open(window, theme, monkeypatch):
    w = window
    w.change_theme(theme)
    w.resize(760, 500)
    assert not w.findChildren(AgendaPanel)
    w.calendar.service.agenda.assert_not_called()
    w.set_home_section('agenda', True)
    w.render()
    panel = wait_panel(w)
    assert 'Your day' in texts(panel) and 'Planning session' in texts(panel)
    panel.view_today()
    page = wait_panel(w)
    assert w.page == 'Calendar' and 'Library study group' in texts(page)
    assert page.width() <= w.width() - w.sidebar.width()
    assert w.calendar.service.agenda.call_count == 1
    launch = Mock()
    monkeypatch.setattr(ACTIONS['Website'], 'execute', launch)
    next(b for b in page.findChildren(QPushButton) if b.text() == 'Open').click()
    launch.assert_called_once_with(LINK)


def test_stale_disconnect_and_empty(window):
    w = window
    w.navigate('Calendar')
    page = wait_panel(w)
    w.calendar.service.agenda.side_effect = CalendarError('Offline')
    page.refresh.click()
    page = wait_panel(w)
    assert 'Offline' in page.notice.text() and 'Last known' in page.notice.text()
    assert 'Planning session' in texts(page)
    w.calendar.service.agenda.side_effect = lambda day: []
    page.refresh.click()
    assert 'No events scheduled.' in texts(wait_panel(w))
    w.calendar.start('disconnect')
    for _ in range(100):
        QTest.qWait(10)
        if not w.calendar.busy:
            break
    assert not w.agenda.cache and 'Settings' in page.notice.text()


def test_latest_date_wins_and_prefills_new_event(window):
    w = window
    gate = Event()
    def delayed(day):
        gate.wait(2)
        return [Entry(str(day), day, day, 'All day', '')]
    w.calendar.service.agenda.side_effect = delayed
    w.navigate('Calendar')
    page = w.findChild(AgendaPanel)
    target = now_uk().date() + timedelta(days=10)
    page.picker.setDate(QDate(target))
    gate.set()
    page = wait_panel(w)
    assert str(target) in texts(page) and str(now_uk().date()) not in texts(page)
    dates = []
    def inspect():
        dialog = QApplication.activeModalWidget()
        if isinstance(dialog, EventDialog):
            dates.append(dialog.first.date().toPython())
            dialog.reject()
    QTimer.singleShot(40, inspect)
    w.new_button.click()
    assert dates == [target]
    page.view_today()
    assert str(now_uk().date()) in texts(wait_panel(w))


def test_cache_expiry_and_confirmed_save(window, monkeypatch):
    w = window
    w.navigate('Calendar')
    page = wait_panel(w)
    day = page.day
    stamp, events = w.agenda.cache[day]
    w.agenda.cache[day] = (stamp - timedelta(minutes=6), events)
    page.tick()
    assert 'Last known' in page.notice.text()
    page.reload()
    wait_panel(w)
    service = w.calendar.service
    assert service.agenda.call_count == 2
    monkeypatch.setattr(EventDialog, 'exec', lambda dialog: EventDialog.DialogCode.Rejected)
    w.open_tool('event')
    assert service.agenda.call_count == 2
    service.agenda.side_effect = lambda day: [Entry('New meeting', day, day, 'All day', '')]
    monkeypatch.setattr(EventDialog, 'exec', lambda dialog: EventDialog.DialogCode.Accepted)
    w.open_tool('event')
    assert 'New meeting' in texts(wait_panel(w))
    assert service.agenda.call_count == 3


@pytest.mark.parametrize('theme', THEMES)
def test_upcoming_layout_and_month_picker(window, theme):
    w = window
    w.change_theme(theme)
    def upcoming(day):
        return [Entry(title, day + timedelta(days=n), day + timedelta(days=n), 'All day', LINK)
                for n, title in [(2, 'University holiday'), (4, 'Day off')]]
    w.calendar.service.agenda.side_effect = upcoming
    w.set_home_section('agenda', True)
    w.render()
    panel = wait_panel(w)
    badges = panel.findChildren(QFrame, 'agendaBadge')
    assert len(badges) == 2 and badges[0].x() < badges[1].x()
    assert panel.findChild(QFrame, 'agendaRule').width() == 1
    w.resize(760, 500)
    w.navigate('Calendar')
    page = wait_panel(w)
    badges = page.findChildren(QFrame, 'agendaBadge')
    rule = page.findChild(QFrame, 'agendaRule')
    assert badges[0].geometry().bottom() < rule.y() < badges[1].y()
    field = page.picker
    original = field.date()
    calendar = field.calendarWidget()
    QTest.mouseClick(field, Qt.MouseButton.LeftButton, pos=QPoint(field.width()-10, field.height()//2))
    QTest.qWait(60)
    assert calendar.isVisible()
    assert calendar.firstDayOfWeek() == Qt.DayOfWeek.Monday
    buttons = {b.accessibleName(): b for b in calendar.findChildren(QToolButton)}
    QTest.mouseClick(buttons['Next month'], Qt.MouseButton.LeftButton)
    QApplication.processEvents()
    assert calendar.monthShown() == original.addMonths(1).month()
    assert field.date() == original
    QTest.mouseClick(buttons['Previous month'], Qt.MouseButton.LeftButton)
    assert calendar.monthShown() == original.month()
    QTest.keyClick(calendar, Qt.Key.Key_Escape)
    QTest.qWait(40)
    assert not calendar.isVisible() and field.date() == original
