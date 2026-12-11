from pathlib import Path
import json,sys,re
from PySide6.QtCore import QDate,QTime,QProcess
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QFormLayout,QGroupBox,QLabel,QPushButton,QDateEdit,QTimeEdit,QSpinBox,QComboBox,QPlainTextEdit,QCheckBox,QMessageBox,QLineEdit,QScrollArea,QWidget,QDialogButtonBox)
from .otj import ACTIVITIES,DEFAULT_PRESETS,validate_batch,semester_presets

class Session(QGroupBox):
    def __init__(self,preset,settings=False):
        super().__init__(); self.setCheckable(not settings); self.setChecked(True); self.setTitle(preset['name']); f=QFormLayout(self)
        self.name=QLineEdit(preset['name'],self); self.name.hide(); self.start=QTimeEdit(QTime.fromString(preset['start'],'HH:mm')); self.start.setDisplayFormat('HH:mm')
        self.hours=QSpinBox(); self.hours.setRange(0,23); self.hours.setValue(preset['hours'])
        self.minutes=QSpinBox(); self.minutes.setRange(0,59); self.minutes.setValue(preset['minutes'])
        self.activity=QComboBox(); self.activity.addItems(ACTIVITIES); self.activity.setCurrentText(preset['activity'])
        self.impact=QPlainTextEdit(); self.impact.setPlaceholderText('What training did you receive, what did you learn, and how was it relevant?'); self.impact.setFixedHeight(66)
        duration=QHBoxLayout(); duration.addWidget(self.hours); duration.addWidget(QLabel('hours')); duration.addWidget(self.minutes); duration.addWidget(QLabel('minutes'))
        self.details=QWidget(); details=QFormLayout(self.details); details.setContentsMargins(0,0,0,0)
        if settings: details.addRow('Preset name',self.name); self.name.show()
        details.addRow('Start',self.start); details.addRow('Duration',duration); details.addRow('Activity type',self.activity)
        if not settings:
            self.summary=QLabel(); self.summary.setWordWrap(True); self.refresh_summary()
            edit=QPushButton('Adjust session details'); edit.setCheckable(True); edit.toggled.connect(self.details.setVisible)
            f.addRow(self.summary); f.addRow(edit); self.details.hide()
            self.start.timeChanged.connect(self.refresh_summary); self.hours.valueChanged.connect(self.refresh_summary); self.minutes.valueChanged.connect(self.refresh_summary); self.activity.currentTextChanged.connect(self.refresh_summary)
        f.addRow(self.details)
        if not settings: f.addRow('Impact',self.impact)
    def refresh_summary(self,*args):
        self.summary.setText(f'{self.start.time().toString("HH:mm")}  ·  {self.hours.value()}h {self.minutes.value()}m  ·  {self.activity.currentText()}')
    def preset(self):
        return dict(name=self.name.text().strip() or 'Session',start=self.start.time().toString('HH:mm'),hours=self.hours.value(),minutes=self.minutes.value(),activity=self.activity.currentText())
    def entry(self,day): return dict(self.preset(),date=day,impact=self.impact.toPlainText())

class OTJDialog(QDialog):
    def __init__(self,parent,store):
        super().__init__(parent); self.store=store; self.setWindowTitle('OneAdvanced OTJ Assistant'); self.resize(680,650); self.process=None; self.count=0; self.sent=0; self.buffer=''
        layout=QVBoxLayout(self); intro=QLabel('1. Choose a date and describe your learning.\n2. Open OneAdvanced, click Add Hours there, then Fill open form here. Review and submit manually.'); intro.setWordWrap(True); layout.addWidget(intro); scroll=QScrollArea(); scroll.setWidgetResizable(True); layout.addWidget(scroll,1); self.editor=QGroupBox(); form=QVBoxLayout(self.editor); scroll.setWidget(self.editor)
        self.day=QDateEdit(QDate.currentDate()); self.day.setCalendarPopup(True); self.day.setDisplayFormat('dd/MM/yyyy'); self.day.setMaximumDate(QDate.currentDate()); form.addWidget(QLabel('Activity date')); form.addWidget(self.day)
        self.mode=QComboBox(); self.mode.addItems(['Semester A','Semester B','Semester C','Single entry']); form.addWidget(self.mode)
        self.session_area=QWidget(); self.session_layout=QVBoxLayout(self.session_area); form.addWidget(self.session_area)
        self.sessions=[]; self.mode.currentIndexChanged.connect(self.load_sessions); self.load_sessions()
        save=QPushButton('Manage saved presets…'); save.clicked.connect(self.save_presets); form.addWidget(save)
        self.confirm=QCheckBox('These are completed qualifying activities; I checked Timelog for duplicates.'); form.addWidget(self.confirm)
        self.start=QPushButton('Open OneAdvanced'); self.start.setObjectName('primary'); self.start.clicked.connect(self.open_browser); layout.addWidget(self.start)
        self.status=QLabel('Nothing is submitted automatically.'); self.status.setWordWrap(True); layout.addWidget(self.status)
        self.next=QPushButton('Fill open form'); self.next.hide(); self.next.setEnabled(False); self.next.clicked.connect(self.advance); layout.addWidget(self.next)
        self.finish=QPushButton('Close browser'); self.finish.hide(); self.finish.setEnabled(False); self.finish.clicked.connect(self.stop); layout.addWidget(self.finish)
    def load_sessions(self,*args):
        for session in self.sessions:
            self.session_layout.removeWidget(session); session.deleteLater()
        self.sessions=[]
        if hasattr(self,'empty_label'):
            self.empty_label.deleteLater(); del self.empty_label
        mode=self.mode.currentText()
        presets=semester_presets(self.store.data).get(mode,[dict(name='Single activity',start='09:00',hours=1,minutes=0,activity=ACTIVITIES[-1])])
        for preset in presets:
            session=Session(preset); self.sessions.append(session); self.session_layout.addWidget(session)
        if not presets:
            self.empty_label=QLabel('No timetable configured. Use Manage saved presets to add sessions.'); self.session_layout.addWidget(self.empty_label)
    def save_presets(self):
        mode=self.mode.currentText()
        if mode=='Single entry': return
        dialog=QDialog(self); dialog.setWindowTitle('Manage '+mode); dialog.resize(680,600); layout=QVBoxLayout(dialog)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); content=QWidget(); rows=QVBoxLayout(content); scroll.setWidget(content); layout.addWidget(scroll)
        editors=[]
        def add(preset):
            editor=Session(preset,settings=True); editors.append(editor); rows.addWidget(editor)
            remove=QPushButton('Remove session'); rows.addWidget(remove)
            def drop():
                editors.remove(editor); editor.deleteLater(); remove.deleteLater()
            remove.clicked.connect(drop)
        for preset in semester_presets(self.store.data)[mode]: add(preset)
        button=QPushButton('Add session'); button.clicked.connect(lambda:add(dict(name='New session',start='09:00',hours=1,minutes=0,activity=ACTIVITIES[-1]))); layout.addWidget(button)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); buttons.accepted.connect(dialog.accept); buttons.rejected.connect(dialog.reject); layout.addWidget(buttons)
        if dialog.exec()!=QDialog.DialogCode.Accepted: return
        self.store.data.setdefault('otj_semesters',{})[mode]=[e.preset() for e in editors]; self.store.save(); self.load_sessions(); self.status.setText('Presets saved.')
    def open_browser(self):
        if not self.confirm.isChecked(): QMessageBox.warning(self,'Review required','Confirm eligibility and check existing entries first.'); return
        entries=[s.entry(self.day.date().toString('yyyy-MM-dd')) for i,s in enumerate(self.sessions) if s.isChecked()]
        try: validate_batch(entries)
        except ValueError as e: QMessageBox.warning(self,'Check entry',str(e)); return
        self.next.setText('Fill open form'); self.count=len(entries); self.sent=0; self.buffer=''; self.editor.setEnabled(False); self.start.hide(); self.finish.show(); self.finish.setEnabled(True); self.status.setText('Opening OneAdvanced…')
        self.process=QProcess(self); executable=Path(sys.executable); console=executable.with_name('python.exe'); self.process.setProgram(str(console if executable.name.lower()=='pythonw.exe' and console.exists() else executable)); self.process.setArguments(['-u','-m','app.oneadvanced']); self.process.setWorkingDirectory(str(Path(__file__).resolve().parent.parent)); self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.started.connect(lambda:self.process.write((json.dumps(entries)+'\n').encode())); self.process.readyReadStandardOutput.connect(self.read_output); self.process.finished.connect(self.ended); self.process.errorOccurred.connect(lambda _:self.status.setText('Browser process error: '+self.process.errorString())); self.process.start()
    def read_output(self):
        self.buffer+=bytes(self.process.readAllStandardOutput()).decode('utf-8',errors='replace')
        while '\n' in self.buffer:
            line,self.buffer=self.buffer.split('\n',1); self.status.setText(line)
            match=re.match(r'Entry (\d+)/(\d+) filled',line)
            if match:
                self.sent=int(match.group(1)); self.next.setVisible(self.sent<self.count); self.next.setEnabled(self.sent<self.count); self.next.setText('Fill next open form')
            if line.startswith('Ready:'):
                self.next.show(); self.next.setEnabled(True)
            if line.startswith('Previous form still open'):
                self.next.show(); self.next.setEnabled(True)
            if line.startswith('Autofill stopped'):
                self.next.hide(); self.next.setEnabled(False)
    def advance(self):
        if self.sent and QMessageBox.question(self,'Review previous entry','Have you manually submitted or cancelled the previous form and checked the result?')!=QMessageBox.StandardButton.Yes: return
        self.next.setEnabled(False); self.process.write(b'next\n'); self.status.setText('Filling form…')
    def ended(self,*args):
        self.editor.setEnabled(True); self.start.show(); self.next.hide(); self.next.setEnabled(False); self.finish.hide(); self.finish.setEnabled(False); self.confirm.setChecked(False)
    def stop(self):
        if self.process and self.process.state()!=QProcess.ProcessState.NotRunning:
            self.process.write(b'finish\n'); self.process.closeWriteChannel(); self.next.setEnabled(False); self.finish.setEnabled(False)
    def reject(self):
        if self.process and self.process.state()!=QProcess.ProcessState.NotRunning:
            QMessageBox.information(self,'Browser open','Click Finish and wait for the browser to close before closing this window.'); return
        super().reject()
