"""Google Sheets activity logger. No local copy of the activity log."""
from pathlib import Path
from datetime import date
import os


def connect(url, title):
    import gspread
    key = Path(os.environ['LOCALAPPDATA']) / 'DigitalAssistant' / 'credentials' / 'google-sheets.json'
    client = gspread.service_account(filename=str(key), scopes=['https://www.googleapis.com/auth/spreadsheets'])
    client.set_timeout(20)
    return client.open_by_url(url.strip()).worksheet(title.strip())


def validate_headers(ws):
    rows = ws.get('B2:D2')
    if not rows or [str(x).strip().casefold() for x in rows[0]] != ['date','thing','category']:
        raise ValueError('Expected Date, Thing, Category in B2:D2. No data was written.')


def rule_at(ws, row):
    name = "'" + ws.title.replace("'", "''") + "'"
    metadata = ws.spreadsheet.fetch_sheet_metadata(params={'ranges': f'{name}!D{row}', 'includeGridData': 'true', 'fields':'sheets(data(rowData(values(dataValidation))) )'.replace(' ', '')})
    data = metadata.get('sheets', [])
    try:
        return data[0]['data'][0]['rowData'][0]['values'][0].get('dataValidation')
    except (IndexError, KeyError):
        return None


def categories(ws):
    validate_headers(ws)
    rule = rule_at(ws, 3)
    cond = (rule or {}).get('condition', {})
    values = [v.get('userEnteredValue','') for v in cond.get('values', [])]
    if cond.get('type') == 'ONE_OF_LIST':
        options = values
    elif cond.get('type') == 'ONE_OF_RANGE' and len(values)==1:
        raw = ws.spreadsheet.values_get(values[0].lstrip('='))
        options = [str(v) for row in raw.get('values', []) for v in row if str(v).strip()]
    else:
        raise ValueError('Could not read the category dropdown in D3. Check its data validation settings.')
    options = list(dict.fromkeys(x for x in options if x.strip()))
    if not options: raise ValueError('The category dropdown is empty.')
    return options


def append_activity(ws, day, thing, category):
    day = date.fromisoformat(day)
    thing = thing.strip()
    if not thing: raise ValueError('Enter an activity description.')
    if category not in categories(ws): raise ValueError('Select a valid category from the spreadsheet.')
    rows = ws.get('B3:D', value_render_option='FORMULA')
    row = max([2] + [i for i, values in enumerate(rows, 3) if any(v != '' and v is not None for v in values)]) + 1
    if row > ws.row_count: raise ValueError('Add more rows to your sheet first.')
    existing = ws.get(f'B{row}:D{row}', value_render_option='FORMULA')
    if any(v != '' and v is not None for line in existing for v in line): raise ValueError('The target row is no longer empty. Retry after checking the sheet.')
    target = {'sheetId': ws.id, 'startRowIndex':row-1,'endRowIndex':row,'startColumnIndex':1,'endColumnIndex':4}
    requests = []
    if not rule_at(ws,row):
        requests.append({'copyPaste':{'source':{'sheetId':ws.id,'startRowIndex':2,'endRowIndex':3,'startColumnIndex':3,'endColumnIndex':4},'destination':dict(target,startColumnIndex=3),'pasteType':'PASTE_DATA_VALIDATION','pasteOrientation':'NORMAL'}})
    requests.append({'updateCells':{'range':target,'rows':[{'values':[{'userEnteredValue':{'numberValue':(day-date(1899,12,30)).days}}, {'userEnteredValue':{'stringValue':thing}}, {'userEnteredValue':{'stringValue':category}}]}],'fields':'userEnteredValue'}})
    requests.append({'repeatCell':{'range':dict(target,endColumnIndex=2),'cell':{'userEnteredFormat':{'numberFormat':{'type':'DATE','pattern':'dd/MM/yyyy'}}},'fields':'userEnteredFormat.numberFormat'}})
    ws.spreadsheet.batch_update({'requests':requests})
    return row
