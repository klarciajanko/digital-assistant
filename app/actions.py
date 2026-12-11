import os, subprocess, webbrowser
from pathlib import Path
from urllib.parse import urlsplit

class BaseAction:
    def validate(self,target): raise NotImplementedError
    def execute(self,target): raise NotImplementedError

class WebsiteAction(BaseAction):
    def validate(self,target):
        u=urlsplit(target)
        if u.scheme not in ('http','https') or not u.hostname or u.username or u.password:
            raise ValueError('Enter a valid http:// or https:// website address without embedded credentials.')
    def execute(self,target):
        self.validate(target)
        if not webbrowser.open(target): raise RuntimeError('Could not open the default browser.')

class FolderAction(BaseAction):
    def validate(self,target):
        if not Path(target).is_dir(): raise ValueError('Folder does not exist: '+target)
    def execute(self,target):
        self.validate(target)
        os.startfile(target)

class ApplicationAction(BaseAction):
    def validate(self,target):
        p=Path(target)
        if not p.is_file() or p.suffix.lower()!='.exe' or not p.is_absolute():
            raise ValueError('Choose an existing application (.exe) using its full path.')
    def execute(self,target):
        self.validate(target)
        subprocess.Popen([target],cwd=str(Path(target).parent),shell=False)

ACTIONS={'Website':WebsiteAction(),'Folder':FolderAction(),'Application':ApplicationAction()}

def launch(shortcut):
    ACTIONS[shortcut['kind']].execute(shortcut['target'])
