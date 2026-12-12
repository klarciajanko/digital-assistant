import webbrowser
from PySide6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from .karaoke_links import search_links

class KaraokeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Karaoke')
        self.resize(420, 210)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(12)
        layout.addWidget(QLabel('Find a karaoke backing track and lyrics.'))
        form = QFormLayout()
        self.song = QLineEdit()
        self.song.setPlaceholderText('Song name')
        self.artist = QLineEdit()
        self.artist.setPlaceholderText('Artist')
        form.addRow('Song', self.song)
        form.addRow('Artist', self.artist)
        layout.addLayout(form)
        self.go = QPushButton('Open karaoke and lyrics')
        self.go.setObjectName('primary')
        self.go.setDefault(True)
        self.go.clicked.connect(self.open_searches)
        layout.addWidget(self.go)
        self.song.setFocus()

    def open_searches(self):
        try:
            urls = search_links(self.song.text(), self.artist.text())
            results = [webbrowser.open_new_tab(url) for url in urls]
            if not all(results):
                QMessageBox.warning(self, 'Browser', 'One or both search pages could not be opened.')
        except Exception as exc:
            QMessageBox.warning(self, 'Karaoke', str(exc))
