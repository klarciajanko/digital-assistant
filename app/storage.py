from pathlib import Path
import json, os, uuid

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
        self.data = {'shortcuts':[new_shortcut(*s, favourite=i<5) for i,s in enumerate(DEFAULTS)], 'recent':[]}
        if self.path.exists():
            loaded=json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(loaded,dict) or not isinstance(loaded.get('shortcuts'),list) or not isinstance(loaded.get('recent'),list):
                raise ValueError('Invalid configuration file. Your original file has not been changed.')
            required={'id','name','category','kind','target','icon','favourite'}
            if any(not isinstance(s,dict) or not required.issubset(s) for s in loaded['shortcuts']):
                raise ValueError('Invalid shortcut configuration.')
            self.data=loaded
    def save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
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
