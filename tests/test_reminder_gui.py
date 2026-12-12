import os
from datetime import timedelta
from unittest.mock import Mock

import pytest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from app.agenda import Entry, now_uk
from app.agenda_ui import AgendaPanel
from app.calendar_service import CalendarError
from app.reminder_ui import DesktopReminders, ReminderPanel
from app.reminders import DEFAULTS
from app.storage import Store
from app.theme import THEMES
from app.ui import MainWindow

real_delivery = DesktopReminders.deliver


@pytest.fixture
def window(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    app.setStyle('Fusion')
    monkeypatch.setattr(DesktopReminders, 'deliver', Mock(return_value=True))
    w = MainWindow(Store(tmp_path/'settings.json'))
    monkeypatch.setattr(w.calendar.service, 'agenda', Mock(return_value=[]))
    path = w.calendar.service.tokens.path
    path.parent.mkdir()
    path.write_bytes(b'dummy')
    w.show()
    app.processEvents()
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


def settle(w):
    for _ in range(100):
        QTest.qWait(10)
        if not w.calendar.reading:
            break
    assert not w.calendar.reading


@pytest.mark.parametrize('theme', THEMES)
def test_enable_test_and_disable(window, theme):
    w = window
    w.resize(760, 500)
    w.change_theme(theme)
    w.navigate('Settings')
    settle(w)
    panel = w.findChild(ReminderPanel)
    assert not w.reminders.timer.isActive() and not panel.titles.isChecked()
    panel.test.click()
    assert 'Test reminder' in w.reminders.deliver.call_args.args[0]
    w.calendar.service.agenda.assert_not_called()
    panel.enabled.click()
    panel.leads[10].click()
    panel.leads[0].click()
    panel.leads[5].click()
    assert 'Save to apply' in panel.status.text()
    panel.save.click()
    settle(w)
    assert w.reminders.timer.isActive()
    assert Store(w.store.path).data['desktop_reminders']['minutes'] == [0, 5]
    assert w.calendar.service.agenda.call_count == 1
    panel.enabled.click()
    panel.save.click()
    assert not w.reminders.timer.isActive()


def test_duplicate_after_restart_and_stale_data(window):
    w = window
    m = w.reminders
    now = now_uk()
    day = now.date()
    item = Entry('Private title', day, day, '', '', 'private-id', now + timedelta(minutes=10))
    m.prefs = dict(DEFAULTS, enabled=True)
    w.agenda.cache[day] = (now, [item])
    m.check(now)
    m.check(now)
    m.deliver.assert_called_once()
    assert 'Private title' not in m.deliver.call_args.args[0]
    assert 'Private title' not in m.path.read_text() and 'private-id' not in m.path.read_text()
    other = DesktopReminders(w)
    other.prefs = m.prefs
    other.check(now)
    m.deliver.assert_called_once()
    w.agenda.cache[day] = (now - timedelta(minutes=6), [item])
    w.calendar.service.agenda.side_effect = CalendarError('Offline')
    other.check(now)
    settle(w)
    other.check(now)
    assert 'paused' in other.message
    m.deliver.assert_called_once()
    w.calendar.service.agenda.assert_called_once()


def test_background_read_keeps_selected_date_and_stops_on_close(window):
    w = window
    day = now_uk().date() + timedelta(days=21)
    w.agenda.selected = day
    w.navigate('Calendar')
    settle(w)
    w.reminders.prefs = dict(DEFAULTS, enabled=True)
    w.reminders.configure()
    settle(w)
    assert w.agenda.wanted == day and day in w.agenda.cache and now_uk().date() in w.agenda.cache
    w.close()
    assert not w.reminders.timer.isActive()


def test_unsupported_notifications(window):
    window.reminders.deliver.return_value = False
    window.reminders.test_alert()
    assert 'unavailable' in window.reminders.message and 'Test reminder' in window.status.text()


def test_disconnected_no_calendar_reads(window):
    w = window
    w.calendar.service.disconnect()
    w.reminders.prefs = dict(DEFAULTS, enabled=True)
    w.reminders.configure()
    settle(w)
    w.calendar.service.agenda.assert_not_called()
    w.reminders.deliver.assert_not_called()


def test_cache_refreshes_only_when_due(window):
    w = window
    w.navigate('Calendar')
    settle(w)
    page = w.findChild(AgendaPanel)
    page.tick()
    assert w.calendar.service.agenda.call_count == 1
    day = page.day
    w.agenda.cache[day] = (now_uk() - timedelta(minutes=6), [])
    page.tick()
    settle(w)
    assert w.calendar.service.agenda.call_count == 2
    page.tick()
    assert w.calendar.service.agenda.call_count == 2


def test_windows_delivery_boundary(window, monkeypatch):
    manager = window.reminders
    tray = Mock()
    tray.isSystemTrayAvailable.return_value = True
    tray.supportsMessages.return_value = True
    monkeypatch.setattr(manager, 'tray', tray)
    assert real_delivery(manager, 'Sample reminder')
    tray.showMessage.assert_called_once()
    assert tray.showMessage.call_args.args[:2] == ('Digital Assistant', 'Sample reminder')
    tray.supportsMessages.return_value = False
    assert not real_delivery(manager, 'Unavailable')
    tray.showMessage.assert_called_once()
