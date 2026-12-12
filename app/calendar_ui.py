"""Keep the job alive when Settings is rebuilt or the user changes page."""
from threading import Thread

from PySide6.QtCore import QObject, Signal, Slot, Qt
from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton

from .calendar_service import CalendarError, CalendarService


class CalendarController(QObject):
    finished = Signal(str)
    changed = Signal()
    activity_changed = Signal()

    def __init__(self, directory, parent):
        super().__init__(parent)
        self.service = CalendarService(directory)
        self.busy = False
        self.reading = False
        self.saving = False
        self.message = ''
        self.finished.connect(self.complete)

    def start(self, action):
        if self.busy or self.reading:
            return
        if action in ('connect', 'write') and not self.service.client.is_file():
            self.complete(f'Save the Desktop app OAuth file as {self.service.client}, then click Connect.')
            return
        self.busy = True
        self.message = {'connect': 'Choose your personal account in the browser. Sign-in times out after two minutes.',
                        'write': 'Choose your personal account and review event permissions in the browser.',
                        'check': 'Checking access…', 'disconnect': 'Removing local sign-in…'}[action]
        self.changed.emit()
        Thread(target=self._run, args=(action,), daemon=True).start()

    def _run(self, action):
        try:
            if action == 'disconnect':
                message = self.service.disconnect()
            elif action == 'write':
                message = self.service.check(connect=True, write=True)
            else:
                message = self.service.check(connect=action == 'connect')
        except CalendarError as error:
            message = str(error)
        except ImportError:
            message = 'Install the packages in requirements.txt to enable Calendar.'
        except OSError:
            message = 'Check Windows credential folder permissions and browser availability.'
        except Exception:
            # OAuth exceptions can contain secrets. Never display their raw text.
            message = 'Calendar request failed. Check your desktop client and Google test user, then retry.'
        try:
            self.finished.emit(message)
        except RuntimeError:
            pass  # The window closed during sign-in.

    @Slot(str)
    def complete(self, message):
        self.busy = False
        self.message = message
        self.changed.emit()


class CalendarPanel(QFrame):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setObjectName('panel')
        layout = QVBoxLayout(self)
        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.status)
        row = QHBoxLayout()
        layout.addLayout(row)
        self.buttons = {}
        for action, title in [('connect', 'Connect'), ('check', 'Check access'), ('disconnect', 'Disconnect')]:
            button = QPushButton(title)
            button.clicked.connect(lambda checked=False, key=action: controller.start(key))
            row.addWidget(button)
            self.buttons[action] = button
        row.addStretch()
        hint = QLabel('Event creation requires read and edit access to events on calendars you own. '
                      'Digital Assistant creates events only on your primary calendar.')
        hint.setWordWrap(True)
        layout.addWidget(hint)
        enable = QPushButton('Enable event creation')
        enable.setToolTip('Sign in to grant read and edit access to events on calendars you own')
        enable.clicked.connect(lambda: controller.start('write'))
        layout.addWidget(enable)
        self.buttons['write'] = enable
        self.buttons['disconnect'].setToolTip('Remove the saved sign-in from this PC only')
        controller.changed.connect(self.refresh)
        controller.activity_changed.connect(self.refresh)
        self.refresh()

    @Slot()
    def refresh(self):
        saved = self.controller.service.tokens.path.is_file()
        default = 'Sign-in saved. Check access to verify it.' if saved else 'Disconnected. Connect to check your primary calendar.'
        self.status.setText('Loading agenda…' if self.controller.reading else self.controller.message or default)
        self.buttons['connect'].setText('Reconnect read-only' if saved else 'Connect read-only')
        for key, button in self.buttons.items():
            button.setEnabled(not self.controller.busy and not self.controller.reading
                              and (saved or key in ('connect', 'write')))
