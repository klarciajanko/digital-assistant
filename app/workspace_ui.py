"""Open Google services in the user's usual browser, not a new login session."""
from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QMessageBox
from .productivity import WORKSPACE
from .actions import WebsiteAction


class WorkspaceDialog(QDialog):
    def __init__(self,parent=None):
        super().__init__(parent); self.setWindowTitle('Google Workspace'); self.resize(510,420)
        layout=QVBoxLayout(self); layout.setContentsMargins(18,18,18,18); layout.setSpacing(12)
        heading=QLabel('Google Workspace'); heading.setObjectName('hero'); layout.addWidget(heading)
        intro=QLabel('Open your existing files or create a new one in your default browser. Google uses your browser’s signed-in account.'); intro.setWordWrap(True); intro.setObjectName('muted'); layout.addWidget(intro)
        for name,home,new in WORKSPACE:
            row=QHBoxLayout(); row.addWidget(QLabel(name),1)
            op=QPushButton('Open '+name); op.clicked.connect(lambda checked=False,url=home:self.open_url(url)); row.addWidget(op)
            if new:
                create=QPushButton('+ New'); create.setAccessibleName('Create new Google '+name); create.setObjectName('primary'); create.clicked.connect(lambda checked=False,url=new:self.open_url(url)); row.addWidget(create)
            else: row.addSpacing(73)
            layout.addLayout(row)
        layout.addStretch(); close=QPushButton('Close'); close.clicked.connect(self.accept); layout.addWidget(close)

    def open_url(self,url):
        try: WebsiteAction().execute(url)
        except Exception as exc: QMessageBox.warning(self,'Cannot open Google Workspace',str(exc))
