from html import escape
from pathlib import Path
from threading import Thread

from PySide6.QtCore import QObject, Qt, Signal, Slot
from PySide6.QtWidgets import (QAbstractItemView, QFileDialog, QFrame, QHBoxLayout,
                               QHeaderView, QLabel, QPushButton, QSizePolicy, QTableWidget,
                               QTableWidgetItem, QVBoxLayout)

from .git_dashboard import scan
from .workspaces import launch_resource


FILE_STATUSES = {
    'A': 'Added', 'C': 'Copied', 'D': 'Deleted', 'M': 'Modified',
    'R': 'Renamed', 'T': 'Type changed',
}
CONFLICT_STATUSES = {
    'DD': 'both deleted', 'AU': 'added by us', 'UD': 'deleted by them',
    'UA': 'added by them', 'DU': 'deleted by us', 'AA': 'both added',
    'UU': 'both modified',
}
PATH_ESCAPES = str.maketrans({'\\': r'\\', '\n': r'\n', '\r': r'\r', '\t': r'\t'})


def file_status_text(status):
    if status == '??':
        return 'Untracked'
    if status in CONFLICT_STATUSES:
        return f'Conflict: {CONFLICT_STATUSES[status]}'
    return ' · '.join(f'{area}: {FILE_STATUSES.get(code, "Unknown")}'
                      for area, code in zip(('Staged', 'Unstaged'), status) if code != '.')


class GitDashboard(QObject):
    changed = Signal()
    finished = Signal(object, str)

    def __init__(self, window):
        super().__init__(window)
        self.store = window.store
        saved = self.store.data.get('projects_folder')
        self.root = Path(saved) if isinstance(saved, str) and Path(saved).is_absolute() else None
        self.repos = []
        self.selection = None
        self.busy = False
        self.message = ('Choose the folder that contains your Git repositories.' if self.root is None
                        else 'Scan the projects folder to see your repositories.')
        self.finished.connect(self.complete)

    def start(self):
        if self.busy or self.root is None:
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
        self.table = self.make_table('repositories', 'Git repositories', ['Repository', 'Branch', 'Changes'])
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
        self.files_title = QLabel('Changed files')
        self.files_title.setObjectName('section')
        layout.addWidget(self.files_title)
        self.files_message = self.label(layout)
        self.files = self.make_table('changedFiles', 'Changed files in the selected repository',
                                     ['Path', 'Status'])
        layout.addWidget(self.files)
        self.model.changed.connect(self.draw)
        self.draw()

    @staticmethod
    def make_table(name, accessible_name, columns):
        table = QTableWidget(0, len(columns))
        table.setObjectName(name)
        table.setAccessibleName(accessible_name)
        table.setHorizontalHeaderLabels(columns)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setShowGrid(False)
        table.verticalHeader().hide()
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(len(columns) - 1, QHeaderView.ResizeMode.ResizeToContents)
        return table

    @staticmethod
    def size_table(table):
        table.setFixedHeight(table.horizontalHeader().sizeHint().height()
                             + min(7, table.rowCount()) * table.verticalHeader().defaultSectionSize() + 4)

    def label(self, layout):
        label = QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        layout.addWidget(label)
        return label

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, 'Choose projects folder', str(self.model.root or Path.home()))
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
        self.folder.setText(str(m.root) if m.root is not None else '')
        self.folder.setVisible(m.root is not None)
        self.message.setText(m.message)
        self.refresh.setEnabled(m.root is not None and not m.busy)
        self.choose.setEnabled(not m.busy)
        self.table.blockSignals(True)
        self.table.setRowCount(len(m.repos))
        self.size_table(self.table)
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
        self.show_changed_files(repo)

    def show_changed_files(self, repo):
        files = repo.changed_files if repo and not repo.error else ()
        self.files.clearContents()
        self.files.setRowCount(len(files))
        for row, change in enumerate(files):
            path = change.path.translate(PATH_ESCAPES)
            if change.previous_path:
                path = f'{change.previous_path.translate(PATH_ESCAPES)} → {path}'
            item = QTableWidgetItem(path)
            item.setToolTip(f'<pre>{escape(path)}</pre>')
            self.files.setItem(row, 0, item)
            self.files.setItem(row, 1, QTableWidgetItem(file_status_text(change.status)))
        self.size_table(self.files)
        self.files_title.setVisible(bool(repo))
        self.files.setVisible(bool(files))
        self.files_message.setVisible(bool(repo and not files))
        if repo and not files:
            self.files_message.setText('Changed files are unavailable.' if repo.error else 'No changed files.')

    def launch(self, kind):
        repo = self.selected_repository()
        if not repo or (kind == 'Website' and not repo.github):
            return
        try:
            launch_resource(dict(kind=kind, target=repo.github if kind == 'Website' else str(repo.path)))
        except (OSError, ValueError, RuntimeError) as exc:
            self.message.setText(str(exc))
