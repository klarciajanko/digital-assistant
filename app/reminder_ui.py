"""Calendar notification controls and delivery while the main window is running."""
import json
from datetime import timedelta
from zoneinfo import ZoneInfoNotFoundError

from PySide6.QtCore import QObject, QTime, QTimer, Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QGridLayout, QFormLayout, QFrame, QHBoxLayout,
                               QLabel, QPushButton, QSystemTrayIcon, QTimeEdit)

from .agenda import now_uk
from .agenda_ui import expired
from .icons import icon
from .reminders import LEADS, due_events, notification_text, preferences


class DesktopReminders(QObject):
    changed = Signal()

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.store = window.store
        self.agenda = window.agenda
        self.prefs = preferences(self.store.data.get('desktop_reminders'))
        self.path = self.store.path.with_name('sent-reminders.json')
        self.sent = {}
        self.history_loaded = False
        self.message = ''
        self.last_status = ''
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip('Digital Assistant')
        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.dismiss)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.agenda.invalidated.connect(self.reset)
        self.configure()

    def configure(self):
        self.stop()
        self.message = ''
        if self.prefs['enabled']:
            self.timer.start(15000)
            QTimer.singleShot(0, self.tick)
        self.changed.emit()

    def stop(self):
        self.timer.stop()
        self.dismiss()

    def dismiss(self):
        self.hide_timer.stop()
        self.tray.hide()
        if self.last_status and self.window.status.text() == self.last_status:
            self.window.status.setText('Ready')
        self.last_status = ''

    def reset(self):
        self.dismiss()
        self.message = ''
        self.changed.emit()

    def deliver(self, text):
        if not (self.tray.isSystemTrayAvailable() and self.tray.supportsMessages()):
            return False
        self.tray.setIcon(icon('Calendar', self.store.data['theme'], 32))
        self.tray.show()
        self.tray.showMessage('Digital Assistant', text, QSystemTrayIcon.MessageIcon.Information, 12000)
        return True

    def notify(self, text):
        try:
            requested = self.deliver(text)
        except (RuntimeError, OSError):
            requested = False
        self.window.status.setTextFormat(Qt.TextFormat.PlainText)
        status = text if requested else 'Windows alerts unavailable · ' + text
        self.last_status = self.window.status.fontMetrics().elidedText(
            status, Qt.TextElideMode.ElideRight, max(250, self.window.available_width() - 20))
        self.window.status.setText(self.last_status)
        self.hide_timer.start(20000)
        self.message = ('Notification requested. If it did not appear, check Windows notifications and Do not disturb.'
                        if requested else 'Windows notifications unavailable. Check your notification settings.')
        self.changed.emit()

    def test_alert(self):
        self.notify('Test reminder · No calendar event was created.')

    def tick(self):
        if not self.timer.isActive() or not self.window.isVisible():
            return
        try:
            self.check(now_uk())
        except ZoneInfoNotFoundError:
            self.message = 'Reminders paused. Install tzdata from requirements.txt.'
            self.changed.emit()

    def check(self, now):
        calendar = self.agenda.calendar
        if calendar.busy or calendar.saving or calendar.reading or not self.agenda.connected():
            return
        day = now.date()
        self.agenda.refresh_today(day)
        cached = self.agenda.cache.get(day)
        if calendar.reading:
            return
        if not cached or day in self.agenda.failed or expired(cached[0]):
            self.message = 'Reminders paused until Calendar refreshes successfully.'
            self.changed.emit()
            return
        if self.message.startswith('Reminders paused'):
            self.message = ''
            self.changed.emit()
        # Retain only hashes of recent instance IDs and start times across restarts.
        if not self.history_loaded and self.path.exists():
            try:
                history = json.loads(self.path.read_text(encoding='utf-8'))
                if isinstance(history, dict):
                    self.sent = {k: v for k, v in history.items() if isinstance(v, str) and len(k) == 64}
            except (OSError, ValueError):
                self.message = 'Cannot read reminder history. Repeat alerts are possible.'
                self.changed.emit()
        self.history_loaded = True
        cutoff = (day - timedelta(days=1)).isoformat()
        previous_count = len(self.sent)
        self.sent = {k: v for k, v in self.sent.items() if v >= cutoff}
        due = due_events(cached[1], now, self.prefs, self.sent)
        if not due and previous_count == len(self.sent):
            return
        if due:
            self.sent.update(dict.fromkeys(due, day.isoformat()))
            self.notify(notification_text(list(due.values()), self.prefs['titles']))
        try:
            tmp = self.path.with_suffix('.tmp')
            tmp.write_text(json.dumps(self.sent), encoding='utf-8')
            tmp.replace(self.path)
        except OSError:
            self.message = 'Cannot save reminder history. Alerts may repeat after restart.'
            self.changed.emit()


class ReminderPanel(QFrame):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.setObjectName('panel')
        rows = QFormLayout(self)
        rows.setContentsMargins(16, 14, 16, 14)
        rows.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        prefs = manager.prefs
        self.enabled = QCheckBox('Remind me while Digital Assistant is open')
        self.enabled.setChecked(prefs['enabled'])
        rows.addRow(self.enabled)
        note = QLabel('Checks your primary calendar every five minutes, even on other pages. '
                      'Google’s own reminders are separate.')
        note.setWordWrap(True)
        note.setObjectName('muted')
        rows.addRow(note)
        self.leads = {}
        grid = QGridLayout()
        for index, (text, minutes) in enumerate(LEADS.items()):
            choice = QCheckBox(text)
            choice.setChecked(minutes in prefs['minutes'])
            self.leads[minutes] = choice
            grid.addWidget(choice, index // 2, index % 2)
        rows.addRow('Timed events', grid)
        self.all_day = QCheckBox('All-day events')
        self.all_day.setChecked(prefs['all_day'])
        self.clock = QTimeEdit(QTime.fromString(prefs['clock'], 'HH:mm'))
        self.clock.setDisplayFormat('HH:mm')
        self.clock.setAccessibleName('All-day reminder time in the UK')
        times = QHBoxLayout()
        times.addWidget(self.clock)
        times.addWidget(QLabel('UK time on the first day'))
        times.addStretch()
        rows.addRow(self.all_day, times)
        self.titles = QCheckBox('Show event names in desktop notifications')
        self.titles.setChecked(prefs['titles'])
        rows.addRow(self.titles)
        controls = QHBoxLayout()
        self.save = QPushButton('Save reminders')
        self.save.setObjectName('primary')
        self.save.clicked.connect(self.apply)
        self.test = QPushButton('Test notification')
        self.test.clicked.connect(manager.test_alert)
        controls.addWidget(self.save)
        controls.addWidget(self.test)
        controls.addStretch()
        rows.addRow(controls)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setObjectName('muted')
        rows.addRow(self.status)
        self.enabled.toggled.connect(self.controls)
        self.all_day.toggled.connect(self.controls)
        self.titles.toggled.connect(self.refresh)
        self.clock.timeChanged.connect(self.refresh)
        for choice in self.leads.values():
            choice.toggled.connect(self.refresh)
        manager.changed.connect(self.refresh)
        self.controls()

    def controls(self):
        enabled = self.enabled.isChecked()
        for widget in (*self.leads.values(), self.all_day, self.titles):
            widget.setEnabled(enabled)
        self.clock.setEnabled(enabled and self.all_day.isChecked())
        self.refresh()

    def options(self):
        return dict(self.manager.prefs, enabled=self.enabled.isChecked(),
                    minutes=[m for m, c in self.leads.items() if c.isChecked()],
                    all_day=self.all_day.isChecked(), clock=self.clock.time().toString('HH:mm'),
                    titles=self.titles.isChecked())

    def apply(self):
        options = self.options()
        try:
            self.manager.store.set_reminders(options)
        except (OSError, ValueError):
            self.status.setText('Could not save reminders. Previous settings remain active.')
            return
        self.manager.prefs = options
        self.manager.configure()

    def refresh(self):
        manager = self.manager
        state = 'Desktop reminders are off.'
        if manager.prefs['enabled']:
            state = ('Desktop reminders are on.' if manager.agenda.connected()
                     else 'Connect Google Calendar to receive reminders.')
        if self.options() != manager.prefs:
            state = 'Save to apply these changes.'
        self.status.setText((state + ' ' + manager.message).strip())
