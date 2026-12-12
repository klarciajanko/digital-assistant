"""Quick notes editor. Each edit is saved locally; no external service."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit, QMessageBox, QWidget, QCheckBox)
from .notes import display_title, find_notes


class NotesDialog(QDialog):
    def __init__(self, parent, store, note_id=None):
        super().__init__(parent)
        self.store=store; self.current_id=None; self.loading=False; self.dirty=False
        self.setWindowTitle('Quick notes'); self.resize(790,510); self.setMinimumSize(560,380)
        layout=QVBoxLayout(self); layout.setContentsMargins(18,18,18,14); layout.setSpacing(12)
        heading=QLabel('Quick notes'); heading.setObjectName('hero'); layout.addWidget(heading)
        sub=QLabel('Plain text · saved automatically on this computer'); sub.setObjectName('muted'); layout.addWidget(sub)
        columns=QHBoxLayout(); columns.setSpacing(14); layout.addLayout(columns,1)
        left=QVBoxLayout(); columns.addLayout(left,1)
        self.search=QLineEdit(); self.search.setPlaceholderText('Search notes…'); left.addWidget(self.search)
        self.list=QListWidget(); self.list.setAccessibleName('Notes'); left.addWidget(self.list,1)
        create=QPushButton('+ New note'); create.setObjectName('primary'); create.clicked.connect(self.create_note); left.addWidget(create)
        self.editor=QWidget(); right=QVBoxLayout(self.editor); right.setContentsMargins(0,0,0,0); columns.addWidget(self.editor,2)
        self.title=QLineEdit(); self.title.setPlaceholderText('Title (optional)'); self.title.setAccessibleName('Note title'); right.addWidget(self.title)
        self.text=QPlainTextEdit(); self.text.setPlaceholderText('Write anything…'); self.text.setAccessibleName('Note text'); right.addWidget(self.text,1)
        row=QHBoxLayout(); right.addLayout(row)
        self.pin=QPushButton('Pin note'); self.pin.setCheckable(True); row.addWidget(self.pin)
        row.addStretch(); delete=QPushButton('Delete note'); delete.clicked.connect(self.delete_note); row.addWidget(delete)
        bottom=QHBoxLayout(); self.status=QLabel('Select or create a note.'); self.status.setObjectName('muted'); self.status.setWordWrap(True); bottom.addWidget(self.status,1)
        close=QPushButton('Close'); close.clicked.connect(self.accept); bottom.addWidget(close); layout.addLayout(bottom)
        for control in self.findChildren(QPushButton): control.setAutoDefault(False)
        self.search.textChanged.connect(self.refresh_list)
        self.list.currentItemChanged.connect(self.selection_changed)
        self.title.textChanged.connect(self.changed); self.text.textChanged.connect(self.changed); self.pin.toggled.connect(self.changed)
        notes=find_notes(self.store.data['notes'])
        self.load_note(note_id if any(n['id']==note_id for n in notes) else notes[0]['id'] if notes else None)

    def refresh_list(self,*_):
        self.list.blockSignals(True)
        try:
            self.list.clear()
            for note in find_notes(self.store.data['notes'],self.search.text()):
                title=display_title(note)
                item=QListWidgetItem(('★  ' if note['pinned'] else '')+title[:64]+('…' if len(title)>64 else ''))
                item.setData(Qt.ItemDataRole.UserRole,note['id']); item.setToolTip(title)
                self.list.addItem(item)
                if note['id']==self.current_id: self.list.setCurrentItem(item)
        finally: self.list.blockSignals(False)

    def load_note(self,ident):
        note=next((n for n in self.store.data['notes'] if n['id']==ident),None)
        self.loading=True
        try:
            self.current_id=note['id'] if note else None
            self.editor.setEnabled(note is not None)
            self.title.setText(note['title'] if note else '')
            self.text.setPlainText(note['body'] if note else '')
            self.pin.setChecked(note['pinned'] if note else False)
            self.pin.setText('Unpin note' if self.pin.isChecked() else 'Pin note')
            self.dirty=False
            self.status.setText('Saved locally' if note else 'Select or create a note.')
            self.refresh_list()
        finally: self.loading=False

    def selection_changed(self,item,previous):
        if self.loading or item is None: return
        ident=item.data(Qt.ItemDataRole.UserRole)
        if ident==self.current_id: return
        if self.save_pending(): self.load_note(ident)
        else: self.refresh_list()

    def changed(self,*_):
        if self.loading or not self.current_id: return
        self.pin.setText('Unpin note' if self.pin.isChecked() else 'Pin note')
        self.dirty=True
        if self.save_pending(): self.refresh_list()

    def save_pending(self):
        if not self.dirty or not self.current_id: return True
        try:
            self.store.update_note(self.current_id,title=self.title.text(),body=self.text.toPlainText(),pinned=self.pin.isChecked())
        except Exception as exc:
            self.status.setText('Not saved — retry by editing or closing: '+str(exc)); return False
        self.dirty=False; self.status.setText('Saved locally'); return True

    def create_note(self):
        if not self.save_pending(): return
        try: ident=self.store.create_note()
        except Exception as exc: QMessageBox.warning(self,'Cannot create note',str(exc)); return
        self.search.clear(); self.load_note(ident); self.title.setFocus()

    def delete_note(self):
        if not self.current_id or not self.save_pending(): return
        if QMessageBox.question(self,'Delete note','Permanently delete this local note?')!=QMessageBox.StandardButton.Yes: return
        try: self.store.delete_note(self.current_id)
        except Exception as exc: QMessageBox.warning(self,'Cannot delete note',str(exc)); return
        notes=find_notes(self.store.data['notes'],self.search.text()); self.load_note(notes[0]['id'] if notes else None)

    def done(self,result):
        if self.save_pending(): super().done(result)
        else: QMessageBox.warning(self,'Note not saved','Your edits are still in the editor. Resolve the storage error before closing.')


class QuickNoteDialog(QDialog):
    """Small capture popup. Existing note management retains its autosave behaviour."""
    def __init__(self,parent,store):
        super().__init__(parent); self.store=store; self.manage_requested=False
        self.setWindowTitle('New note'); self.resize(420,300)
        layout=QVBoxLayout(self); layout.setContentsMargins(20,20,20,16); layout.setSpacing(12)
        heading=QLabel('New note'); heading.setObjectName('hero'); layout.addWidget(heading)
        self.title=QLineEdit(); self.title.setPlaceholderText('Title (optional)'); self.title.setAccessibleName('Note title'); layout.addWidget(self.title)
        self.text=QPlainTextEdit(); self.text.setPlaceholderText('Write something…'); self.text.setAccessibleName('Note text'); layout.addWidget(self.text,1)
        self.pin=QCheckBox('Pin to Home'); layout.addWidget(self.pin)
        row=QHBoxLayout(); self.manage=QPushButton('Manage notes'); self.manage.setObjectName('link'); self.manage.clicked.connect(self.open_manager); row.addWidget(self.manage); row.addStretch()
        cancel=QPushButton('Cancel'); cancel.clicked.connect(self.reject); row.addWidget(cancel)
        self.save_button=QPushButton('Save note'); self.save_button.setObjectName('primary'); self.save_button.clicked.connect(self.save_note); row.addWidget(self.save_button); layout.addLayout(row)
        self.title.textChanged.connect(self.refresh); self.text.textChanged.connect(self.refresh); self.refresh(); self.text.setFocus()
        for control in self.findChildren(QPushButton): control.setAutoDefault(False)
    def refresh(self,*_):
        has_text=bool(self.title.text().strip() or self.text.toPlainText().strip()); self.save_button.setEnabled(has_text)
        self.manage.setEnabled(not has_text); self.manage.setToolTip('Save or cancel the current draft before managing notes.' if has_text else 'Open your saved notes')
    def open_manager(self):
        if self.save_button.isEnabled(): return
        self.manage_requested=True; self.accept()
    def save_note(self):
        if not self.save_button.isEnabled(): return
        try: self.store.create_note(title=self.title.text(),body=self.text.toPlainText(),pinned=self.pin.isChecked())
        except Exception as exc: QMessageBox.warning(self,'Cannot save note',str(exc)); return
        self.accept()
