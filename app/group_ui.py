"""Workspace editor and launch chooser. No changes to existing shortcuts."""
from copy import deepcopy
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QFormLayout,QLabel,QPushButton,QLineEdit,QComboBox,QCheckBox,QListWidget,QListWidgetItem,QDialogButtonBox,QFileDialog,QMessageBox,QInputDialog,QScrollArea,QWidget)
from .workspaces import KINDS,new_workspace,new_resource,validate_target,moved,launch_selected


def btn(text, slot, primary=False):
    b=QPushButton(text); b.clicked.connect(slot)
    if primary: b.setObjectName('primary')
    return b


def plain(text, style=''):
    l=QLabel(text); l.setTextFormat(Qt.TextFormat.PlainText); l.setWordWrap(True); l.setObjectName(style); return l


class ResourceDialog(QDialog):
    def __init__(self,parent,resource=None):
        super().__init__(parent); self.resource=resource; self.result_data=None
        self.setWindowTitle('Edit resource' if resource else 'Add resource'); self.setMinimumWidth(480)
        f=QFormLayout(self); self.name=QLineEdit(); self.kind=QComboBox(); self.kind.addItems(KINDS); self.target=QLineEdit()
        f.addRow('Name',self.name); f.addRow('Type',self.kind)
        row=QHBoxLayout(); row.addWidget(self.target,1); row.addWidget(btn('Browse',self.browse)); f.addRow('Target',row)
        self.hint=plain('','muted'); f.addRow(self.hint); self.kind.currentTextChanged.connect(self.update_hint)
        if resource:
            self.name.setText(resource['name']); self.kind.setCurrentText(resource['kind']); self.target.setText(resource['target'])
        self.update_hint()
        controls=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); controls.accepted.connect(self.save); controls.rejected.connect(self.reject); f.addRow(controls)
    def update_hint(self,*_):
        self.hint.setText({'Website':'Paste an http or https address.','Application':'Choose a Windows .exe file.','File':'Open a local file in its default application.','Folder':'Open a folder in File Explorer.','VS Code project':'Choose a project folder or paste a .code-workspace file path.'}[self.kind.currentText()])
    def browse(self):
        kind=self.kind.currentText()
        if kind=='Website': self.target.setFocus(); return
        if kind=='VS Code project':
            choice,ok=QInputDialog.getItem(self,'VS Code project','Open a folder or a workspace file?', ['Project folder','.code-workspace file'],0,False)
            if not ok: return
            if choice=='Project folder': value=QFileDialog.getExistingDirectory(self,'Choose project folder')
            else: value,_=QFileDialog.getOpenFileName(self,'Choose VS Code workspace',filter='VS Code workspace (*.code-workspace)')
        elif kind=='Folder': value=QFileDialog.getExistingDirectory(self,'Choose folder')
        else: value,_=QFileDialog.getOpenFileName(self,'Choose file',filter='Applications (*.exe)' if kind=='Application' else 'All files (*)')
        if value: self.target.setText(value)
    def save(self):
        try:
            name=self.name.text().strip(); kind=self.kind.currentText(); target=self.target.text().strip()
            if not name or not target: raise ValueError('Enter a name and target.')
            validate_target(kind,target)
            self.result_data=new_resource(name,kind,target)
            if self.resource: self.result_data['id']=self.resource['id']
            self.accept()
        except Exception as exc: QMessageBox.warning(self,'Check resource',str(exc))


class GroupDialog(QDialog):
    def __init__(self,parent,store,workspace=None):
        super().__init__(parent); self.store=store; self.workspace=workspace; self.result_data=None
        self.resources=deepcopy(workspace['resources']) if workspace else []
        self.setWindowTitle('Edit workspace' if workspace else 'New workspace'); self.resize(600,500)
        v=QVBoxLayout(self); v.addWidget(plain('Workspace','hero')); v.addWidget(plain('Group the resources you want to open together. Order matters: resources launch from top to bottom.','muted'))
        self.name=QLineEdit(workspace['name'] if workspace else ''); self.name.setPlaceholderText('e.g. University assignment'); v.addWidget(self.name)
        self.pin=QCheckBox('Show on Home'); self.pin.setChecked(workspace['pinned'] if workspace else True); v.addWidget(self.pin)
        self.list=QListWidget(); v.addWidget(self.list,1); self.list.itemDoubleClicked.connect(self.edit)
        row=QHBoxLayout(); row.addWidget(btn('+ Resource',self.add)); row.addWidget(btn('From shortcuts…',self.from_shortcut)); row.addStretch(); v.addLayout(row)
        row=QHBoxLayout()
        for title,slot in [('Edit',self.edit),('Remove',self.remove),('Move up',lambda:self.move(-1)),('Move down',lambda:self.move(1))]: row.addWidget(btn(title,slot))
        v.addLayout(row)
        controls=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); controls.accepted.connect(self.save); controls.rejected.connect(self.reject); v.addWidget(controls); self.refresh()
    def refresh(self,index=-1):
        self.list.clear()
        for r in self.resources:
            item=QListWidgetItem(r['name']+'  ·  '+r['kind']); item.setToolTip(r['target']); self.list.addItem(item)
        if self.resources: self.list.setCurrentRow(max(0,min(index,len(self.resources)-1)))
    def add(self):
        d=ResourceDialog(self)
        if d.exec(): self.resources.append(d.result_data); self.refresh(len(self.resources)-1)
    def from_shortcut(self):
        shortcuts=self.store.data['shortcuts']
        if not shortcuts: return
        choices=[f'{i+1}. {s["name"]} ({s["kind"]})' for i,s in enumerate(shortcuts)]
        chosen,ok=QInputDialog.getItem(self,'Add saved shortcut','Shortcut',choices,0,False)
        if ok:
            s=shortcuts[choices.index(chosen)]; self.resources.append(new_resource(s['name'],s['kind'],s['target'])); self.refresh(len(self.resources)-1)
    def edit(self,*_):
        i=self.list.currentRow()
        if i<0: return
        d=ResourceDialog(self,self.resources[i])
        if d.exec(): self.resources[i]=d.result_data; self.refresh(i)
    def remove(self):
        i=self.list.currentRow()
        if i>=0: self.resources.pop(i); self.refresh(i)
    def move(self,offset):
        i=self.list.currentRow()
        if 0<=i+offset<len(self.resources) and i>=0:
            self.resources=moved(self.resources,i,offset); self.refresh(i+offset)
    def save(self):
        try:
            self.result_data=new_workspace(self.name.text(),self.resources,self.pin.isChecked())
            if self.workspace: self.result_data['id']=self.workspace['id']
            self.accept()
        except ValueError as exc: QMessageBox.warning(self,'Check workspace',str(exc))


class LaunchDialog(QDialog):
    def __init__(self,parent,workspace):
        super().__init__(parent); self.workspace=workspace; self.setWindowTitle('Launch workspace'); self.resize(550,430)
        v=QVBoxLayout(self); v.addWidget(plain(workspace['name'],'hero')); v.addWidget(plain('Choose which resources to open. Websites open in your normal browser; tab handling depends on browser settings.','muted'))
        self.list=QListWidget(); v.addWidget(self.list,1)
        for r in workspace['resources']:
            item=QListWidgetItem(r['name']+'  ·  '+r['kind']); item.setData(Qt.ItemDataRole.UserRole,r['id']); item.setToolTip(r['target']); item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable); item.setCheckState(Qt.CheckState.Checked); self.list.addItem(item)
        row=QHBoxLayout(); row.addWidget(btn('Select all',lambda:self.check_all(True))); row.addWidget(btn('Clear',lambda:self.check_all(False))); row.addStretch(); v.addLayout(row)
        self.result=plain('','muted'); v.addWidget(self.result)
        row=QHBoxLayout(); row.addWidget(btn('Close',self.reject)); self.launch_button=btn('Launch selected',self.launch,True); row.addWidget(self.launch_button); v.addLayout(row)
        self.list.itemChanged.connect(self.update_count); self.update_count()
    def selected(self):
        return [self.list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.list.count()) if self.list.item(i).checkState()==Qt.CheckState.Checked]
    def update_count(self,*_):
        self.launch_button.setEnabled(bool(self.selected())); self.launch_button.setText(f'Launch {len(self.selected())} selected')
    def check_all(self,checked):
        for i in range(self.list.count()): self.list.item(i).setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
    def launch(self):
        selected=set(self.selected()); results=launch_selected(self.workspace,selected); failures=[f'{name}: {error}' for name,error in results if error is not None]
        self.result.setText(f'{len(results)-len(failures)} of {len(results)} launch requests succeeded.')
        if failures: QMessageBox.warning(self,'Some resources could not open','\n'.join(failures))
        # Uncheck successful launches to avoid accidentally opening them twice.
        attempted=[r['id'] for r in self.workspace['resources'] if r['id'] in selected]
        succeeded={ident for ident,(_,error) in zip(attempted,results) if error is None}
        for i,r in enumerate(self.workspace['resources']):
            if r['id'] in succeeded: self.list.item(i).setCheckState(Qt.CheckState.Unchecked)
