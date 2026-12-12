"""Local workspace records and explicit, ordered launch operations."""
from copy import deepcopy
from pathlib import Path
import os
import shutil
import subprocess
import uuid
import webbrowser
from .actions import ACTIONS

KINDS = ('Website', 'Application', 'File', 'Folder', 'VS Code project')


def new_resource(name, kind, target):
    return dict(id=str(uuid.uuid4()), name=name.strip(), kind=kind, target=target.strip())


def new_workspace(name, resources=(), pinned=False):
    result = dict(id=str(uuid.uuid4()), name=name.strip(), pinned=pinned, resources=deepcopy(list(resources)))
    validate_workspace(result)
    return result


def validate_workspace(workspace):
    if not isinstance(workspace, dict) or any(not isinstance(workspace.get(k), str) or not workspace[k].strip() for k in ('id','name')) or not isinstance(workspace.get('pinned'), bool) or not isinstance(workspace.get('resources'), list):
        raise ValueError('Invalid workspace configuration.')
    ids = set()
    for r in workspace['resources']:
        if not isinstance(r, dict) or any(not isinstance(r.get(k),str) or not r[k].strip() for k in ('id','name','kind','target')) or r['kind'] not in KINDS or r['id'] in ids:
            raise ValueError('Invalid workspace resource configuration.')
        ids.add(r['id'])


def duplicate_workspace(workspace):
    return new_workspace(workspace['name']+' (copy)', [new_resource(r['name'],r['kind'],r['target']) for r in workspace['resources']], False)


def moved(items, index, offset):
    result=list(items)
    if 0 <= index < len(result) and 0 <= index+offset < len(result):
        result[index],result[index+offset]=result[index+offset],result[index]
    return result


def validate_target(kind, target):
    if kind in ACTIONS: ACTIONS[kind].validate(target)
    elif kind=='File':
        if not Path(target).is_file(): raise ValueError('Choose an existing file.')
    elif kind=='VS Code project':
        p=Path(target)
        if not (p.is_dir() or (p.is_file() and p.suffix.lower()=='.code-workspace')):
            raise ValueError('Choose a project folder or .code-workspace file.')
    else: raise ValueError('Unknown resource type.')


def vscode_executable():
    candidates=[]
    for name in ('Code.exe','code','code.cmd'):
        found=shutil.which(name)
        if found:
            p=Path(found)
            if os.name!='nt' and name=='code': candidates.append(p)
            if p.suffix.lower()=='.exe': candidates.append(p)
            candidates.append(p.parent.parent/'Code.exe')
    for key in ('LOCALAPPDATA','ProgramFiles','ProgramFiles(x86)'):
        if os.environ.get(key):
            base=Path(os.environ[key]); candidates.extend([base/'Programs'/'Microsoft VS Code'/'Code.exe',base/'Microsoft VS Code'/'Code.exe'])
    for p in candidates:
        if p.is_file(): return str(p)
    raise RuntimeError('VS Code was not found. Install VS Code or add its command to PATH.')


def launch_resource(resource):
    kind,target=resource['kind'],resource['target']
    validate_target(kind,target)
    if kind=='Website':
        if not webbrowser.open(target,new=2): raise RuntimeError('Could not open the default browser.')
    elif kind in ACTIONS: ACTIONS[kind].execute(target)
    elif kind=='File':
        os.startfile(str(Path(target).resolve()))
    else:
        subprocess.Popen([vscode_executable(), '--new-window', str(Path(target).resolve())],shell=False)


def launch_selected(workspace, selected_ids, launcher=None):
    """Return per-resource outcomes. A failure does not hide other outcomes."""
    validate_workspace(workspace)
    launcher=launcher or launch_resource
    selected=set(selected_ids)
    results=[]
    for r in workspace['resources']:
        if r['id'] not in selected: continue
        try:
            launcher(r); results.append((r['name'],None))
        except Exception as exc:
            results.append((r['name'],str(exc)))
    return results
