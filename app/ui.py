from datetime import datetime
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QStyle
from PySide6.QtWidgets import (QMainWindow,QWidget,QFrame,QVBoxLayout,QHBoxLayout,QGridLayout,QLabel,QPushButton,QLineEdit,QComboBox,QCheckBox,QDialog,QFormLayout,QDialogButtonBox,QFileDialog,QMessageBox,QScrollArea,QButtonGroup)
from .storage import new_shortcut
from .tools_ui import ActivityDialog, CalculatorDialog
from .otj_ui import OTJDialog
from .karaoke import KaraokeDialog
from PySide6.QtGui import QFont
from .actions import ACTIONS, launch

CATEGORIES = ['Development', 'Entertainment', 'Everyday', 'Finance', 'Health', 'Household', 'Shopping', 'System', 'Transport', 'Travel', 'University', 'Other']

EMOJIS = [('🌐','Website'),('📁','Folder'),('💻','Computer'),('🎓','University'),('🚆','Train'),('📅','Calendar'),('🎭','Theatre'),('🎮','Gaming'),('🎬','Film'),('🎵','Music'),('💰','Money'),('🛒','Shopping'),('📦','Parcel'),('🏠','Home'),('✈️','Travel'),('🐱','Pet'),('📝','Notes'),('📚','Books'),('🔔','Reminder'),('⚙️','Settings'),('🔧','Tools'),('💬','Chat'),('📧','Email'),('🔗','Link'),('⭐','Star'),('❤️','Heart'),('☀️','Weather'),('🔒','Security')]

def emoji_for(s):
    if s.get('icon') in dict(EMOJIS): return s['icon']
    return {'Folder':'📁','Application':'💻'}.get(s['kind'], {'University':'🎓','Transport':'🚆','Entertainment':'🎭','Development':'💻','Finance':'💰','Travel':'✈️','Household':'🏠'}.get(s['category'],'🌐'))

# Native Qt icons: no additional dependency or icon files required.
ICON_TYPES = {'Development':'SP_ComputerIcon', 'Entertainment':'SP_MediaPlay', 'Everyday':'SP_FileDialogDetailedView', 'Finance':'SP_DriveHDIcon', 'Household':'SP_DirHomeIcon', 'Transport':'SP_ArrowForward', 'Travel':'SP_ArrowUp', 'University':'SP_FileDialogInfoView', 'System':'SP_ComputerIcon'}

def standard_icon(widget, name):
    return widget.style().standardIcon(getattr(QStyle.StandardPixmap, name))

def shortcut_icon(widget, shortcut):
    name = {'Folder':'SP_DirIcon', 'Application':'SP_ComputerIcon'}.get(shortcut['kind'], ICON_TYPES.get(shortcut['category'], 'SP_FileIcon'))
    return standard_icon(widget, name)

class ShortcutTile(QFrame):
    def __init__(self, callback):
        super().__init__(); self.callback=callback
        self.setObjectName('tile'); self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    def mouseReleaseEvent(self, event):
        if event.button()==Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()): self.callback()
        else: super().mouseReleaseEvent(event)
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space): self.callback()
        else: super().keyPressEvent(event)

def label(text, style=''):
    w=QLabel(text); w.setTextFormat(Qt.TextFormat.PlainText); w.setObjectName(style); return w

def button(text, callback, style=''):
    w=QPushButton(text); w.setObjectName(style); w.clicked.connect(callback); w.setCursor(Qt.CursorShape.PointingHandCursor); return w

class ShortcutDialog(QDialog):
    def __init__(self,parent, existing=None):
        super().__init__(parent); self.existing=existing; self.result_data=None
        self.setWindowTitle('Edit shortcut' if existing else 'Create shortcut'); self.setMinimumWidth(480)
        layout=QFormLayout(self); layout.setSpacing(14)
        self.name=QLineEdit(); self.category=QComboBox(); self.category.addItems(sorted(set(CATEGORIES)|{s['category'] for s in parent.store.data['shortcuts']})); self.category.setCurrentText('Everyday'); self.kind=QComboBox(); self.kind.addItems(ACTIONS.keys()); self.target=QLineEdit(); self.icon=QComboBox(); self.icon.setStyleSheet('font-family: "Segoe UI Emoji";'); [self.icon.addItem(e+"  "+n,e) for e,n in EMOJIS]; self.fav=QCheckBox('Show on home dashboard')
        layout.addRow('Name',self.name); layout.addRow('Category',self.category); layout.addRow('Type',self.kind)
        row=QHBoxLayout(); row.addWidget(self.target); row.addWidget(button('Browse',self.browse)); layout.addRow('Target',row)
        layout.addRow('Icon',self.icon); layout.addRow('',self.fav)
        if existing:
            self.name.setText(existing['name']); self.category.setCurrentText(existing['category']); self.kind.setCurrentText(existing['kind']); self.target.setText(existing['target']); self.icon.setCurrentIndex(self.icon.findData(emoji_for(existing))); self.fav.setChecked(existing['favourite'])
        else: self.fav.setChecked(True)
        controls=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); controls.accepted.connect(self.validate_save); controls.rejected.connect(self.reject); layout.addRow(controls)
    def browse(self):
        if self.kind.currentText()=='Folder': p=QFileDialog.getExistingDirectory(self,'Choose folder')
        elif self.kind.currentText()=='Application': p,_=QFileDialog.getOpenFileName(self,'Choose application',filter='Applications (*.exe)')
        else: QMessageBox.information(self,'Website','Paste the website URL in the target field.'); return
        if p: self.target.setText(p)
    def validate_save(self):
        try:
            name=self.name.text().strip(); category=self.category.currentText().strip(); target=self.target.text().strip(); kind=self.kind.currentText()
            if not name or not category: raise ValueError('Enter a name and category.')
            ACTIONS[kind].validate(target)
            self.result_data=new_shortcut(name,category,kind,target,self.icon.currentData(),self.fav.isChecked())
            if self.existing: self.result_data['id']=self.existing['id']
            self.accept()
        except Exception as e: QMessageBox.warning(self,'Check shortcut',str(e))

class MainWindow(QMainWindow):
    def __init__(self,store):
        super().__init__(); self.store=store; self.page='Home'; self.category=None
        self.setWindowTitle('Digital Assistant'); self.resize(1120,720); self.setMinimumSize(760,500)
        root=QWidget(); self.setCentralWidget(root); outer=QHBoxLayout(root); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        sidebar=QFrame(); sidebar.setObjectName('sidebar'); sidebar.setFixedWidth(180); side=QVBoxLayout(sidebar); side.setContentsMargins(14,25,14,18); side.setSpacing(10)
        side.addWidget(label('✦  Digital\n     Assistant','logo')); side.addSpacing(22); self.nav=QButtonGroup(self); self.nav.setExclusive(True)
        for name in ('Home','Shortcuts','Tools','Settings'):
            b=button(name,lambda checked=False,n=name:self.navigate(n),'nav'); b.setProperty('page',name); b.setIcon(standard_icon(b,{'Home':'SP_DirHomeIcon','Shortcuts':'SP_FileDialogListView','Settings':'SP_FileDialogDetailedView','Tools':'SP_FileDialogContentsView'}[name])); b.setCheckable(True); self.nav.addButton(b); side.addWidget(b); b.setChecked(name=='Home')
        side.addStretch(); side.addWidget(label('LOCAL  •  V0.3.3','muted')); outer.addWidget(sidebar)
        main=QWidget(); mainlayout=QVBoxLayout(main); mainlayout.setContentsMargins(26,24,26,16); mainlayout.setSpacing(14); outer.addWidget(main,1)
        header=QHBoxLayout(); self.heading=label('Good evening!','hero'); header.addWidget(self.heading,1); header.addWidget(button('+ New shortcut',self.add,'primary')); mainlayout.addLayout(header)
        self.subtitle=label('Your personal shortcuts, all in one place.','muted'); mainlayout.addWidget(self.subtitle)
        self.search=QLineEdit(); self.search.setPlaceholderText('Search shortcuts by name, category or type…'); self.search.textChanged.connect(self.render); mainlayout.addWidget(self.search)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); self.content=QWidget(); self.body=QVBoxLayout(self.content); self.body.setContentsMargins(0,6,8,8); self.body.setSpacing(14); scroll.setWidget(self.content); mainlayout.addWidget(scroll,1)
        self.status=label('Ready','muted'); mainlayout.addWidget(self.status); self.render()
    def navigate(self,page):
        self.page=page; self.category=None; self.search.clear(); self.render()
    def clear(self,layout):
        while layout.count():
            item=layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
            elif item.layout(): self.clear(item.layout())
    def render(self,*_):
        self.clear(self.body); q=self.search.text().strip().lower(); all_items=self.store.data['shortcuts']; items=[s for s in all_items if q in ' '.join(str(s[k]) for k in ('name','category','kind')).lower() and (not self.category or s['category']==self.category)]
        hour=datetime.now().hour; self.heading.setText(('Good morning!' if hour<12 else 'Good afternoon!' if hour<18 else 'Good evening!') if self.page=='Home' else self.page)
        self.search.setVisible(self.page in ('Home','Shortcuts')); self.subtitle.setText('Your personal shortcuts, all in one place.' if self.page=='Home' else 'Manage your personal workspace.')
        if self.page=='Tools':
            self.body.addWidget(label('Quick tools','section'))
            self.body.addWidget(button('🎓  OneAdvanced OTJ Assistant',lambda:OTJDialog(self,self.store).exec(),'primary'))
            self.body.addWidget(button('🎤  Karaoke',lambda:KaraokeDialog(self).exec()))
            self.body.addWidget(button('🧮  Calculator',lambda:CalculatorDialog(self).exec(),'primary'))
            self.body.addWidget(button('📝  Log activity to spreadsheet',lambda:ActivityDialog(self,self.store).exec()))
            self.body.addWidget(label('Activities are saved directly to your selected Google Sheet.','muted'))
        elif self.page=='Settings':
            self.body.addWidget(label('Local configuration','section')); path=label(str(self.store.path),'muted'); path.setWordWrap(True); path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse); self.body.addWidget(path); self.body.addWidget(label('Version 0.3.3 • Dark theme • No account required','muted'))
        elif self.page=='Home' and not q and not self.category:
            self.section('Favourites',[s for s in items if s['favourite']]); self.body.addWidget(label('Browse categories','section')); cats=QGridLayout()
            for i,c in enumerate(sorted({s['category'] for s in all_items})):
                cats.addWidget(button(c,lambda checked=False,c=c:self.filter_category(c)),i//3,i%3)
            self.body.addLayout(cats)
            self.body.addWidget(label('Your workspace','section')); summary=QFrame(); summary.setObjectName('panel'); sl=QHBoxLayout(summary); sl.setContentsMargins(14,10,14,10); sl.addWidget(label(f"{len(all_items)} shortcuts",'tiletitle')); sl.addWidget(label(f"{sum(bool(s['favourite']) for s in all_items)} favourites",'muted')); sl.addStretch(); self.body.addWidget(summary)
            lookup={s['id']:s for s in all_items}; self.recent_section([lookup[i] for i in self.store.data['recent'] if i in lookup][:6])
        else:
            self.section('Search results' if q else self.category or 'All shortcuts',items)
            if self.category: self.body.addWidget(button('Show all shortcuts',lambda:self.navigate('Shortcuts')))
        self.body.addStretch()
    def filter_category(self,c):
        self.page='Shortcuts'; self.category=c
        for b in self.nav.buttons(): b.setChecked(b.property('page')=='Shortcuts')
        self.render()
    def section(self,title,items):
        self.body.addWidget(label(title,'section'))
        if not items: self.body.addWidget(label('Nothing here yet. Add or favourite a shortcut to get started.','muted')); return
        grid=QGridLayout(); grid.setSpacing(10)
        columns=5 if self.width()>=1250 else 4 if self.width()>=1000 else 3 if self.width()>=820 else 2
        for i,s in enumerate(items):
            tile=ShortcutTile(lambda s=s:self.run(s)); tile.setMinimumWidth(120); tile.setToolTip(s['target']); tile.setAccessibleName('Open '+s['name'])
            lay=QVBoxLayout(tile); lay.setContentsMargins(12,10,12,12); lay.setSpacing(6)
            top=QHBoxLayout(); icon=label(emoji_for(s)); icon.setStyleSheet('font-family: "Segoe UI Emoji"; font-size: 25px;'); top.addWidget(icon); top.addStretch()
            top.addWidget(button('★' if s['favourite'] else '☆',lambda checked=False,s=s:self.favourite(s),'mini')); top.addWidget(button('⋯',lambda checked=False,s=s:self.edit_menu(s),'mini')); lay.addLayout(top)
            title=label(s['name'],'tiletitle'); title.setWordWrap(True); lay.addWidget(title)
            detail=label(s['category']+' · '+s['kind'],'muted'); detail.setWordWrap(True); lay.addWidget(detail); lay.addStretch()
            grid.addWidget(tile,i//columns,i%columns)
        for j in range(columns): grid.setColumnStretch(j,1)
        self.body.addLayout(grid)
    def recent_section(self,items):
        self.body.addWidget(label('Recently used','section'))
        if not items: self.body.addWidget(label('Nothing here yet.','muted')); return
        for s in items:
            b=button(emoji_for(s)+'  '+s['name']+'   ·   '+s['category'],lambda checked=False,s=s:self.run(s),'recent'); b.setToolTip(s['target']); self.body.addWidget(b)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        if hasattr(self,'body'):
            bucket=lambda w: 5 if w>=1250 else 4 if w>=1000 else 3 if w>=820 else 2
            if bucket(event.oldSize().width())!=bucket(event.size().width()): self.render()
    def run(self,s):
        try: launch(s); self.store.record(s['id']); self.status.setText('Opened '+s['name']); self.render()
        except Exception as e: QMessageBox.warning(self,'Could not complete shortcut',str(e))
    def add(self):
        d=ShortcutDialog(self)
        if d.exec(): self.persist(d.result_data)
    def persist(self,s):
        try: self.store.upsert(s); self.render()
        except Exception as e: QMessageBox.warning(self,'Could not save',str(e))
    def favourite(self,s): self.persist(dict(s,favourite=not s['favourite']))
    def edit_menu(self,s):
        box=QMessageBox(self); box.setWindowTitle(s['name']); box.setText('Manage this shortcut'); edit=box.addButton('Edit',QMessageBox.ButtonRole.ActionRole); delete=box.addButton('Delete',QMessageBox.ButtonRole.DestructiveRole); box.addButton(QMessageBox.StandardButton.Cancel); box.exec()
        if box.clickedButton()==edit:
            d=ShortcutDialog(self,s)
            if d.exec(): self.persist(d.result_data)
        elif box.clickedButton()==delete and QMessageBox.question(self,'Delete shortcut','Remove this shortcut? This does not delete the target file.')==QMessageBox.StandardButton.Yes:
            try: self.store.delete(s['id']); self.render()
            except Exception as e: QMessageBox.warning(self,'Could not save',str(e))
