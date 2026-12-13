from pathlib import Path
import json,sys,re
from PySide6.QtCore import QDate,QTime,QProcess,Qt
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QFormLayout,QGroupBox,QLabel,QPushButton,QDateEdit,QTimeEdit,QSpinBox,QComboBox,QPlainTextEdit,QMessageBox,QLineEdit,QScrollArea,QWidget,QDialogButtonBox,QStackedWidget,QProgressBar)
from .otj import ACTIVITIES,validate_batch,semester_presets
from .otj_review import review_text

class Session(QGroupBox):
    def __init__(self,preset,settings=False):
        super().__init__(); self.setCheckable(not settings); self.setChecked(True); self.full_name=preset['name']; short=self.full_name
        if len(short)>48:
            short=(short.split()[0]+' — '+short.rsplit(' — ',1)[1]) if ' — ' in short else short[:45]+'…'
        self.setTitle(short); self.setToolTip(self.full_name); f=QFormLayout(self)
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
            self.summary=QLabel(); self.summary.setTextFormat(Qt.TextFormat.PlainText); self.summary.setWordWrap(True); self.refresh_summary()
            self.edit=QPushButton('Adjust session details'); self.edit.setCheckable(True); self.edit.toggled.connect(self.details.setVisible)
            f.addRow(self.summary); f.addRow(self.edit); self.details.hide()
            self.start.timeChanged.connect(self.refresh_summary); self.hours.valueChanged.connect(self.refresh_summary); self.minutes.valueChanged.connect(self.refresh_summary); self.activity.currentTextChanged.connect(self.refresh_summary)
        f.addRow(self.details)
        if not settings: f.addRow('Impact',self.impact)
    def refresh_summary(self,*args):
        prefix=self.full_name+'\n' if self.full_name!=self.title() else ''
        self.summary.setText(prefix+f'{self.start.time().toString("HH:mm")}  ·  {self.hours.value()}h {self.minutes.value()}m')
    def preset(self):
        return dict(name=self.name.text().strip() or 'Session',start=self.start.time().toString('HH:mm'),hours=self.hours.value(),minutes=self.minutes.value(),activity=self.activity.currentText())
    def entry(self,day): return dict(self.preset(),date=day,impact=self.impact.toPlainText())

class OTJDialog(QDialog):
    def __init__(self,parent,store):
        super().__init__(parent); self.store=store; self.setWindowTitle('OneAdvanced OTJ Assistant'); self.resize(680,650); self.process=None; self.count=0; self.sent=0; self.buffer=''
        self.setWindowTitle('Log off-the-job training'); self.resize(700,620)
        self.stage=0; self.completed_run=False; self.fill_requested=False
        layout=QVBoxLayout(self); layout.setContentsMargins(20,18,20,16); layout.setSpacing(10)
        heading=QLabel('Log off-the-job training'); heading.setObjectName('hero'); layout.addWidget(heading)
        steps=QHBoxLayout(); self.steps=[]
        for text in ('1  Activity','2  Details','3  Review','4  Log'):
            l=QLabel(text); l.setAlignment(Qt.AlignmentFlag.AlignCenter); self.steps.append(l); steps.addWidget(l,1)
        layout.addLayout(steps)
        self.stack=QStackedWidget(); layout.addWidget(self.stack,1)
        choose=QWidget(); first=QVBoxLayout(choose); self.stack.addWidget(choose)
        title=QLabel('What are you logging?'); title.setObjectName('section'); first.addWidget(title)
        description=QLabel('Choose a saved university timetable or enter an individual activity.'); description.setWordWrap(True); first.addWidget(description)
        form=QFormLayout(); self.mode=QComboBox(); self.mode.addItems(['Semester A','Semester B','Semester C','Single entry']); form.addRow('Activity',self.mode)
        if store.data.get('otj_start_mode') == 'Single entry':
            self.mode.setCurrentText('Single entry')
        self.day=QDateEdit(QDate.currentDate()); self.day.setCalendarPopup(True); self.day.setDisplayFormat('dd/MM/yyyy'); self.day.setMaximumDate(QDate.currentDate()); form.addRow('Completed on',self.day); first.addLayout(form)
        self.preset_button=QPushButton('Manage saved timetable…'); self.preset_button.clicked.connect(self.save_presets); first.addWidget(self.preset_button)
        self.mode_hint=QLabel(); self.mode_hint.setWordWrap(True); self.mode_hint.setObjectName('muted'); first.addWidget(self.mode_hint); first.addStretch()
        detail=QWidget(); d=QVBoxLayout(detail); self.stack.addWidget(detail)
        self.detail_title=QLabel('Sessions attended'); self.detail_title.setObjectName('section'); d.addWidget(self.detail_title)
        hint=QLabel('Select the sessions you actually attended and describe what you learned. Adjust session details only if needed.'); hint.setWordWrap(True); hint.setObjectName('muted'); d.addWidget(hint)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); d.addWidget(scroll,1); self.editor=QWidget(); scroll.setWidget(self.editor); self.session_layout=QVBoxLayout(self.editor)
        self.sessions=[]; self.mode.currentIndexChanged.connect(self.load_sessions); self.load_sessions()
        review=QWidget(); r=QVBoxLayout(review); self.stack.addWidget(review)
        review_title=QLabel('Review your entries'); review_title.setObjectName('section'); r.addWidget(review_title)
        self.review_text=QPlainTextEdit(); self.review_text.setReadOnly(True); r.addWidget(self.review_text,1)
        reminder=QLabel('Check that the details and learning descriptions are accurate and that these entries are not already in Timelog. Nothing will be submitted automatically.'); reminder.setWordWrap(True); reminder.setObjectName('muted'); r.addWidget(reminder)
        logging=QWidget(); log=QVBoxLayout(logging); self.stack.addWidget(logging)
        log_title=QLabel('Log entries in OneAdvanced'); log_title.setObjectName('section'); log.addWidget(log_title)
        instructions=QLabel('1. Open OneAdvanced and log in if needed.\n2. Click Add Hours in the browser.\n3. Click Fill open form below.\n4. Review and submit manually in OneAdvanced. Repeat for each entry.'); instructions.setWordWrap(True); log.addWidget(instructions)
        self.progress=QProgressBar(); self.progress.setFormat('%v of %m drafts filled'); self.progress.setRange(0,1); self.progress.setValue(0); log.addWidget(self.progress)
        self.start=QPushButton('Open OneAdvanced'); self.start.setObjectName('primary'); self.start.clicked.connect(self.open_browser); log.addWidget(self.start)
        self.status=QLabel('Nothing is submitted automatically.'); self.status.setWordWrap(True); self.status.setTextFormat(Qt.TextFormat.PlainText); log.addWidget(self.status)
        self.next=QPushButton('Fill open form'); self.next.hide(); self.next.setEnabled(False); self.next.clicked.connect(self.advance); log.addWidget(self.next)
        self.finish=QPushButton('Close browser'); self.finish.hide(); self.finish.setEnabled(False); self.finish.clicked.connect(self.stop); log.addWidget(self.finish); log.addStretch()
        nav=QHBoxLayout(); self.back_button=QPushButton('Back'); self.back_button.clicked.connect(self.go_back); nav.addWidget(self.back_button); nav.addStretch(); self.continue_button=QPushButton('Continue'); self.continue_button.setObjectName('primary'); self.continue_button.clicked.connect(self.go_forward); nav.addWidget(self.continue_button); layout.addLayout(nav)
        self.set_stage(0)
    def set_stage(self,stage):
        self.stage=stage; self.stack.setCurrentIndex(stage)
        for i,l in enumerate(self.steps): l.setObjectName('section' if i==stage else 'muted'); l.style().unpolish(l); l.style().polish(l)
        self.back_button.setEnabled(stage>0 and not self.running()); self.continue_button.setVisible(stage<3); self.continue_button.setText('Prepare entries' if stage==2 else 'Continue')
    def running(self):
        return self.process is not None and self.process.state()!=QProcess.ProcessState.NotRunning
    def entries(self):
        return [s.entry(self.day.date().toString('yyyy-MM-dd')) for s in self.sessions if s.isChecked()]
    def review(self):
        entries=self.entries(); self.review_text.setPlainText(review_text(entries)); return entries
    def go_forward(self):
        try:
            if self.stage==0:
                if not self.sessions: raise ValueError('Configure a timetable or choose a different activity.')
                self.set_stage(1)
            elif self.stage==1: self.review(); self.set_stage(2)
            elif self.stage==2:
                self.review(); self.completed_run=False; self.fill_requested=False; self.start.show(); self.start.setEnabled(True); self.status.setText('Ready to open OneAdvanced.'); self.progress.setRange(0,len(self.entries())); self.progress.setValue(0); self.set_stage(3)
        except ValueError as exc: QMessageBox.warning(self,'Check entry',str(exc))
    def go_back(self):
        if self.running(): return
        if self.stage==3 and self.completed_run:
            if QMessageBox.question(self,'Review logged entries','Some drafts may have been submitted. Check Timelog before preparing them again. Go back?')!=QMessageBox.StandardButton.Yes: return
        self.set_stage(max(0,self.stage-1))
    def load_sessions(self,*args):
        for session in self.sessions:
            self.session_layout.removeWidget(session); session.deleteLater()
        self.sessions=[]
        mode=self.mode.currentText()
        presets=semester_presets(self.store.data).get(mode,[dict(name='Single activity',start='09:00',hours=1,minutes=0,activity=ACTIVITIES[-1])])
        for preset in presets:
            session=Session(preset); self.sessions.append(session); self.session_layout.addWidget(session)
            if mode=='Single entry': session.edit.setChecked(True)
        self.detail_title.setText('Activity details' if mode=='Single entry' else 'Sessions attended')
        self.preset_button.setVisible(mode!='Single entry')
        if mode == 'Single entry':
            self.mode_hint.setText('Continue to enter the time, activity type and learning impact.')
        elif presets:
            self.mode_hint.setText(f'{len(presets)} saved sessions. Continue to choose the ones you attended.')
        else:
            self.mode_hint.setText('No timetable saved. Use Manage saved timetable to add sessions, or choose Single entry.')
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
        old=self.store.data.get('otj_semesters'); self.store.data['otj_semesters']={**(old or {}),mode:[e.preset() for e in editors]}
        try: self.store.save()
        except Exception as exc:
            if old is None: self.store.data.pop('otj_semesters',None)
            else: self.store.data['otj_semesters']=old
            QMessageBox.warning(self,'Cannot save timetable',str(exc)); return
        self.load_sessions(); self.mode_hint.setText('Timetable saved. Continue to choose sessions.')
    def open_browser(self):
        if self.running() or self.completed_run: return
        entries=self.entries()
        try: validate_batch(entries)
        except ValueError as e: QMessageBox.warning(self,'Check entry',str(e)); return
        self.set_stage(3); self.back_button.setEnabled(False); self.progress.setRange(0,len(entries)); self.progress.setValue(0)
        self.next.setText('Fill open form'); self.count=len(entries); self.sent=0; self.buffer=''; self.editor.setEnabled(False); self.start.hide(); self.finish.show(); self.finish.setEnabled(True); self.status.setText('Opening OneAdvanced…')
        self.process=QProcess(self); executable=Path(sys.executable); console=executable.with_name('python.exe'); self.process.setProgram(str(console if executable.name.lower()=='pythonw.exe' and console.exists() else executable)); self.process.setArguments(['-u','-m','app.oneadvanced']); self.process.setWorkingDirectory(str(Path(__file__).resolve().parent.parent)); self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.started.connect(lambda:self.process.write((json.dumps(entries)+'\n').encode())); self.process.readyReadStandardOutput.connect(self.read_output); self.process.finished.connect(self.ended); self.process.errorOccurred.connect(self.process_error); self.process.start()
    def read_output(self):
        self.buffer+=bytes(self.process.readAllStandardOutput()).decode('utf-8',errors='replace')
        while '\n' in self.buffer:
            line,self.buffer=self.buffer.split('\n',1); self.status.setText(line)
            match=re.match(r'Entry (\d+)/(\d+) filled',line)
            if match:
                self.sent=int(match.group(1)); self.completed_run=True; self.progress.setValue(self.sent); self.next.setVisible(self.sent<self.count); self.next.setEnabled(self.sent<self.count); self.next.setText('Fill next open form')
            if line.startswith('Ready:'):
                self.next.show(); self.next.setEnabled(True)
            if line.startswith('Previous form still open'):
                self.next.show(); self.next.setEnabled(True)
            if line.startswith('Autofill stopped'):
                self.next.hide(); self.next.setEnabled(False)
    def advance(self):
        if not self.running(): return
        if self.sent and QMessageBox.question(self,'Review previous entry','Have you manually submitted or cancelled the previous form and checked the result?')!=QMessageBox.StandardButton.Yes: return
        self.fill_requested=True; self.next.setEnabled(False); self.process.write(b'next\n'); self.status.setText('Filling form…')
    def process_error(self,*_):
        self.status.setText('Browser process error: '+self.process.errorString())
        if not self.running(): self.ended()
    def ended(self,*args):
        self.completed_run=self.completed_run or self.fill_requested
        self.editor.setEnabled(True); self.start.setVisible(not self.completed_run); self.next.hide(); self.next.setEnabled(False); self.finish.hide(); self.finish.setEnabled(False); self.back_button.setEnabled(True)
        if self.completed_run: self.status.setText(f'Browser closed. {self.sent} of {self.count} drafts filled. Check your submitted entries in Timelog. Go Back to prepare another batch.')
    def stop(self):
        if self.process and self.process.state()!=QProcess.ProcessState.NotRunning:
            self.process.write(b'finish\n'); self.process.closeWriteChannel(); self.next.setEnabled(False); self.finish.setEnabled(False)
    def reject(self):
        if self.process and self.process.state()!=QProcess.ProcessState.NotRunning:
            QMessageBox.information(self,'Browser open','Click Close browser and wait for the browser to close before closing this window.'); return
        super().reject()
