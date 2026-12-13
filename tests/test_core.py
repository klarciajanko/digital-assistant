import json
import pytest
from app.storage import Store,new_shortcut
from app.actions import WebsiteAction,FolderAction,ApplicationAction
from app.otj import DEFAULT_PRESETS, semester_presets

def test_persistence(tmp_path):
    path=tmp_path/'settings.json'; s=Store(path); item=new_shortcut('Test','Everyday','Website','https://example.com',favourite=True); s.upsert(item); s.record(item['id']); loaded=Store(path); assert item in loaded.data['shortcuts']; assert loaded.data['recent'][0]==item['id']; loaded.delete(item['id']); assert item not in Store(path).data['shortcuts']; assert item['id'] not in Store(path).data['recent']

def test_recent_unique(tmp_path):
    s=Store(tmp_path/'settings.json'); ident=s.data['shortcuts'][0]['id']; s.record(ident); s.record(ident); assert s.data['recent']==[ident]

@pytest.mark.parametrize('target',['file:///a','javascript:alert(1)','https://','https://user:pass@example.com'])
def test_invalid_url(target):
    with pytest.raises(ValueError): WebsiteAction().validate(target)

def test_valid_url(): WebsiteAction().validate('https://example.com')
def test_folder(tmp_path):
    FolderAction().validate(str(tmp_path))
    with pytest.raises(ValueError): FolderAction().validate(str(tmp_path/'missing'))
def test_invalid_application(tmp_path):
    with pytest.raises(ValueError): ApplicationAction().validate(str(tmp_path/'missing.exe'))
def test_invalid_config(tmp_path):
    path=tmp_path/'settings.json'; path.write_text('broken');
    with pytest.raises(ValueError): Store(path)
    assert path.read_text()=='broken'

def test_fresh_defaults_persist(tmp_path):
    path = tmp_path / 'settings.json'
    Store(path).save()
    saved = Store(path).data
    assert [item['target'] for item in saved['shortcuts']] == [
        'https://github.com/', 'https://calendar.google.com/',
    ]
    assert 'projects_folder' not in saved
    assert saved['otj_start_mode'] == 'Single entry'
    assert semester_presets(saved) == {'Semester A': [], 'Semester B': [], 'Semester C': []}

def test_legacy_settings_keep_shortcuts_and_saved_otj_timetable(tmp_path, example_timetable):
    path = tmp_path / 'settings.json'
    shortcut = new_shortcut('My projects', 'Development', 'Folder', str(tmp_path), favourite=True)
    path.write_text(json.dumps({
        'shortcuts': [shortcut],
        'recent': [shortcut['id']],
        'projects_folder': str(tmp_path),
        'home_sections': {'agenda': False},
        'otj_semesters': {'Semester B': example_timetable},
    }), encoding='utf-8')
    Store(path).save()
    saved = Store(path).data
    assert saved['shortcuts'] == [shortcut]
    assert saved['recent'] == [shortcut['id']]
    assert saved['projects_folder'] == str(tmp_path)
    assert 'otj_start_mode' not in saved
    assert saved['otj_semesters'] == {'Semester B': example_timetable}
    assert semester_presets(saved) == {'Semester A': DEFAULT_PRESETS, 'Semester B': example_timetable, 'Semester C': []}
