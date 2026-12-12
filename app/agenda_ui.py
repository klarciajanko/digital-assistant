"""Shared in-memory agenda and compact Qt views for Calendar and Home."""
from threading import Thread
from zoneinfo import ZoneInfoNotFoundError

from PySide6.QtCore import QObject, QDate, QTimer, Qt, Signal, Slot
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel,
                               QPushButton, QSizePolicy, QVBoxLayout)

from .actions import ACTIONS
from .agenda import now_uk
from .calendar_service import CalendarError
from .calendar_picker import CalendarDateEdit


class Agenda(QObject):
    updated = Signal()
    finished = Signal(object, object, str)
    invalidated = Signal()

    def __init__(self, calendar):
        super().__init__(calendar)
        self.calendar = calendar
        self.cache = {}
        self.failed = set()
        self.selected = None
        self.wanted = None
        self.background = False
        self.attempts = {}
        self.error = ''
        self.finished.connect(self.complete)
        calendar.changed.connect(self.clear)

    def clear(self):
        self.cache.clear()
        self.failed.clear()
        self.attempts.clear()
        self.error = ''
        self.invalidated.emit()

    def connected(self):
        return self.calendar.service.tokens.path.is_file()

    def refresh_due(self, day):
        """Rate-limit automatic retries, including after an unsuccessful fetch."""
        if self.calendar.busy or self.calendar.reading or self.calendar.saving or not self.connected():
            return False
        cached = self.cache.get(day)
        if cached and day not in self.failed:
            return expired(cached[0])
        return day not in self.attempts or expired(self.attempts[day])

    def refresh_today(self, day):
        if self.refresh_due(day):
            self.background = True
            self._start(day)

    def request(self, day, force=False):
        self.wanted = day
        self.error = ''
        self.background = False
        connected = self.connected()
        if not connected:
            self.cache.clear()
            self.failed.clear()
        if not connected or self.calendar.busy or self.calendar.reading or self.calendar.saving:
            self.updated.emit()
            return
        cached = self.cache.get(day)
        if not force and day not in self.failed and cached and not expired(cached[0]):
            self.updated.emit()
            return
        self._start(day)

    def _start(self, day):
        self.calendar.reading = True
        self.calendar.activity_changed.emit()
        if not self.background or self.wanted == day:
            self.updated.emit()
        Thread(target=self._read, args=(day,), daemon=True).start()

    def _read(self, day):
        error, events = '', []
        try:
            events = self.calendar.service.agenda(day)
        except CalendarError as exc:
            error = str(exc)
        except Exception:
            error = 'Could not load events. Check Calendar access in Settings.'
        try:
            self.finished.emit(day, events, error)
        except RuntimeError:
            pass  # Window closed.

    @Slot(object, object, str)
    def complete(self, day, events, error):
        self.calendar.reading = False
        self.calendar.activity_changed.emit()
        self.attempts[day] = now_uk()
        for key in list(self.attempts):
            if key not in (now_uk().date(), self.selected, self.wanted):
                del self.attempts[key]
        if error and day in self.cache:
            self.failed.add(day)
        if not error and self.connected():
            self.failed.discard(day)
            self.cache[day] = (now_uk(), events)
            # Keep only the current Home and Calendar windows.
            for key in list(self.cache):
                if key not in (now_uk().date(), self.selected, self.wanted):
                    del self.cache[key]
                    self.failed.discard(key)
        background = self.background
        self.background = False
        if self.wanted != day:
            if background:
                return
            self.request(self.wanted)
            return
        self.error = error
        self.updated.emit()


def expired(stamp):
    # Elapsed time also needs to be correct across the autumn clock change.
    return not 0 <= now_uk().timestamp() - stamp.timestamp() < 300


def label(text, style=''):
    widget = QLabel()
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setText(text)
    widget.setObjectName(style)
    widget.setWordWrap(True)
    return widget


def action(text, callback):
    button = QPushButton(text)
    button.setObjectName('link')
    button.clicked.connect(callback)
    return button


class AgendaPanel(QFrame):
    def __init__(self, window, compact=False):
        super().__init__()
        self.window = window
        self.model = window.agenda
        self.compact = compact
        self.setObjectName('widgetPanel')
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 10, 16, 12)
        try:
            today = now_uk().date()
        except ZoneInfoNotFoundError:
            outer.addWidget(label('Install tzdata from requirements.txt to display UK calendar dates.'))
            return
        self.day = today if compact else self.model.selected or today
        self.today = today
        bar = QHBoxLayout()
        outer.addLayout(bar)
        self.stamp = label('', 'agendaMeta')
        self.stamp.setWordWrap(False)
        if compact:
            bar.addWidget(label('Your day', 'section'))
            bar.addStretch()
            bar.addWidget(action('View calendar', self.view_today))
        else:
            self.picker = CalendarDateEdit(window.store.data['theme'])
            self.picker.setDate(QDate(self.day))
            self.picker.setAccessibleName('Agenda date')
            self.picker.setDateRange(QDate(1900, 1, 1), QDate(9998, 12, 31))
            self.picker.dateChanged.connect(self.change_date)
            bar.addWidget(self.picker)
            bar.addWidget(action('Today', self.view_today))
            bar.addStretch()
        self.refresh = action('Refresh', lambda: self.model.request(self.day, True))
        bar.addWidget(self.refresh)
        self.stamp.setText('Updated 00:00')
        if bar.minimumSize().width() + self.stamp.sizeHint().width() + 48 <= window.available_width():
            bar.insertWidget(1 if compact else bar.count() - 1, self.stamp)
        else:
            outer.addWidget(self.stamp)
        self.notice = label('', 'muted')
        outer.addWidget(self.notice)
        self.listing = QVBoxLayout()
        self.listing.setSpacing(10)
        outer.addLayout(self.listing)
        self.model.updated.connect(self.draw)
        self.model.invalidated.connect(self.reload)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(60000)
        self.reload()

    def tick(self):
        today = now_uk().date()
        if today != self.today:
            self.today = today
            if self.compact or self.model.selected is None:
                if self.compact:
                    self.change_date(QDate(today))
                else:
                    self.view_today()
            else:
                self.draw()
        else:
            self.show_status()
            if self.isVisible() and self.model.refresh_due(self.day):
                self.reload()

    def view_today(self):
        self.model.selected = None
        if self.compact:
            self.window.navigate('Calendar')
        else:
            self.picker.setDate(QDate(now_uk().date()))

    def change_date(self, value):
        self.day = value.toPython()
        if not self.compact:
            self.model.selected = self.day if self.day != now_uk().date() else None
        self.reload()

    def reload(self):
        self.model.request(self.day)

    def show_status(self):
        cached = self.model.cache.get(self.day)
        calendar = self.model.calendar
        self.stamp.hide()
        self.refresh.setEnabled(self.model.connected() and not (calendar.reading or calendar.busy))
        if calendar.busy:
            text = 'Waiting for Calendar connection…'
        elif not self.model.connected():
            text = 'Connect Google Calendar in Settings to see your events.'
        else:
            text = 'Loading events…' if calendar.reading else self.model.error
            if cached:
                stamp = cached[0]
                stale = self.model.error or expired(stamp)
                if stale:
                    text = (text + f'  Last known schedule · {stamp:%d %b, %H:%M} UK').strip()
                elif not text:
                    self.stamp.setText(f'Updated {stamp:%H:%M}')
                    self.stamp.show()
        self.notice.setText(text)
        self.notice.setVisible(bool(text))

    def draw(self):
        self.window.clear(self.listing)
        self.show_status()
        if not self.model.connected():
            if not self.model.calendar.busy:
                self.listing.addWidget(action('Open Settings', lambda: self.window.navigate('Settings')))
            return
        cached = self.model.cache.get(self.day)
        if not cached:
            return
        events = cached[1]
        first = [e for e in events if e.first <= self.day]
        later = [e for e in events if e.first > self.day]
        heading = 'Today' if self.day == now_uk().date() else self.day.strftime('%A %d %B')
        if self.compact and not first:
            if not later:
                self.listing.addWidget(label('No events today or in the next 7 days.', 'muted'))
                return
            self.group(self.listing, 'No events today  ·  Coming up in the next 7 days', later, True)
        elif self.compact and not later:
            self.group(self.listing, heading, first, False)
        elif self.compact and self.window.available_width() >= 750:
            columns = QHBoxLayout()
            columns.setSpacing(20)
            self.listing.addLayout(columns)
            left, right = QVBoxLayout(), QVBoxLayout()
            columns.addLayout(left, 1)
            columns.addLayout(right, 1)
            self.group(left, heading, first, False)
            self.group(right, 'Next 7 days', later, True)
            left.addStretch()
            right.addStretch()
        else:
            self.group(self.listing, heading, first, False)
            self.group(self.listing, 'Next 7 days', later, True)

    def group(self, layout, title, events, upcoming):
        layout.addWidget(label(title, 'tiletitle' if self.compact else 'section'))
        if not events:
            layout.addWidget(label('No events scheduled.', 'muted'))
            return
        across = self.compact and layout is self.listing and self.window.available_width() >= 750
        if across:
            columns = QHBoxLayout()
            columns.setSpacing(16)
            layout.addLayout(columns)
        for index, event in enumerate(events[:2] if self.compact else events):
            if index:
                rule = QFrame()
                rule.setObjectName('agendaRule')
                if across:
                    rule.setFixedWidth(1)
                    columns.addWidget(rule)
                else:
                    rule.setFixedHeight(1)
                    layout.addWidget(rule)
            if across:
                columns.addLayout(self.event_row(event, upcoming), 1)
            else:
                layout.addLayout(self.event_row(event, upcoming))
        if self.compact and len(events) > 2:
            layout.addWidget(action(f'View {len(events) - 2} more', self.view_today))

    def event_row(self, event, upcoming):
        row = QHBoxLayout()
        row.setContentsMargins(0, 3, 0, 3)
        row.setSpacing(12)
        marker = QFrame()
        if upcoming:
            marker.setObjectName('agendaBadge')
            marker.setFixedSize(46, 46)
            badge = QVBoxLayout(marker)
            badge.setContentsMargins(0, 3, 0, 3)
            badge.setSpacing(0)
            for text, style in [(str(event.first.day), 'agendaNumber'),
                                (event.first.strftime('%b').upper(), 'agendaMonth')]:
                part = label(text, style)
                part.setAlignment(Qt.AlignmentFlag.AlignCenter)
                badge.addWidget(part)
        else:
            marker.setObjectName('agendaMark')
            marker.setFixedSize(4, 36)
        row.addWidget(marker)
        details = QVBoxLayout()
        details.setSpacing(2)
        timing = event.timing
        if upcoming:
            timing = f'{event.first:%A}  ·  {timing}'
        for text, style in [(event.title, 'agendaTitle'), (timing, 'agendaMeta')]:
            field = label(text, style)
            field.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            details.addWidget(field)
        row.addLayout(details, 1)
        if event.link:
            link = action('Open', lambda checked=False: self.open_event(event.link))
            link.setAccessibleName('Open in Google Calendar ' + event.title)
            row.addWidget(link)
        return row

    def open_event(self, url):
        try:
            ACTIONS['Website'].execute(url)
        except (ValueError, RuntimeError, OSError):
            self.window.status.setText('Could not open Google Calendar in your browser.')
