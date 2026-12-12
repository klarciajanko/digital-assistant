from pathlib import Path
from threading import Thread

from PySide6.QtCore import QObject, Qt, Signal, Slot
from PySide6.QtWidgets import (QAbstractItemView, QFileDialog, QFrame, QHBoxLayout,
                               QHeaderView, QLabel, QPushButton, QSizePolicy, QTableWidget,
                               QTableWidgetItem, QVBoxLayout)

from .git_dashboard import scan
from .workspaces import launch_resource


class GitDashboard(QObject):
    changed = Signal()
    finished = Signal(object, str)

    def __init__(self, window):
        super().__init__(window)
        self.store = window.store
        saved = self.store.data.get('projects_folder')
        self.root = Path(saved) if isinstance(saved, str) and Path(saved).is_absolute() else Path(r'C:\Personal-projects')
        self.repos = []
        self.selection = None
        self.busy = False
        self.message = 'Scan the projects folder to see your repositories.'
        self.finished.connect(self.complete)

    def start(self):
        if self.busy:
            return
        self.busy = True
        self.message = 'Scanning local repositories…'
        self.changed.emit()
        Thread(target=self._scan, args=(self.root,), daemon=True).start()

    def _scan(self, root):
        try:
            repos, skipped = scan(root)
            if len(repos) == 1:
                message = '1 repository found.'
            elif repos:
                message = f'{len(repos)} repositories found.'
            else:
                message = 'No repositories found in this folder.'
            if skipped:
                message += f' Skipped {skipped} inaccessible folders.'
        except (ValueError, OSError) as exc:
            repos, message = [], str(exc)
        try:
            self.finished.emit(repos, message)
        except RuntimeError:
            pass  # Window closed.

    @Slot(object, str)
    def complete(self, repos, message):
        self.repos, self.message, self.busy = repos, message, False
        self.changed.emit()


class DeveloperPanel(QFrame):
    def __init__(self, window):
        super().__init__()
        self.model = window.git_dashboard
        self.setObjectName('widgetPanel')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        bar = QHBoxLayout()
        layout.addLayout(bar)
        title = QLabel('Repositories')
        title.setObjectName('section')
        narrow = window.available_width() < 650
        if narrow:
            layout.insertWidget(0, title)
        else:
            bar.addWidget(title, 1)
        self.choose = QPushButton('Choose folder')
        self.choose.clicked.connect(self.choose_folder)
        bar.addWidget(self.choose)
        self.refresh = QPushButton('Scan folder')
        self.refresh.setObjectName('primary')
        self.refresh.clicked.connect(self.model.start)
        bar.addWidget(self.refresh)
        self.folder = self.label(layout)
        self.message = self.label(layout)
        self.table = QTableWidget(0, 3)
        self.table.setObjectName('repositories')
        self.table.setAccessibleName('Git repositories')
        self.table.setHorizontalHeaderLabels(['Repository', 'Branch', 'Changes'])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.itemSelectionChanged.connect(self.select)
        layout.addWidget(self.table)
        self.detail = self.label(layout)
        actions = QHBoxLayout()
        layout.addLayout(actions)
        self.code = QPushButton('Open in VS Code')
        self.github = QPushButton('Open on GitHub')
        for button, kind in [(self.code, 'VS Code project'), (self.github, 'Website')]:
            button.clicked.connect(lambda checked=False, k=kind: self.launch(k))
            actions.addWidget(button)
        actions.addStretch()
        self.model.changed.connect(self.draw)
        self.draw()

    def label(self, layout):
        label = QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        layout.addWidget(label)
        return label

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, 'Choose projects folder', str(self.model.root))
        if folder:
            try:
                self.model.store.set_projects_folder(folder)
            except (OSError, ValueError):
                self.message.setText('Could not save the folder. Check the folder and settings permissions.')
                return
            self.model.root = Path(folder)
            self.model.repos = []
            self.model.start()

    def draw(self):
        m = self.model
        self.folder.setText(str(m.root))
        self.message.setText(m.message)
        self.refresh.setEnabled(not m.busy)
        self.choose.setEnabled(not m.busy)
        self.table.blockSignals(True)
        self.table.setRowCount(len(m.repos))
        self.table.setFixedHeight(self.table.horizontalHeader().sizeHint().height()
                                  + min(7, len(m.repos)) * self.table.verticalHeader().defaultSectionSize() + 4)
        selected = 0
        for row, repo in enumerate(m.repos):
            if repo.path == m.selection:
                selected = row
            for col, text in enumerate([repo.path.name, repo.branch or '—',
                                        'Unavailable' if repo.error else str(repo.changes) if repo.changes else 'Clean']):
                item = QTableWidgetItem(text)
                item.setToolTip(str(repo.path))
                self.table.setItem(row, col, item)
        if m.repos:
            self.table.selectRow(selected)
        self.table.blockSignals(False)
        self.table.setVisible(bool(m.repos))
        self.select()

    def selected_repository(self):
        rows = self.table.selectionModel().selectedRows()
        return self.model.repos[rows[0].row()] if rows else None

    def select(self):
        repo = self.selected_repository()
        self.model.selection = repo.path if repo else None
        detail = ''
        if repo:
            summary = repo.error or f'Latest commit   {repo.commit}\nLocal tracking data   {repo.tracking}'
            detail = f'{repo.path}\n{summary}'
        self.detail.setText(detail)
        self.detail.setVisible(bool(repo))
        self.code.setVisible(bool(repo))
        self.github.setVisible(bool(repo and repo.github))

    def launch(self, kind):
        repo = self.selected_repository()
        if not repo or (kind == 'Website' and not repo.github):
            return
        try:
            launch_resource(dict(kind=kind, target=repo.github if kind == 'Website' else str(repo.path)))
        except (OSError, ValueError, RuntimeError) as exc:
            self.message.setText(str(exc))
