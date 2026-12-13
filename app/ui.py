from datetime import datetime
from functools import partial
from PySide6.QtCore import Qt,QSize
from PySide6.QtWidgets import QStyle
from PySide6.QtWidgets import (QMainWindow,QWidget,QFrame,QVBoxLayout,QHBoxLayout,QGridLayout,QLabel,QPushButton,QLineEdit,QComboBox,QCheckBox,QDialog,QFormLayout,QDialogButtonBox,QFileDialog,QMessageBox,QScrollArea,QButtonGroup,QApplication)
from .storage import new_shortcut
from .calendar_ui import CalendarController, CalendarPanel
from .agenda_ui import Agenda, AgendaPanel
from .developer_ui import GitDashboard, DeveloperPanel
from .reminder_ui import DesktopReminders, ReminderPanel
from .event_ui import EventDialog
from .tools_ui import ActivityDialog, CalculatorDialog
from .otj_ui import OTJDialog
from .karaoke import KaraokeDialog
from .actions import ACTIONS, launch
from .theme import THEMES, apply_theme
from .productivity import TOOLS
from .notes import find_notes, display_title
from .notes_ui import NotesDialog, QuickNoteDialog
from .workspace_ui import WorkspaceDialog
from .group_ui import GroupDialog,LaunchDialog
from .icons import icon as themed_icon,pixmap as themed_pixmap,app_pixmap
from .dashboard import HOME_SECTIONS, launcher_columns, shortcut_colour
from .search import SearchResult
from .search_ui import SearchField

TOOL_CATEGORIES={"Personal":("event","notes","workspace","calculator","karaoke"),"Development":("activity","otj"),"System":()}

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
        self.name=QLineEdit(); self.category=QComboBox(); self.category.addItems(sorted(set(CATEGORIES)|{s['category'] for s in parent.store.data['shortcuts']})); self.category.setCurrentText('Everyday'); self.kind=QComboBox(); self.kind.addItems(list(ACTIONS)); self.target=QLineEdit(); self.icon=QComboBox(); self.icon.setStyleSheet('font-family: "Segoe UI Emoji";'); [self.icon.addItem(e+"  "+n,e) for e,n in EMOJIS]; self.fav=QCheckBox('Show on home dashboard')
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
        super().__init__(); self.store=store; self.page='Home'; self.category=None; self.managing=False
        self.calendar = CalendarController(store.path.parent / 'credentials', self)
        self.agenda = Agenda(self.calendar)
        self.git_dashboard = GitDashboard(self)
        self.reminders = DesktopReminders(self)
        self.setWindowTitle('Digital Assistant'); self.resize(1120,720); self.setMinimumSize(760,500)
        root=QWidget(); self.setCentralWidget(root); outer=QHBoxLayout(root); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        self.sidebar=QFrame(); self.sidebar.setObjectName('sidebar'); side=QVBoxLayout(self.sidebar); side.setContentsMargins(9,18,9,14); side.setSpacing(7)
        self.logo=label('Digital Assistant','logo'); side.addWidget(self.logo)
        self.collapse=button('',self.toggle_sidebar,'nav'); self.collapse.setAccessibleName('Toggle sidebar'); self.collapse.setToolTip('Collapse or expand sidebar'); side.addWidget(self.collapse); side.addSpacing(12)
        self.nav=QButtonGroup(self); self.nav.setExclusive(True)
        for name in ('Home','Calendar','Workspaces','Shortcuts','Tools','Developer','Settings'):
            b=button(name,lambda checked=False,n=name:self.navigate(n),'nav'); b.setProperty('page',name); b.setAccessibleName(name); b.setToolTip(name); b.setIconSize(QSize(21,21)); b.setCheckable(True); self.nav.addButton(b); side.addWidget(b); b.setChecked(name=='Home')
        side.addStretch(); self.version=label('LOCAL · V0.7.2','muted'); side.addWidget(self.version); outer.addWidget(self.sidebar)
        main=QWidget(); mainlayout=QVBoxLayout(main); mainlayout.setContentsMargins(28,22,28,12); mainlayout.setSpacing(10); outer.addWidget(main,1)
        self.date_line=label('','dateLine'); mainlayout.addWidget(self.date_line)
        header=QHBoxLayout(); self.heading=label('Good evening!','hero'); header.addWidget(self.heading,1); self.manage_button=button('Manage',self.toggle_manage,'link'); self.manage_button.setCheckable(True); header.addWidget(self.manage_button); self.new_button=button('+ New shortcut',self.add_current,'primary'); header.addWidget(self.new_button); mainlayout.addLayout(header)
        self.subtitle=label('Your personal shortcuts, all in one place.','muted'); mainlayout.addWidget(self.subtitle)
        self.search = SearchField(self.search_candidates, main)
        self.search.textChanged.connect(self.update_search_filter)
        mainlayout.addWidget(self.search)
        mainlayout.addWidget(self.search.suggestions)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); self.content=QWidget(); self.body=QVBoxLayout(self.content); self.body.setContentsMargins(0,10,8,12); self.body.setSpacing(16); scroll.setWidget(self.content); mainlayout.addWidget(scroll,1)
        self.status=label('Ready','muted'); mainlayout.addWidget(self.status); self.update_sidebar(); self.render()
    def closeEvent(self, event):
        super().closeEvent(event)
        if event.isAccepted():
            self.reminders.stop()

    def navigate(self,page):
        self.page=page; self.category=None; self.managing=False; self.manage_button.setChecked(False)
        for b in self.nav.buttons(): b.setChecked(b.property('page')==page)
        self.search.clear(); self.render()
    def update_sidebar(self):
        collapsed=self.store.data['sidebar_collapsed']; theme=self.store.data['theme']
        self.sidebar.setFixedWidth(58 if collapsed else 166); self.logo.setVisible(not collapsed); self.version.setVisible(not collapsed)
        self.collapse.setText('' if collapsed else 'Collapse'); self.collapse.setIcon(themed_icon('sidebar',theme)); self.collapse.setIconSize(QSize(21,21))
        for b in self.nav.buttons():
            name=b.property('page'); b.setText('' if collapsed else name); b.setIcon(themed_icon(name,theme))
    def toggle_sidebar(self):
        try: self.store.set_sidebar_collapsed(not self.store.data['sidebar_collapsed']); self.update_sidebar(); self.render()
        except Exception as exc: QMessageBox.warning(self,'Cannot save sidebar',str(exc))
    def toggle_manage(self,checked):
        self.managing=checked; self.render()
    def add_current(self):
        if self.page=='Calendar': self.open_tool('event')
        elif self.page=='Workspaces': self.edit_workspace()
        else: self.add()
    def clear(self,layout):
        while layout.count():
            item=layout.takeAt(0)
            if item.widget():
                item.widget().hide(); item.widget().deleteLater()
            elif item.layout(): self.clear(item.layout())

    def search_candidates(self):
        for nav_button in self.nav.buttons():
            page = nav_button.property('page')
            yield SearchResult(page, 'Page', partial(self.navigate, page))
        for ident, (name, description, _) in TOOLS.items():
            yield SearchResult(name, 'Tool', partial(self.open_tool, ident), description)
        for shortcut in self.store.data['shortcuts']:
            details = f'{shortcut["category"]} {shortcut["kind"]}'
            yield SearchResult(shortcut['name'], 'Shortcut', partial(self.run, shortcut), details)
        for workspace in self.store.data['workspaces']:
            details = ' '.join(resource['name'] for resource in workspace['resources'])
            yield SearchResult(workspace['name'], 'Workspace', partial(self.launch_workspace, workspace), details)
        for note in self.store.data['notes']:
            yield SearchResult(display_title(note), 'Note', partial(self.open_note, note['id']), note['body'])

    def update_search_filter(self):
        if self.page in ('Home', 'Shortcuts', 'Workspaces'):
            self.render()

    def render(self,*_):
        self.clear(self.body); q=self.search.text().strip().lower(); all_items=self.store.data['shortcuts']; items=[s for s in all_items if q in ' '.join(str(s[k]) for k in ('name','category','kind')).lower() and (not self.category or s['category']==self.category)]
        hour=datetime.now().hour; self.heading.setText(('Good morning!' if hour<12 else 'Good afternoon!' if hour<18 else 'Good evening!') if self.page=='Home' else self.page)
        self.date_line.setText(datetime.now().strftime('%A, %d %B').replace(', 0',', ')); self.date_line.setVisible(self.page=='Home')
        self.new_button.setVisible(self.page in ('Home','Shortcuts','Workspaces')); self.new_button.setText('+ New workspace' if self.page=='Workspaces' else '+ New shortcut'); self.manage_button.setVisible(self.page in ('Home','Shortcuts','Workspaces')); self.manage_button.setText('Done' if self.managing else 'Manage'); self.manage_button.setToolTip('Show or hide pin and edit controls')
        self.subtitle.setText({'Home':'Your personal launchpad.','Developer':'Git status across your local projects.','Calendar':'Primary Google Calendar · UK time','Shortcuts':'Open and organise your saved shortcuts.','Tools':'Launch a tool or pin it to your homepage.','Settings':'Personalise your assistant.','Workspaces':'Open a collection of resources together.'}[self.page])
        self.subtitle.setVisible(self.page!='Home')
        if self.page=='Developer':
            self.body.addWidget(DeveloperPanel(self))
        elif self.page=='Calendar':
            self.new_button.setText('+ New event')
            self.new_button.show()
            self.body.addWidget(AgendaPanel(self))
        elif self.page=='Tools':
            for category,idents in TOOL_CATEGORIES.items():
                if idents: self.tool_section(category,idents)
        elif self.page=='Workspaces':
            self.workspace_section('Your workspaces',[w for w in self.store.data['workspaces'] if q in (w['name']+' '+' '.join(r['name'] for r in w['resources'])).lower()],show_empty=True)
        elif self.page=='Settings':
            self.body.addWidget(label('Appearance','section'))
            panel=QFrame(); panel.setObjectName('panel'); f=QFormLayout(panel); f.setContentsMargins(16,14,16,14)
            theme=QComboBox(); theme.setAccessibleName('Theme'); theme.addItems(list(THEMES)); theme.setCurrentText(self.store.data['theme']); theme.currentTextChanged.connect(self.change_theme); f.addRow('Theme',theme)
            hint=label('Changes take effect immediately and are saved for next time.','muted'); hint.setWordWrap(True); f.addRow(hint); self.body.addWidget(panel)
            self.body.addWidget(label('Homepage','section'))
            prefs=QFrame(); prefs.setObjectName('panel'); layout=QVBoxLayout(prefs); layout.setContentsMargins(16,14,16,14)
            layout.addWidget(label('Choose which sections appear on Home. Search still finds hidden items.','muted'))
            for key,name in HOME_SECTIONS.items():
                check=QCheckBox(name); check.setAccessibleName('Show '+name); check.setChecked(self.store.data['home_sections'][key]); check.toggled.connect(lambda checked,key=key:self.set_home_section(key,checked)); layout.addWidget(check)
            self.body.addWidget(prefs)
            self.body.addWidget(label('Google Calendar','section'))
            self.body.addWidget(CalendarPanel(self.calendar))
            self.body.addWidget(button('Edit event presets',lambda:EventDialog(self,editing=True).exec(),'link'))
            self.body.addWidget(label('Desktop reminders','section'))
            self.body.addWidget(ReminderPanel(self.reminders))
            self.body.addWidget(label('Local configuration','section')); path=label(str(self.store.path),'muted'); path.setWordWrap(True); path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse); self.body.addWidget(path); self.body.addWidget(label('Version 0.7.1 • Notes and preferences are saved locally','muted'))
        elif self.page=='Home' and not q and not self.category:
            self.render_home(items,all_items)
        else:
            if self.page=='Home' and q:
                matches=[ident for ident,(name,description,_) in TOOLS.items() if q in (name+' '+description).lower()]
                if matches: self.tool_section('Matching tools',matches)
                self.note_section('Matching notes',find_notes(self.store.data['notes'],q),show_empty=False)
                self.workspace_section('Matching workspaces',[w for w in self.store.data['workspaces'] if q in (w['name']+' '+' '.join(r['name'] for r in w['resources'])).lower()])
            if self.page=='Shortcuts' and not q and not self.category:
                self.body.addWidget(label('Browse categories','section')); cats=QGridLayout()
                for i,c in enumerate(sorted({s['category'] for s in all_items})): cats.addWidget(button(c,lambda checked=False,c=c:self.filter_category(c)),i//3,i%3)
                self.body.addLayout(cats)
            self.section('Matching shortcuts' if q else self.category or 'All shortcuts',items)
            if self.category: self.body.addWidget(button('Show all shortcuts',lambda:self.navigate('Shortcuts')))
        if self.page=='Shortcuts': self.subtitle.setText(f'{len(all_items)} shortcuts · {sum(bool(s["favourite"]) for s in all_items)} favourites')
        self.body.addStretch()
    def set_home_section(self,key,visible):
        try: self.store.set_home_section(key,visible)
        except Exception as exc:
            QMessageBox.warning(self,'Cannot save homepage preferences',str(exc)); self.render()
    def change_theme(self,name):
        try: self.store.set_theme(name)
        except Exception as exc:
            QMessageBox.warning(self,'Cannot save theme',str(exc)); self.render(); return
        apply_theme(QApplication.instance(),name,self); self.update_sidebar(); self.status.setText('Theme: '+name)

    def open_tool(self,ident):
        if ident == 'event':
            dialog = EventDialog(self)
            if self.page == 'Calendar' and self.agenda.selected:
                dialog.first.setDate(self.agenda.selected)
            if dialog.exec():
                self.agenda.clear()
            return
        factories={'notes':lambda:NotesDialog(self,self.store), 'workspace':lambda:WorkspaceDialog(self),
                   'calculator':lambda:CalculatorDialog(self), 'activity':lambda:ActivityDialog(self,self.store),
                   'karaoke':lambda:KaraokeDialog(self), 'otj':lambda:OTJDialog(self,self.store)}
        if ident=='notes' and self.page=='Home' and not self.search.text().strip():
            self.quick_note(); return
        factories[ident]().exec()
        if ident=='notes': self.render()

    def quick_note(self):
        d=QuickNoteDialog(self,self.store); d.exec()
        if d.manage_requested: NotesDialog(self,self.store).exec()
        self.render()

    def toggle_tool(self,ident):
        try: self.store.toggle_tool(ident); self.render()
        except Exception as exc: QMessageBox.warning(self,'Cannot save pin',str(exc))

    def icon_label(self,name):
        w=label(''); w.setPixmap(themed_pixmap(name,self.store.data['theme'])); w.setFixedSize(25,25); return w
    def available_width(self, width=None):
        return (self.width() if width is None else width)-(58 if self.store.data['sidebar_collapsed'] else 166)-72

    def section_heading(self,title,layout,action=None):
        row=QHBoxLayout(); row.addWidget(label(title,'section'),1)
        if action: row.addWidget(button(action[0],action[1],'link'))
        layout.addLayout(row)

    def launcher_tile(self,name,callback,icon_name,colour=None,emoji=None,description='',accessible=None):
        tile=ShortcutTile(callback); tile.setObjectName('launcherTile'); tile.setAccessibleName(accessible or 'Open '+name); tile.setToolTip(description or name)
        layout=QVBoxLayout(tile); layout.setContentsMargins(5,7,5,7); layout.setSpacing(6); layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        ico=label(emoji or '')
        if emoji:
            ico.setStyleSheet(f'background: {colour}; border-radius: 13px; font-family: "Segoe UI Emoji"; font-size: 23px;')
        else: ico.setPixmap(app_pixmap(icon_name,46,colour))
        ico.setFixedSize(46,46); ico.setAlignment(Qt.AlignmentFlag.AlignCenter); ico.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(ico,0,Qt.AlignmentFlag.AlignHCenter)
        short=name if len(name)<=34 else name[:31]+'…'
        heading=label(short,'launcherTitle')
        heading.setWordWrap(True)
        heading.setAlignment(Qt.AlignmentFlag.AlignHCenter|Qt.AlignmentFlag.AlignTop)
        heading.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(heading)
        heading.ensurePolished()
        title_height=heading.heightForWidth(108)
        if self.managing or self.page=='Tools':
            # Align the controls below two lines, allowing longer titles to grow.
            metrics=heading.fontMetrics()
            # Qt rounds fractional font heights up when wrapping at scaled DPI.
            title_height=max(title_height,2*(metrics.height()+1))
        heading.setMinimumHeight(title_height)
        tile.setMinimumHeight(96); tile.setMaximumWidth(128)
        return tile,layout

    def launcher_grid(self,tiles,layout):
        grid=QGridLayout(); grid.setHorizontalSpacing(8); grid.setVerticalSpacing(5)
        columns=launcher_columns(self.available_width())
        for i,tile in enumerate(tiles): grid.addWidget(tile,i//columns,i%columns)
        for c in range(columns): grid.setColumnStretch(c,1)
        layout.addLayout(grid)

    def tool_section(self,title,idents):
        self.section_heading(title,self.body,('All tools',lambda:self.navigate('Tools')) if self.page=='Home' and title=='Quick actions' else None)
        if not idents:
            self.body.addWidget(label('Pin your favourite tools from the Tools page.','muted')); return
        tiles=[]
        for ident in idents:
            name,description,_=TOOLS[ident]; pinned=ident in self.store.data['pinned_tools']
            tile,layout=self.launcher_tile(name,lambda ident=ident:self.open_tool(ident),ident,description=description)
            if self.managing or self.page=='Tools':
                pin=button('★' if pinned else '☆',lambda checked=False,ident=ident:self.toggle_tool(ident),'mini'); pin.setToolTip(('Unpin ' if pinned else 'Pin ')+name); pin.setAccessibleName(('Unpin ' if pinned else 'Pin ')+name); layout.addWidget(pin,0,Qt.AlignmentFlag.AlignHCenter)
            tiles.append(tile)
        self.launcher_grid(tiles,self.body)

    def widget_panel(self):
        frame=QFrame(); frame.setObjectName('widgetPanel'); layout=QVBoxLayout(frame); layout.setContentsMargins(12,10,12,10); layout.setSpacing(4); return frame,layout

    def render_home(self,items,all_items):
        prefs=self.store.data['home_sections']
        if self.managing:
            row=QHBoxLayout(); row.addWidget(label('Manage pins and shortcuts.','muted'),1); row.addWidget(button('Homepage settings',lambda:self.navigate('Settings'),'link')); self.body.addLayout(row)
        if prefs['actions']: self.tool_section('Quick actions',self.store.data['pinned_tools'])
        if prefs['agenda']:
            self.body.addWidget(AgendaPanel(self, compact=True))
        pinned_workspaces=[w for w in self.store.data['workspaces'] if w['pinned']]
        pinned_notes=[n for n in find_notes(self.store.data['notes']) if n['pinned']]
        groups=[]
        if prefs['workspaces'] and pinned_workspaces:
            widget=QWidget(); layout=QVBoxLayout(widget); layout.setContentsMargins(0,0,0,0); layout.setSpacing(7)
            self.workspace_section('Workspaces',pinned_workspaces,target=layout); groups.append(widget)
        if prefs['notes'] and pinned_notes:
            widget=QWidget(); layout=QVBoxLayout(widget); layout.setContentsMargins(0,0,0,0); layout.setSpacing(7)
            self.note_section('Pinned notes',pinned_notes,target=layout); groups.append(widget)
        if groups:
            group_layout=QHBoxLayout() if self.available_width()>=750 else QVBoxLayout(); group_layout.setSpacing(18)
            for widget in groups: group_layout.addWidget(widget,1,Qt.AlignmentFlag.AlignTop)
            self.body.addLayout(group_layout)
        if prefs['favourites']: self.section('Favourites',[s for s in items if s['favourite']])
        if prefs['recent']:
            lookup={s['id']:s for s in all_items}; recent=[lookup[i] for i in self.store.data['recent'] if i in lookup][:4]
            if recent: self.recent_section(recent)
        if not any(prefs[k] for k in HOME_SECTIONS): self.body.addWidget(button('Choose homepage sections',lambda:self.navigate('Settings'),'link'))

    def workspace_section(self,title,items,show_empty=False,target=None):
        if not items and not show_empty: return
        target=self.body if target is None else target
        self.section_heading(title,target,('View all',lambda:self.navigate('Workspaces')) if self.page=='Home' and title=='Workspaces' else None)
        if not items:
            target.addWidget(label('No workspaces yet. Create one to group your resources.','muted')); return
        panel,container=self.widget_panel()
        for w in items:
            tile=ShortcutTile(lambda w=w:self.launch_workspace(w)); tile.setObjectName('workspaceRow'); tile.setAccessibleName('Launch '+w['name']); row=QHBoxLayout(tile); row.setContentsMargins(6,5,6,5); row.setSpacing(10)
            ico=label(''); ico.setPixmap(app_pixmap('Workspaces',34)); ico.setFixedSize(34,34); row.addWidget(ico)
            text=QVBoxLayout(); text.setSpacing(2); short_name=w['name'] if len(w['name'])<=40 else w['name'][:37]+'…'; title_label=label(short_name,'tiletitle'); title_label.setWordWrap(True); tile.setToolTip(w['name']+' · Select resources'); text.addWidget(title_label); text.addWidget(label(str(len(w['resources']))+' resources','muted')); row.addLayout(text,1)
            launch_all=button('▶',lambda checked=False,w=w:self.launch_all(w),'mini'); launch_all.setToolTip('Launch all resources'); launch_all.setEnabled(bool(w['resources'])); launch_all.setAccessibleName('Launch all '+w['name']); row.addWidget(launch_all)
            if self.managing or self.page=='Workspaces':
                menu=button('⋯',lambda checked=False,w=w:self.workspace_menu(w),'mini'); menu.setAccessibleName('Manage '+w['name']); row.addWidget(menu)
            container.addWidget(tile)
        target.addWidget(panel)
    def launch_all(self,w):
        from .workspaces import launch_selected
        results=launch_selected(w,[r['id'] for r in w['resources']]); failures=[f'{n}: {e}' for n,e in results if e is not None]; self.status.setText(f'{len(results)-len(failures)} of {len(results)} launch requests succeeded.')
        if failures: QMessageBox.warning(self,'Some resources could not open','\n'.join(failures))
    def launch_workspace(self,w):
        LaunchDialog(self,w).exec()
    def edit_workspace(self,w=None):
        d=GroupDialog(self,self.store,w)
        if d.exec():
            try: self.store.upsert_workspace(d.result_data); self.render()
            except Exception as exc: QMessageBox.warning(self,'Cannot save workspace',str(exc))
    def workspace_menu(self,w):
        box=QMessageBox(self); box.setWindowTitle(w['name']); box.setText('Manage workspace')
        actions={}
        for name in ('Edit','Duplicate','Unpin from Home' if w['pinned'] else 'Pin to Home','Move up','Move down','Delete'):
            actions[box.addButton(name,QMessageBox.ButtonRole.ActionRole)]=name
        box.addButton(QMessageBox.StandardButton.Cancel); box.exec(); choice=actions.get(box.clickedButton())
        try:
            if choice=='Edit': self.edit_workspace(w); return
            if choice=='Duplicate': self.store.copy_workspace(w['id'])
            elif choice in ('Pin to Home','Unpin from Home'): self.store.upsert_workspace(dict(w,pinned=not w['pinned']))
            elif choice in ('Move up','Move down'): self.store.move_workspace(w['id'],-1 if choice=='Move up' else 1)
            elif choice=='Delete' and QMessageBox.question(self,'Delete workspace','Remove this workspace? No files will be deleted.')==QMessageBox.StandardButton.Yes: self.store.remove_workspace(w['id'])
            self.render()
        except Exception as exc: QMessageBox.warning(self,'Cannot change workspace',str(exc))

    def note_section(self,title,notes,show_empty=False,target=None):
        if not notes and not show_empty: return
        target=self.body if target is None else target
        self.section_heading(title,target,('View all',lambda:self.manage_notes()) if title=='Pinned notes' else None)
        panel,layout=self.widget_panel()
        for note in notes:
            name=display_title(note); limit=34 if target is not self.body and self.available_width()>=750 else 65; short=name[:limit]+('…' if len(name)>limit else '')
            b=button(short,lambda checked=False,ident=note['id']:self.open_note(ident),'recent'); b.setIcon(themed_icon('notes',self.store.data['theme'])); b.setToolTip(name); b.setAccessibleName('Open note '+name); layout.addWidget(b)
        target.addWidget(panel)

    def manage_notes(self):
        NotesDialog(self,self.store).exec(); self.render()

    def open_note(self,ident):
        NotesDialog(self,self.store,ident).exec(); self.render()

    def filter_category(self,c):
        self.page='Shortcuts'; self.category=c; self.managing=False; self.manage_button.setChecked(False)
        for b in self.nav.buttons(): b.setChecked(b.property('page')=='Shortcuts')
        self.render()
    def section(self,title,items):
        self.section_heading(title,self.body,('View all',lambda:self.navigate('Shortcuts')) if title=='Favourites' else None)
        if not items: self.body.addWidget(label('No matching shortcuts.' if self.search.text().strip() else 'Nothing here yet. Add or favourite a shortcut to get started.','muted')); return
        tiles=[]
        for s in items:
            tile,layout=self.launcher_tile(s['name'],lambda s=s:self.run(s),s['kind'],shortcut_colour(s),s['icon'] if s.get('icon') in dict(EMOJIS) else None,s['target'])
            if self.managing:
                controls=QHBoxLayout(); controls.setSpacing(2); controls.addStretch()
                fav=button('★' if s['favourite'] else '☆',lambda checked=False,s=s:self.favourite(s),'mini'); fav.setAccessibleName(('Unfavourite ' if s['favourite'] else 'Favourite ')+s['name']); fav.setToolTip('Toggle favourite'); controls.addWidget(fav)
                menu=button('⋯',lambda checked=False,s=s:self.edit_menu(s),'mini'); menu.setAccessibleName('Manage '+s['name']); controls.addWidget(menu); controls.addStretch(); layout.addLayout(controls)
            tiles.append(tile)
        self.launcher_grid(tiles,self.body)
    def recent_section(self,items):
        self.section_heading('Recently used',self.body)
        if not items: return
        panel,layout=self.widget_panel()
        for s in items:
            b=button(s['name']+'   ·   '+s['category'],lambda checked=False,s=s:self.run(s),'recent'); b.setToolTip(s['target']); layout.addWidget(b)
        self.body.addWidget(panel)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        if hasattr(self,'body'):
            bucket=lambda w: (launcher_columns(self.available_width(w)),self.available_width(w)>=750)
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
