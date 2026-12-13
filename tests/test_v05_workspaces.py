import json
from copy import deepcopy
from datetime import datetime
from unittest.mock import Mock
import pytest
from app.storage import Store
from app.workspaces import (new_workspace,new_resource,duplicate_workspace,moved,validate_workspace,validate_target,launch_resource,launch_selected,vscode_executable)
from app.otj import ACTIVITIES
from app.otj_review import review_text


def resources():
    return [new_resource('Documentation','Website','https://example.com/docs'),new_resource('Project','VS Code project','C:/projects/demo'),new_resource('Brief','File','C:/projects/brief.pdf')]


def test_additive_v04_migration(tmp_path):
    s=Store(tmp_path/'settings.json'); s.create_note(); s.set_theme('Sage'); s.toggle_tool('calculator'); s.record(s.data['shortcuts'][0]['id']); s.data['otj_semesters']={'Semester A':[{'name':'test preset'}]}; s.data['activity_google_url']='https://example.com'; s.data['unknown_setting']={'preserve':True}
    old=deepcopy(s.data); old.pop('workspaces'); old.pop('sidebar_collapsed'); s.path.write_text(json.dumps(old),encoding='utf-8')
    upgraded=Store(s.path); upgraded.save(); assert all(upgraded.data[k]==v for k,v in old.items()); assert upgraded.data['workspaces']==[] and upgraded.data['sidebar_collapsed'] is False


def test_workspace_crud_order_pin_and_sidebar(tmp_path):
    s=Store(tmp_path/'settings.json'); a=new_workspace('Uni',resources(),True); b=new_workspace('Other'); s.upsert_workspace(a); s.upsert_workspace(b); s.move_workspace(b['id'],-1); s.set_sidebar_collapsed(True)
    copy=s.copy_workspace(a['id']); s.upsert_workspace(dict(a,name='Renamed',pinned=False,resources=moved(a['resources'],0,1))); s.remove_workspace(b['id']); loaded=Store(s.path)
    assert [w['id'] for w in loaded.data['workspaces']]==[a['id'],copy]; updated,duplicate=loaded.data['workspaces']; assert updated['name']=='Renamed' and not updated['pinned']; assert updated['resources'][0]['name']=='Project'; assert duplicate['name']=='Uni (copy)' and not duplicate['pinned']; assert loaded.data['sidebar_collapsed']
    assert set(r['id'] for r in duplicate['resources']).isdisjoint(r['id'] for r in a['resources'])


def test_copy_isolation():
    a=new_workspace('Uni',resources()); b=duplicate_workspace(a); b['resources'][0]['name']='Changed'; assert a['resources'][0]['name']=='Documentation'


def test_failed_save_rolls_back(tmp_path,monkeypatch):
    s=Store(tmp_path/'settings.json'); s.save(); before=s.path.read_bytes(); monkeypatch.setattr(s,'save',Mock(side_effect=OSError('test')))
    with pytest.raises(OSError): s.upsert_workspace(new_workspace('X',resources()))
    with pytest.raises(OSError): s.set_sidebar_collapsed(True)
    assert not s.data['workspaces'] and not s.data['sidebar_collapsed'] and s.path.read_bytes()==before


@pytest.mark.parametrize('bad',[None,{'name':'bad'},dict(id='a',name='a',pinned=True,resources=[{'id':'r','name':'r','kind':'Shell','target':'test'}])])
def test_invalid_workspace_rejected(bad):
    with pytest.raises(ValueError): validate_workspace(bad)


def test_duplicate_resource_ids_rejected():
    r=resources()[0]
    with pytest.raises(ValueError): new_workspace('X',[r,r])


def test_malformed_disk_settings_not_overwritten(tmp_path):
    s=Store(tmp_path/'settings.json'); a=new_workspace('X'); s.data['workspaces']=[a,a]; s.save(); before=s.path.read_bytes()
    with pytest.raises(ValueError): Store(s.path)
    assert s.path.read_bytes()==before


def test_move_boundaries():
    assert moved([1,2,3],0,-1)==[1,2,3]; assert moved([1,2,3],2,1)==[1,2,3]; assert moved([1,2,3],1,-1)==[2,1,3]


def test_selective_launch_in_order_with_failure():
    w=new_workspace('X',resources()); a,b,c=w['resources']; calls=[]
    def launch(r):
        calls.append(r['id'])
        if r==a: raise OSError('browser failed')
    assert launch_selected(w,[c['id'],a['id']],launch)==[('Documentation','browser failed'),('Brief',None)]; assert calls==[a['id'],c['id']]; assert launch_selected(w,[],launch)==[]


def test_duplicate_names_do_not_affect_selection():
    a,b=[new_resource('Same','Website','https://example.com') for _ in range(2)]; w=new_workspace('X',[a,b]); runner=Mock(); launch_selected(w,[b['id']],runner); runner.assert_called_once_with(b)


def test_website_launch_requests_new_tab(monkeypatch):
    open_=Mock(return_value=True); monkeypatch.setattr('app.workspaces.webbrowser.open',open_); launch_resource(resources()[0]); open_.assert_called_once_with('https://example.com/docs',new=2)
    open_.return_value=False
    with pytest.raises(RuntimeError): launch_resource(resources()[0])


def test_file_and_folder_launch(tmp_path,monkeypatch):
    file=tmp_path/'brief.pdf'; file.write_bytes(b'example'); start=Mock(); monkeypatch.setattr('os.startfile',start,raising=False)
    launch_resource(new_resource('File','File',str(file))); start.assert_called_with(str(file.resolve())); launch_resource(new_resource('Folder','Folder',str(tmp_path))); start.assert_called_with(str(tmp_path))


def test_application_launch_no_shell(tmp_path,monkeypatch):
    exe=tmp_path/'app.exe'; exe.touch(); popen=Mock(); monkeypatch.setattr('app.actions.subprocess.Popen',popen); launch_resource(new_resource('App','Application',str(exe))); popen.assert_called_once_with([str(exe)],cwd=str(tmp_path),shell=False)


@pytest.mark.parametrize('kind',['Folder','File','VS Code project','Application'])
def test_missing_targets_rejected(tmp_path,kind):
    with pytest.raises(ValueError): validate_target(kind,str(tmp_path/'missing.exe'))


def test_invalid_web_target():
    with pytest.raises(ValueError): validate_target('Website','javascript:alert(1)')


@pytest.mark.parametrize('workspace_file',[False,True])
def test_vscode_arguments_no_shell(tmp_path,monkeypatch,workspace_file):
    project=tmp_path/'project with spaces'; project.mkdir(); target=project
    if workspace_file: target=project/'test.code-workspace'; target.touch()
    popen=Mock(); monkeypatch.setattr('app.workspaces.subprocess.Popen',popen); monkeypatch.setattr('app.workspaces.vscode_executable',lambda:'Code.exe'); launch_resource(new_resource('Project','VS Code project',str(target))); popen.assert_called_once_with(['Code.exe','--new-window',str(target.resolve())],shell=False)


def test_vscode_discovery_standard_install(tmp_path,monkeypatch):
    monkeypatch.setattr('app.workspaces.shutil.which',lambda _:None)
    for k in ('LOCALAPPDATA','ProgramFiles','ProgramFiles(x86)'): monkeypatch.delenv(k,raising=False)
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path)); exe=tmp_path/'Programs'/'Microsoft VS Code'/'Code.exe'; exe.parent.mkdir(parents=True); exe.touch(); assert vscode_executable()==str(exe); exe.unlink()
    with pytest.raises(RuntimeError): vscode_executable()


def test_otj_review_preserves_entries_and_totals(example_timetable):
    entries=[dict(s,date='2026-11-30',impact='Actual learning '+str(i)) for i,s in enumerate(example_timetable)]; original=deepcopy(entries); text=review_text(entries,datetime(2026,12,11)); assert '4 entries  |  5h 30m' in text and '30/11/2026' in text; assert all(e['name'] in text and e['impact'] in text and e['activity'] in text for e in entries); assert entries==original
    assert '1 entry  |  1h 30m' in review_text(entries[:1],datetime(2026,12,11))


@pytest.mark.parametrize('issue',['blank','future','overlap','none'])
def test_otj_review_rejects_invalid_entries(issue, example_timetable):
    e=dict(example_timetable[0],date='2026-11-30',impact='Actual learning'); entries=[e]
    if issue=='blank': e['impact']=''
    elif issue=='future': e['date']='2026-12-31'
    elif issue=='overlap': entries.append(dict(e))
    else: entries=[]
    with pytest.raises(ValueError): review_text(entries,datetime(2026,12,11))
