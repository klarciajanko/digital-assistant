"""Calendar event editor and reusable preset editor."""
from datetime import datetime, timedelta
from threading import Thread
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from PySide6.QtCore import Qt, QTime, QDate, Signal, Slot
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QLabel, QComboBox, QCheckBox, QTimeEdit, QDateEdit, QPlainTextEdit, QPushButton,
    QSpinBox, QWidget, QScrollArea, QStackedWidget)

from .calendar_events import PRESETS, REPEATS, REMINDERS, defaults, build_event, ZONE
from .calendar_service import CalendarError
from .calendar_picker import CalendarDateEdit


class EventAction(QPushButton):
    def mouseDoubleClickEvent(self, event):
        # A double-click on Review must not also activate Save in the same spot.
        if self.property('reviewing'):
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)


class EventDialog(QDialog):
    finished_save = Signal(bool, str)

    def __init__(self, parent, editing=False):
        super().__init__(parent)
        self.store = parent.store
        self.controller = parent.calendar
        self.editing = editing
        self.saving = False
        self.setWindowTitle('Calendar preset defaults' if editing else 'New event')
        outer = QVBoxLayout(self)
        self.heading = QLabel('Edit one preset at a time')
        self.heading.setObjectName('section')
        outer.addWidget(self.heading)
        self.stack = QStackedWidget()
        outer.addWidget(self.stack)
        self.history = []
        rows = self.page()
        self.preset = QComboBox()
        self.preset.addItems(PRESETS.keys())
        rows.addRow('Preset', self.preset)
        self.title = QLineEdit()
        self.title.setPlaceholderText('Event name')
        rows.addRow('Name', self.title)
        if not editing:
            self.summary = QLabel()
            self.summary.setWordWrap(True)
            self.summary.setObjectName('muted')
            rows.addRow(self.summary)
            rows = self.page()
        self.all_day = QCheckBox('All day')
        rows.addRow(self.all_day)
        self.days = QSpinBox()
        self.days.setRange(1, 366)
        self.relative = QCheckBox('Next hour, for one hour')
        self.first, self.last = (QDateEdit(), QDateEdit()) if editing else (
            CalendarDateEdit(self.store.data['theme']), CalendarDateEdit(self.store.data['theme']))
        self.start, self.end = QTimeEdit(), QTimeEdit()
        if editing:
            rows.addRow('Days', self.days)
            rows.addRow(self.relative)
        for caption, day, clock in [('Start', self.first, self.start), ('End', self.last, self.end)]:
            line = QHBoxLayout()
            if not editing:
                day.setAccessibleName(caption + ' date')
                line.addWidget(day)
            clock.setDisplayFormat('HH:mm')
            clock.setAccessibleName(caption + ' time')
            line.addWidget(clock)
            rows.addRow(caption, line)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        rows.addRow(self.hint)
        if not editing:
            self.more = QPushButton('Repeat, reminder, location or description…')
            self.more.setObjectName('link')
            self.more.setAutoDefault(False)
            self.more.clicked.connect(self.open_options)
            rows.addRow(self.more)
            options = self.page()
        else:
            options = rows
        self.repeat, self.reminder = QComboBox(), QComboBox()
        self.repeat.addItems(REPEATS)
        self.reminder.addItems(REMINDERS.keys())
        options.addRow('Repeat', self.repeat)
        options.addRow('Reminder', self.reminder)
        self.location, self.description = QLineEdit(), QPlainTextEdit()
        if not editing:
            self.description.setFixedHeight(66)
            options.addRow('Location', self.location)
            options.addRow('Description', self.description)
            review = self.page()
            self.review = QLabel()
            self.review.setTextFormat(Qt.TextFormat.PlainText)
            self.review.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.review.setWordWrap(True)
            review.addRow(self.review)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        outer.addWidget(self.status)
        buttons = QHBoxLayout()
        outer.addLayout(buttons)
        self.cancel = QPushButton('Cancel')
        self.submit = EventAction('Save default' if editing else 'Continue')
        self.submit.setObjectName('primary')
        self.cancel.setAutoDefault(False)
        if not editing:
            self.back = QPushButton('Back')
            self.back.setAutoDefault(False)
            self.back.clicked.connect(self.go_back)
            buttons.addWidget(self.back)
        buttons.addStretch()
        buttons.addWidget(self.cancel)
        buttons.addWidget(self.submit)
        self.cancel.clicked.connect(self.reject)
        self.submit.clicked.connect(self.preview)
        self.finished_save.connect(self.complete)
        self.preset.currentTextChanged.connect(self.apply_preset)
        self.all_day.toggled.connect(self.update_fields)
        self.relative.toggled.connect(self.update_fields)
        self.repeat.currentTextChanged.connect(self.update_fields)
        self.first.dateChanged.connect(self.shift_end)
        self.start.timeChanged.connect(self.shift_time)
        self.apply_preset(self.preset.currentText())
        height = 565 if editing else 340
        self.resize(460, min(height, self.screen().availableGeometry().height() - 60))
        if not editing:
            self.show_stage(0)

    def page(self):
        area = QScrollArea()
        area.setWidgetResizable(True)
        content = QWidget()
        area.setWidget(content)
        self.stack.addWidget(area)
        return QFormLayout(content)

    def show_stage(self, index):
        self.stack.setCurrentIndex(index)
        self.heading.setText(('1 of 3   What’s the event?', '2 of 3   When is it?',
                              '2 of 3   Optional details', '3 of 3   Review event')[index])
        self.back.setVisible(bool(self.history))
        self.submit.setText(('Continue', 'Review event', 'Review event', 'Save to Google Calendar')[index])
        self.submit.setProperty('reviewing', index == 3)
        self.submit.setAutoDefault(index != 3)
        self.submit.setDefault(index != 3)
        if self.submit.isEnabled():
            self.status.clear()
        (self.preset, self.first, self.repeat, self.back)[index].setFocus()

    def advance(self, index):
        self.history.append(self.stack.currentIndex())
        self.show_stage(index)

    def go_back(self):
        if self.history and not self.saving:
            self.show_stage(self.history.pop())

    def open_options(self):
        try:
            self.payload()
        except ValueError as error:
            self.status.setText(str(error))
            return
        self.advance(2)

    def shift_end(self, day):
        if hasattr(self, 'previous'):
            self.last.setDate(self.last.date().addDays(self.previous.daysTo(day)))
        self.previous = day

    def shift_time(self, clock):
        if not self.editing and self.relative.isChecked():
            self.end.setTime(clock.addSecs(3600))
            self.last.setDate(self.first.date().addDays(int(clock.hour() == 23)))

    def apply_preset(self, name):
        p = defaults(self.store.data.get('event_presets'), name)
        if self.editing or not self.title.isModified():
            self.title.setText(p['title'])
        self.all_day.setChecked(p['all_day'])
        self.relative.setChecked(not p['start'])
        self.days.setValue(p['days'])
        self.repeat.setCurrentText(p['repeat'])
        self.reminder.setCurrentText(p['reminder'])
        try:
            now = datetime.now(ZoneInfo(ZONE))
        except ZoneInfoNotFoundError:
            self.status.setText('Install tzdata from requirements.txt to use Calendar.')
            self.submit.setEnabled(False)
            return
        upcoming = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
        day = now if p['all_day'] or p['start'] else upcoming
        if not hasattr(self, 'previous'):
            self.first.setDate(QDate(day.year, day.month, day.day))
        self.start.setTime(QTime.fromString(p['start'], 'HH:mm') if p['start'] else QTime(upcoming.hour, 0))
        self.end.setTime(QTime.fromString(p['end'], 'HH:mm') if p['end'] else self.start.time().addSecs(3600))
        offset = p['days'] - 1 if p['all_day'] else int(self.end.time() < self.start.time())
        self.last.setDate(self.first.date().addDays(offset))
        if not self.editing:
            if p['all_day']:
                timing = 'All day' if p['days'] == 1 else f"{p['days']} full days"
            elif p['start']:
                timing = f"{p['start']} – {p['end']} UK time"
            else:
                timing = 'One hour'
            if p['repeat'] != 'None':
                timing += ' · Repeats ' + p['repeat'].lower()
            self.summary.setText('Preset defaults · ' + timing)
        self.update_fields()

    def update_fields(self):
        all_day = self.all_day.isChecked()
        self.days.setEnabled(all_day)
        self.relative.setVisible(self.editing and not all_day)
        for clock in (self.start, self.end):
            clock.setVisible(self.editing or not all_day)
            clock.setEnabled(not all_day and not (self.editing and self.relative.isChecked()))
        text = 'End date included.' if all_day else 'Times shown in UK local time.'
        if self.repeat.currentIndex():
            text += ' Repeats ' + self.repeat.currentText().lower() + ' until cancelled.'
        self.hint.setText(text)

    def save_default(self):
        def clock(field):
            return '' if self.relative.isChecked() else field.time().toString('HH:mm')
        if not self.all_day.isChecked() and not self.relative.isChecked() and self.start.time() == self.end.time():
            raise ValueError('Choose different start and end times.')
        self.store.save_event_preset(self.preset.currentText(), dict(
            title=self.title.text().strip(), all_day=self.all_day.isChecked(), days=self.days.value(),
            start=clock(self.start), end=clock(self.end), repeat=self.repeat.currentText(),
            reminder=self.reminder.currentText()))
        self.accept()

    def payload(self):
        times = () if self.all_day.isChecked() else (self.start.time().toPython(), self.end.time().toPython())
        return build_event(self.title.text(), self.first.date().toPython(), self.last.date().toPython(),
                           *times, repeat=self.repeat.currentText(), reminder=self.reminder.currentText(),
                           location=self.location.text(), description=self.description.toPlainText())

    def preview(self):
        if self.saving:
            return
        try:
            if self.editing:
                self.save_default()
                return
            if self.stack.currentIndex() == 0:
                if not self.title.text().strip():
                    self.title.setFocus()
                    raise ValueError('Enter an event name.')
                self.advance(1)
                return
            body = self.payload()
        except (ValueError, OSError) as error:
            self.status.setText(str(error))
            return
        if self.stack.currentIndex() != 3:
            self.show_review(body)
            return
        if self.controller.busy or self.controller.reading:
            self.status.setText('Wait for Calendar to finish loading, then try again.')
            return
        if not self.controller.service.tokens.path.is_file():
            self.status.setText('Open Settings and choose Enable event creation first.')
            return
        self.saving = True
        self.controller.saving = True
        self.setEnabled(False)
        self.status.setText('Checking and saving…')
        Thread(target=self.send, args=(body,), daemon=True).start()

    def show_review(self, body):
        def stamp(day, clock):
            return day.text() + ('' if self.all_day.isChecked() else '  ' + clock.text())

        lines = [body['summary'], 'Primary Google Calendar', '',
                 'Start   ' + stamp(self.first, self.start),
                 'End     ' + stamp(self.last, self.end),
                 ('All day. ' if self.all_day.isChecked() else '') + self.hint.text(),
                 'Reminder   ' + self.reminder.currentText()]
        if 'location' in body:
            lines.append('Location   ' + body['location'])
        if 'description' in body:
            lines.extend(['', body['description']])
        self.review.setText('\n'.join(lines))
        self.advance(3)

    def send(self, body):
        try:
            message = self.controller.service.create(body)
        except CalendarError as error:
            self.finished_save.emit(False, str(error))
        except Exception:
            self.finished_save.emit(False, 'Save unconfirmed. Check Google Calendar before retrying.')
        else:
            self.finished_save.emit(True, message)

    @Slot(bool, str)
    def complete(self, ok, message):
        self.saving = False
        self.controller.saving = False
        self.setEnabled(True)
        self.status.setText(message)
        if ok:
            self.parent().status.setText(message)
            self.accept()

    def reject(self):
        if not self.saving:
            super().reject()
