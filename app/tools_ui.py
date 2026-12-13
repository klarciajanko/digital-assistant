from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (QDialog,QFormLayout,QLineEdit,QComboBox,QDialogButtonBox,QDateEdit,QPlainTextEdit,QPushButton,QLabel,QMessageBox,QVBoxLayout,QGridLayout,QApplication)
from .spreadsheet import SheetError, append_activity, categories, connect, missing_key_message
from .calculator import calculate

class ActivityDialog(QDialog):
    def __init__(self,parent,store):
        super().__init__(parent); self.store=store; self.ws=None; self.setWindowTitle('Log activity to Google Sheets'); self.resize(480,370)
        self.key = store.path.parent / 'credentials' / 'google-sheets.json'
        f=QFormLayout(self); f.setContentsMargins(20,20,20,16); f.setSpacing(11); note=QLabel('Connect to your existing Google Sheet. Only columns B–D are updated.'); note.setWordWrap(True); f.addRow(note)
        self.url=QLineEdit(store.data.get('activity_google_url','')); self.url.setPlaceholderText('Paste your Google Sheets URL')
        self.sheet=QLineEdit(store.data.get('activity_google_sheet','Sheet1'))
        self.day=QDateEdit(QDate.currentDate()); self.day.setCalendarPopup(True); self.day.setDisplayFormat('dd/MM/yyyy')
        self.desc=QPlainTextEdit(); self.desc.setPlaceholderText('What did you do?'); self.cat=QComboBox()
        self.status=QLabel(); self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        load=QPushButton('Connect / refresh categories'); load.clicked.connect(self.load)
        self.controls=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); self.controls.accepted.connect(self.save); self.controls.rejected.connect(self.reject)
        for n,w in [('Spreadsheet URL',self.url),('Worksheet',self.sheet),('',load),('',self.status),('Date',self.day),('Thing',self.desc),('Category',self.cat)]: f.addRow(n,w)
        f.addRow(self.controls)
        self.url.textChanged.connect(self.invalidate); self.sheet.textChanged.connect(self.invalidate)
        self.invalidate()
    def invalidate(self,*args):
        self.ws=None; self.cat.clear(); self.controls.button(QDialogButtonBox.StandardButton.Save).setEnabled(False)
        self.status.setText('Not connected' if self.key.is_file() else missing_key_message(self.key))
    def load(self):
        self.invalidate(); QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            ws = connect(self.url.text(), self.sheet.text(), self.key)
            options = categories(ws)
        except SheetError as error:
            self.status.setText(str(error))
            return
        except Exception:
            self.status.setText('Could not connect. Check the internet connection, Sheets API and spreadsheet access.')
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.ws = ws
        self.cat.addItems(options)
        status = f'Connected: {ws.title} · {len(options)} categories'
        self.controls.button(QDialogButtonBox.StandardButton.Save).setEnabled(True)
        self.store.data.update(activity_google_url=self.url.text().strip(), activity_google_sheet=self.sheet.text().strip())
        try:
            self.store.save()
        except OSError:
            status += '. Could not save the sheet details. Check the local settings permissions.'
        self.status.setText(status)
    def save(self):
        if self.ws is None: return
        try: row=append_activity(self.ws,self.day.date().toString('yyyy-MM-dd'),self.desc.toPlainText(),self.cat.currentText())
        except SheetError as error:
            QMessageBox.warning(self,'Could not save',str(error)); return
        except Exception:
            QMessageBox.warning(self,'Could not confirm save','Check your Google Sheet before retrying, to avoid duplicate entries.'); return
        QMessageBox.information(self,'Activity saved',f'Added to row {row} in {self.ws.title}.'); self.accept()

class CalculatorDialog(QDialog):
    def __init__(self,parent):
        super().__init__(parent); self.setWindowTitle('Calculator'); self.resize(340,370)
        layout=QVBoxLayout(self); layout.setContentsMargins(18,18,18,14); layout.setSpacing(10); self.expr=QLineEdit(); self.expr.setPlaceholderText('e.g. (12 + 5) × 3'); self.expr.setMinimumHeight(45); layout.addWidget(self.expr)
        self.result=QLabel(''); self.result.setObjectName('hero'); layout.addWidget(self.result); grid=QGridLayout(); layout.addLayout(grid)
        for i,key in enumerate(['7','8','9','÷','4','5','6','×','1','2','3','-','0','.','(', '+',')','^','%','=']):
            b=QPushButton(key); b.clicked.connect(lambda checked=False,k=key:self.solve() if k=='=' else self.expr.insert(k)); grid.addWidget(b,i//4,i%4)
        clear=QPushButton('Clear'); clear.clicked.connect(lambda: (self.expr.clear(),self.result.clear())); layout.addWidget(clear)
        cp=QPushButton('Copy result'); cp.clicked.connect(lambda:QApplication.clipboard().setText(self.result.text())); layout.addWidget(cp); self.expr.returnPressed.connect(self.solve)
        tip=QLabel('% = remainder (modulo). Use /100 for percentages.'); tip.setWordWrap(True); layout.addWidget(tip)
    def solve(self):
        try:
            v=calculate(self.expr.text()); self.result.setText(str(v) if isinstance(v,int) else format(v,'.12g'))
        except Exception as e: self.result.setText('Invalid expression'); self.result.setToolTip(str(e))
