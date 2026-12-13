import pytest
from app.calculator import calculate
from app.spreadsheet import SheetError, append_activity, categories, connect

class Fake:
    title='Sheet1'; id=1; row_count=100
    def __init__(self): self.spreadsheet=self; self.sent=None
    def get(self,r,**kwargs): return {'B2:D2':[['Date','Thing','Category']], 'B3:D':[['old','existing','Hardware'],[],['old','another','Programming']], 'B6:D6':[]}[r]
    def fetch_sheet_metadata(self,params):
        return {'sheets':[{'data':[{'rowData':[{'values':[{'dataValidation':{'condition':{'type':'ONE_OF_LIST','values':[{'userEnteredValue':'Hardware'},{'userEnteredValue':'Programming'}]}}}]}]}]}]}
    def batch_update(self,body): self.sent=body

def test_categories(): assert categories(Fake())==['Hardware','Programming']
def test_append():
    f=Fake(); assert append_activity(f,'2026-12-11','=literal','Programming')==6
    req=f.sent['requests'][0]['updateCells']; assert req['range']['startColumnIndex']==1; assert req['rows'][0]['values'][1]['userEnteredValue']=={'stringValue':'=literal'}
def test_invalid():
    f=Fake()
    with pytest.raises(ValueError): append_activity(f,'2026-12-11','test','Unknown')
    assert f.sent is None

def test_calculator(): assert calculate('(12+5)×3')==51

def test_invalid_service_account_error_omits_file_contents(tmp_path, monkeypatch):
    import gspread

    def invalid_key(*args, **kwargs):
        raise ValueError('dummy secret')

    key = tmp_path / 'google-sheets.json'
    key.write_text('{}', encoding='utf-8')
    monkeypatch.setattr(gspread, 'service_account', invalid_key)
    with pytest.raises(SheetError, match='Check the JSON file and its permissions') as error:
        connect('https://docs.google.com/spreadsheets/d/example/edit', 'Sheet1', key)
    assert 'dummy secret' not in str(error.value)
