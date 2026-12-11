import json
from unittest.mock import Mock
import pytest
from app.storage import Store, new_shortcut
from app.notes import find_notes, display_title
from app.theme import THEMES, DEFAULT_THEME, stylesheet
from app.productivity import TOOLS, DEFAULT_PINNED, WORKSPACE
from app.actions import WebsiteAction


def test_migrate_033_preserves_every_existing_setting(tmp_path):
    path=tmp_path/'settings.json'
    shortcut=new_shortcut('Personal site','Everyday','Website','https://example.com', '🌐', True)
    old=dict(shortcuts=[shortcut],recent=[shortcut['id']],otj_presets=[{'name':'Lecture'}],
             otj_semesters={'Semester B':[{'name':'Lab'}]},activity_google_url='https://docs.google.com/spreadsheets/d/example',
             activity_google_sheet='My sheet',custom={'future':123})
    path.write_text(json.dumps(old),encoding='utf-8')
    store=Store(path); store.save(); reloaded=Store(path)
    assert all(reloaded.data[k]==v for k,v in old.items())
    assert reloaded.data['notes']==[]
    assert reloaded.data['theme']==DEFAULT_THEME
    assert reloaded.data['pinned_tools']==list(DEFAULT_PINNED)


@pytest.mark.parametrize('name',THEMES)
def test_theme_roundtrip_and_stylesheet(tmp_path,name):
    path=tmp_path/'settings.json'; store=Store(path)
    store.set_theme(name)
    assert Store(path).data['theme']==name
    css=stylesheet(name); assert '@' not in css
    for key in ('bg','fg','card','primary','accent','muted','field'):
        assert THEMES[name][key] in css


def test_invalid_theme(tmp_path):
    store=Store(tmp_path/'settings.json'); store.save(); before=store.path.read_bytes()
    with pytest.raises(ValueError): store.set_theme('Unknown')
    assert store.path.read_bytes()==before


def test_tool_pins_persist_independently_of_shortcuts(tmp_path):
    store=Store(tmp_path/'settings.json'); old=store.data['shortcuts'].copy()
    for ident in TOOLS: store.toggle_tool(ident)
    assert Store(store.path).data['pinned_tools']==[]
    store.toggle_tool('notes'); store.toggle_tool('workspace'); store.toggle_tool('notes')
    reloaded=Store(store.path); assert reloaded.data['pinned_tools']==['workspace']
    assert reloaded.data['shortcuts']==old
    with pytest.raises(ValueError): store.toggle_tool('unknown')


def test_note_create_edit_search_pin_delete_and_reload(tmp_path):
    store=Store(tmp_path/'settings.json')
    a=store.create_note(); b=store.create_note(); c=store.create_note()
    assert len({a,b,c})==3
    store.update_note(a,title='University',body='Éducation data\nPython 🐍',pinned=True)
    store.update_note(b,title='',body='First line\nSecond line',pinned=False)
    store.update_note(c,title='Shopping',body='Python book',pinned=False)
    reloaded=Store(store.path); notes=reloaded.data['notes']
    assert find_notes(notes)[0]['id']==a
    assert [n['id'] for n in find_notes(notes,'PYTHON')]==[a,c]
    assert [n['id'] for n in find_notes(notes,'éducation UNIVERSITY')]==[a]
    assert find_notes(notes,'unmatched')==[]
    assert display_title(next(n for n in notes if n['id']==b))=='First line'
    reloaded.delete_note(a)
    assert {n['id'] for n in Store(store.path).data['notes']}=={b,c}


def test_empty_and_duplicate_note_titles(tmp_path):
    s=Store(tmp_path/'settings.json'); a=s.create_note(); b=s.create_note()
    assert all(display_title(n)=='Untitled note' for n in s.data['notes'])
    for ident in (a,b): s.update_note(ident,title='Same',body='',pinned=False)
    assert len(find_notes(s.data['notes'],'same'))==2
    with pytest.raises(KeyError): s.update_note('missing',title='',body='',pinned=False)


def test_failed_save_rolls_back_and_retry(tmp_path,monkeypatch):
    s=Store(tmp_path/'settings.json'); ident=s.create_note(); original=s.path.read_bytes()
    save=s.save; monkeypatch.setattr(s,'save',Mock(side_effect=PermissionError('locked')))
    with pytest.raises(PermissionError): s.update_note(ident,title='draft',body='keep this',pinned=True)
    assert s.data['notes'][0]['title']=='' and s.path.read_bytes()==original
    with pytest.raises(PermissionError): s.toggle_tool('notes')
    assert 'notes' in s.data['pinned_tools']
    with pytest.raises(PermissionError): s.set_theme('Sage')
    assert s.data['theme']==DEFAULT_THEME
    monkeypatch.setattr(s,'save',save); s.update_note(ident,title='draft',body='keep this',pinned=True)
    assert Store(s.path).data['notes'][0]['body']=='keep this'


def test_malformed_notes_are_not_overwritten(tmp_path):
    s=Store(tmp_path/'settings.json'); s.data['notes']=[{'id':'broken'}]; s.save(); before=s.path.read_bytes()
    with pytest.raises(ValueError): Store(s.path)
    assert s.path.read_bytes()==before


@pytest.mark.parametrize('name,home,new',WORKSPACE)
def test_workspace_urls_launch_in_normal_browser(monkeypatch,name,home,new):
    opener=Mock(return_value=True); monkeypatch.setattr('app.actions.webbrowser.open',opener)
    WebsiteAction().execute(home); opener.assert_called_once_with(home)
    if new:
        WebsiteAction().execute(new); opener.assert_called_with(new)


def test_workspace_open_failure(monkeypatch):
    monkeypatch.setattr('app.actions.webbrowser.open',lambda _:False)
    with pytest.raises(RuntimeError): WebsiteAction().execute(WORKSPACE[0][1])


def test_theme_contrast():
    def lum(hexcolor):
        rgb=[int(hexcolor[i:i+2],16)/255 for i in (1,3,5)]
        linear=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
        return sum(x*y for x,y in zip(linear,(.2126,.7152,.0722)))
    def contrast(a,b):
        hi,lo=sorted((lum(a),lum(b)),reverse=True); return (hi+.05)/(lo+.05)
    for name,t in THEMES.items():
        for fg,bg in [('fg','bg'),('fg','field'),('fg','card'),('muted','bg'),('muted','card'),('accent','card'),('onprimary','primary'),('onselect','select')]:
            assert contrast(t[fg],t[bg])>=4.5,(name,fg,bg,contrast(t[fg],t[bg]))
