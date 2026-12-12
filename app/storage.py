from pathlib import Path
import json, os, uuid
from .productivity import TOOLS, DEFAULT_PINNED
from .notes import new_note, timestamp
from .dashboard import HOME_SECTIONS, home_preferences
from .theme import THEMES, DEFAULT_THEME
from .workspaces import validate_workspace, duplicate_workspace, moved

DEFAULTS = [
    ('GitHub','Development','Website','https://github.com/','GH'),
    ('QMplus','University','Website','https://qmplus.qmul.ac.uk/','QM'),
    ('National Rail','Transport','Website','https://www.nationalrail.co.uk/','TR'),
    ('Personal projects','Development','Folder',r'C:\Personal-projects','PJ'),
    ('Calendar','Everyday','Website','https://calendar.google.com/','CA'),
    ('Theatre tickets','Entertainment','Website','https://officiallondontheatre.com/','TH'),
    ('Downloads','Everyday','Folder',str(Path.home() / 'Downloads'),'DL'),
]

def new_shortcut(name, category, kind, target, icon='', favourite=False):
    return dict(id=str(uuid.uuid4()), name=name, category=category, kind=kind, target=target, icon=icon or name[:2].upper(), favourite=favourite)

class Store:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path(os.getenv('LOCALAPPDATA') or Path.home()/'.local/share')/'DigitalAssistant'/'settings.json'
        self._backup_agenda = False
        self.data = {'shortcuts':[new_shortcut(*s, favourite=i<5) for i,s in enumerate(DEFAULTS)], 'recent':[]}
        if self.path.exists():
            loaded=json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(loaded,dict) or not isinstance(loaded.get('shortcuts'),list) or not isinstance(loaded.get('recent'),list):
                raise ValueError('Invalid configuration file. Your original file has not been changed.')
            required={'id','name','category','kind','target','icon','favourite'}
            if any(not isinstance(s,dict) or not required.issubset(s) for s in loaded['shortcuts']):
                raise ValueError('Invalid shortcut configuration.')
            self.data=loaded
        # Additive migration: retain existing shortcuts, recents, OTJ presets and Sheet settings.
        self.data.setdefault('theme', DEFAULT_THEME)
        if not isinstance(self.data['theme'],str) or self.data['theme'] not in THEMES: self.data['theme']=DEFAULT_THEME
        self.data.setdefault('pinned_tools', list(DEFAULT_PINNED))
        pins=self.data['pinned_tools']
        if not isinstance(pins,list) or any(not isinstance(t,str) for t in pins):
            raise ValueError('Invalid pinned tools configuration. Original file unchanged.')
        self.data['pinned_tools']=list(dict.fromkeys(t for t in pins if t in TOOLS))
        self.data.setdefault('notes', [])
        notes=self.data['notes']
        if not isinstance(notes,list) or any(not isinstance(n,dict) or any(not isinstance(n.get(k),str) for k in ('id','title','body','created','updated')) or not isinstance(n.get('pinned'),bool) for n in notes):
            raise ValueError('Invalid notes configuration. Original file unchanged.')
        if len({n['id'] for n in notes})!=len(notes):
            raise ValueError('Duplicate note IDs. Original file unchanged.')
        self.data.setdefault('workspaces', [])
        workspaces=self.data['workspaces']
        if not isinstance(workspaces,list): raise ValueError('Invalid workspace configuration.')
        for workspace in workspaces: validate_workspace(workspace)
        if len({w['id'] for w in workspaces})!=len(workspaces): raise ValueError('Duplicate workspace IDs.')
        sections = self.data.get('home_sections')
        self.data['home_sections']=home_preferences(sections)
        self._backup_agenda = self.path.exists() and 'agenda' not in (sections or {})
        self.data.setdefault('sidebar_collapsed', False)
        if not isinstance(self.data['sidebar_collapsed'],bool): raise ValueError('Invalid sidebar configuration.')
    def save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        if self._backup_agenda:
            from shutil import copy2
            backup = self.path.with_name('settings.before-agenda.json')
            if not backup.exists():
                copy2(self.path, backup)
            self._backup_agenda = False
        tmp=self.path.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.data,indent=2,ensure_ascii=False),encoding='utf-8')
        tmp.replace(self.path)
    def upsert(self, shortcut):
        self.data['shortcuts']=[s for s in self.data['shortcuts'] if s['id']!=shortcut['id']]+[shortcut]
        self.save()
    def delete(self, ident):
        self.data['shortcuts']=[s for s in self.data['shortcuts'] if s['id']!=ident]
        self.data['recent']=[i for i in self.data['recent'] if i!=ident]
        self.save()
    def record(self, ident):
        self.data['recent']=([ident]+[i for i in self.data['recent'] if i!=ident])[:10]
        self.save()

    def _replace(self, key, value):
        """Roll back in-memory changes if atomic persistence fails."""
        old=self.data[key]
        self.data[key]=value
        try: self.save()
        except Exception:
            self.data[key]=old
            raise
    def set_theme(self, theme):
        if theme not in THEMES: raise ValueError('Unknown theme')
        self._replace('theme',theme)
    def set_projects_folder(self, folder):
        if not Path(folder).is_absolute() or not Path(folder).is_dir():
            raise ValueError('Choose an existing projects folder.')
        if 'projects_folder' in self.data:
            self._replace('projects_folder', folder)
            return
        if self.path.exists():
            from shutil import copy2
            backup = self.path.with_name('settings.before-developer.json')
            if not backup.exists():
                copy2(self.path, backup)
        self.data['projects_folder'] = folder
        try:
            self.save()
        except Exception:
            del self.data['projects_folder']
            raise
    def set_reminders(self, value):
        from .reminders import preferences
        if preferences(value) != value:
            raise ValueError('Invalid desktop reminder settings.')
        key = 'desktop_reminders'
        if key in self.data:
            self._replace(key, value.copy())
            return
        if self.path.exists():
            from shutil import copy2
            backup = self.path.with_name('settings.before-reminders.json')
            if not backup.exists():
                copy2(self.path, backup)
        self.data[key] = value.copy()
        try:
            self.save()
        except Exception:
            del self.data[key]
            raise
    def save_event_preset(self, name, value):
        from .calendar_events import defaults, PRESETS
        if name not in PRESETS or defaults({name: value}, name) != value:
            raise ValueError('Invalid Calendar preset.')
        if 'event_presets' not in self.data and self.path.exists():
            from shutil import copy2
            backup = self.path.with_name('settings.before-calendar-presets.json')
            if not backup.exists():
                copy2(self.path, backup)
        saved = self.data.setdefault('event_presets', {})
        if not isinstance(saved, dict):
            raise ValueError('Cannot update damaged Calendar presets.')
        self._replace('event_presets', {**saved, name: value.copy()})
    def toggle_tool(self, ident):
        if ident not in TOOLS: raise ValueError('Unknown tool')
        pins=self.data['pinned_tools']
        self._replace('pinned_tools',[p for p in pins if p!=ident] if ident in pins else [*pins,ident])
    def create_note(self, *, title="", body="", pinned=False):
        note=dict(new_note(),title=title,body=body,pinned=pinned)
        self._replace('notes',[*self.data['notes'],note])
        return note['id']
    def update_note(self, ident, *, title, body, pinned):
        for note in self.data['notes']:
            if note['id']==ident:
                if (title,body,pinned)==(note['title'],note['body'],note['pinned']): return
                updated=dict(note,title=title,body=body,pinned=pinned,updated=timestamp())
                self._replace('notes',[updated if n['id']==ident else n for n in self.data['notes']])
                return
        raise KeyError('Note not found')
    def delete_note(self, ident):
        self._replace('notes',[n for n in self.data['notes'] if n['id']!=ident])

    def set_home_section(self, key, visible):
        if key not in HOME_SECTIONS: raise ValueError("Unknown homepage section")
        self._replace("home_sections",dict(self.data["home_sections"], **{key:bool(visible)}))

    def set_sidebar_collapsed(self, value):
        self._replace('sidebar_collapsed',bool(value))
    def upsert_workspace(self, workspace):
        from copy import deepcopy
        validate_workspace(workspace)
        workspace=deepcopy(workspace)
        items=self.data['workspaces']
        if any(w['id']==workspace['id'] for w in items):
            new=[workspace if w['id']==workspace['id'] else w for w in items]
        else: new=[*items,workspace]
        self._replace('workspaces',new)
    def remove_workspace(self, ident):
        self._replace('workspaces',[w for w in self.data['workspaces'] if w['id']!=ident])
    def copy_workspace(self, ident):
        copy=duplicate_workspace(next(w for w in self.data['workspaces'] if w['id']==ident))
        self.upsert_workspace(copy)
        return copy['id']
    def move_workspace(self, ident, offset):
        items=self.data['workspaces']
        index=next(i for i,w in enumerate(items) if w['id']==ident)
        self._replace('workspaces',moved(items,index,offset))
