"""Visible browser autofill. Never submits a form."""
import json, sys, os, time, queue, threading
from pathlib import Path
from .otj import validate_batch
URL='https://myworkplace.oneadvanced.com/cloud-education/timelog'
HEADER=".mds-page-header button[aria-label='Add Hours']"
DRAWER=".mds-drawer[role='complementary']"

def type_into(locator,text):
    locator.click(); locator.press('Control+A'); locator.press('Backspace')
    locator.press_sequentially(text,delay=40); locator.press('Tab')

def get_form(page, first=False):
    drawer=page.locator(DRAWER)
    drawer.locator('#activity-date').wait_for(state='visible',timeout=10000)
    for selector in ('#activity-date','#activity-start-time','#hours input','#minutes input','#impact'):
        value=drawer.locator(selector).input_value().strip()
        if value not in ('','0','00','--:--','dd/mm/yyyy'):
            raise RuntimeError('Form already contains values. Cancel it and open a fresh Add Hours form.')
    if drawer.locator('.mds-select .mds-select__label').inner_text().strip() not in ('','Select...','Select…'):
        raise RuntimeError('Form already has an activity type. Open a fresh form.')
    return drawer

def populate(page, entry, first=False):
    from datetime import date
    from playwright.sync_api import expect
    if not page.evaluate('location.href').startswith(URL): raise RuntimeError('Open the OneAdvanced Timelog page first.')
    drawer=get_form(page,first)
    for selector,value in [('#activity-date',date.fromisoformat(entry['date']).strftime('%d/%m/%Y')),('#activity-start-time',entry['start']),('#hours input',str(entry['hours'])),('#minutes input',str(entry['minutes']))]:
        try:
            field=drawer.locator(selector); type_into(field,value)
            expect(field).to_have_value(value,timeout=3000)
        except Exception as exc:
            raise RuntimeError(f'Field {selector}: {type(exc).__name__}. Check the visible field and its expected value ({value}).') from exc
    try:
        drawer.locator('.mds-select .mds-select__label').click()
        page.get_by_role('option',name=entry['activity'],exact=True).click()
        expect(drawer.locator('.mds-select .mds-select__label')).to_have_text(entry['activity'],timeout=3000)
    except Exception as exc:
        raise RuntimeError(f'Activity type selection or verification failed ({type(exc).__name__}). Check the dropdown in the browser.') from exc
    try:
        impact=drawer.locator('#impact'); impact.fill(entry['impact']); expect(impact).to_have_value(entry['impact'],timeout=3000)
    except Exception as exc:
        raise RuntimeError(f'Impact field failed ({type(exc).__name__}).') from exc

def main():
    from playwright.sync_api import sync_playwright
    entries=json.loads(sys.stdin.readline()); validate_batch(entries)
    commands=queue.Queue()
    def read_commands():
        for line in sys.stdin: commands.put(line.strip())
        commands.put('finish')
    threading.Thread(target=read_commands,daemon=True).start()
    profile=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'DigitalAssistant'/'browser-profile'
    with sync_playwright() as p:
        context=p.chromium.launch_persistent_context(str(profile),headless=False)
        try:
            page=context.pages[0] if context.pages else context.new_page(); page.set_default_timeout(10000); page.goto(URL,wait_until='domcontentloaded')
            for index,entry in enumerate(entries,1):
                print(f'Ready: Log in if needed, open a fresh Add Hours form in the browser, then click Fill open form ({index}/{len(entries)}).',flush=True)
                while True:
                    if commands.get()!='next': return
                    try:
                        page.wait_for_timeout(100)  # Dispatch pending browser events.
                        candidates=[tab for tab in context.pages if not tab.is_closed() and tab.evaluate('location.href').startswith(URL)]
                        if len(candidates)!=1: raise RuntimeError('Keep exactly one Timelog tab open.')
                        page=candidates[0]; page.set_default_timeout(10000)
                        populate(page,entry,first=True)
                    except Exception as exc:
                        print('Ready: Autofill failed: '+str(exc).replace('\n',' ')+' Cancel any partial form, open a fresh form and retry.',flush=True)
                        # Wait for another explicit command, retaining the same entry.
                        continue
                    break
                print(f'Entry {index}/{len(entries)} filled. Review and submit or cancel in OneAdvanced. Nothing was submitted automatically.',flush=True)
            print('All drafts filled. Review the final entry in OneAdvanced, then close the browser.',flush=True)
            commands.get()
        finally: context.close()

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print('Autofill stopped: '+str(exc),flush=True); sys.exit(1)
