import json
from copy import deepcopy
from unittest.mock import Mock
import pytest
from app.dashboard import (APP_COLOURS, HOME_SECTIONS, DEFAULT_HOME_SECTIONS,
                           home_preferences, launcher_columns, shortcut_colour)
from app.storage import Store, new_shortcut
from app.productivity import TOOLS
from app.theme import THEMES, stylesheet


def test_additive_v05_migration(tmp_path):
    s=Store(tmp_path/'settings.json'); s.create_note(); s.set_theme('Sage'); s.set_sidebar_collapsed(True)
    s.toggle_tool('calculator'); s.record(s.data['shortcuts'][0]['id']); s.data['otj_semesters']={'example':[]}; s.data['unknown']={'keep':1}
    old=deepcopy(s.data); old.pop('home_sections'); s.path.write_text(json.dumps(old),encoding='utf-8')
    migrated=Store(s.path); migrated.save(); assert all(migrated.data[k]==v for k,v in old.items())
    assert migrated.data['home_sections']==DEFAULT_HOME_SECTIONS
    assert not migrated.data['home_sections']['recent']


def test_section_preferences_persist_without_changing_pins(tmp_path):
    s=Store(tmp_path/'settings.json'); original=deepcopy(s.data)
    for key in HOME_SECTIONS: s.set_home_section(key, not DEFAULT_HOME_SECTIONS[key])
    reloaded=Store(s.path); assert all(reloaded.data[k]==v for k,v in original.items() if k!='home_sections')
    assert reloaded.data['home_sections']=={k:not v for k,v in DEFAULT_HOME_SECTIONS.items()}
    with pytest.raises(ValueError): s.set_home_section('unknown',True)


def test_partial_preferences_and_future_keys():
    assert home_preferences({'notes':False,'future':123})=={**DEFAULT_HOME_SECTIONS,'notes':False,'future':123}
    assert home_preferences() is not DEFAULT_HOME_SECTIONS


@pytest.mark.parametrize('bad',[[], 'yes', {'recent':1}, {'notes':'false'}])
def test_invalid_preferences_not_overwritten(tmp_path,bad):
    s=Store(tmp_path/'settings.json'); s.data['home_sections']=bad; s.save(); before=s.path.read_bytes()
    with pytest.raises(ValueError): Store(s.path)
    assert s.path.read_bytes()==before


def test_rollback_visibility_and_capture(tmp_path,monkeypatch):
    s=Store(tmp_path/'settings.json'); s.save(); before=deepcopy(s.data); disk=s.path.read_bytes()
    monkeypatch.setattr(s,'save',Mock(side_effect=OSError('locked')))
    with pytest.raises(OSError): s.set_home_section('recent',True)
    with pytest.raises(OSError): s.create_note(title='Draft',body='keep',pinned=True)
    assert s.data==before and s.path.read_bytes()==disk


def test_quick_note_single_atomic_save(tmp_path,monkeypatch):
    s=Store(tmp_path/'settings.json'); original=s.save; spy=Mock(wraps=original); monkeypatch.setattr(s,'save',spy)
    ident=s.create_note(title='New',body='Quick capture',pinned=True); spy.assert_called_once()
    n=Store(s.path).data['notes'][0]; assert n['id']==ident and n['title']=='New' and n['body']=='Quick capture' and n['pinned']


@pytest.mark.parametrize('width,expected',[(0,3),(500,4),(740,6),(882,7),(1050,8),(1600,8)])
def test_responsive_columns(width,expected):
    assert launcher_columns(width)==expected


def test_icon_colour_coverage_and_contrast():
    def luminance(h):
        rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
        return sum(a*b for a,b in zip((.2126,.7152,.0722),(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb)))
    assert set(TOOLS).issubset(APP_COLOURS)
    assert len({APP_COLOURS[t] for t in TOOLS})==len(TOOLS)
    for colour in APP_COLOURS.values(): assert 1.05/(luminance(colour)+.05)>=3
    assert shortcut_colour(new_shortcut('X','University','Website','https://example.com'))!=shortcut_colour(new_shortcut('Y','Everyday','Folder','C:/test'))
    for theme in THEMES:
        css=stylesheet(theme); assert 'QFrame#launcherTile' in css and 'QFrame#widgetPanel' in css
