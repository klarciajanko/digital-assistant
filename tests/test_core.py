import pytest
from app.storage import Store,new_shortcut
from app.actions import WebsiteAction,FolderAction,ApplicationAction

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
