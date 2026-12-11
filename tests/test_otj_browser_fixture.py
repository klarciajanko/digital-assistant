"""Exercise the unchanged Playwright autofill on a local HTML test page."""
import shutil
import pytest
from app.oneadvanced import populate
from app.otj import ACTIVITIES

HTML='''<!doctype html><html><body>
<form class="mds-drawer" role="complementary">
<input id="activity-date" type="text" placeholder="dd/mm/yyyy">
<input id="activity-start-time" type="text">
<div id="hours"><input type="text"></div>
<div id="minutes"><input type="text"></div>
<div class="mds-select"><button type="button" class="mds-select__label" onclick="document.querySelector('[role=option]').hidden=false">Select...</button></div>
<div role="option" hidden onclick="document.querySelector('.mds-select__label').textContent=this.textContent;this.hidden=true">ACTIVITY</div>
<textarea id="impact"></textarea>
<button type="submit">Submit</button>
</form><script>window.submitCount=0;document.querySelector('form').onsubmit=e=>{e.preventDefault();window.submitCount++}</script>
</body></html>'''
ENTRY=dict(date='2026-12-07',start='09:30',hours=3,minutes=0,activity=ACTIVITIES[-1],impact='Mock test only — never submit.')


@pytest.fixture(scope='module')
def browser():
    api=pytest.importorskip('playwright.sync_api')
    with api.sync_playwright() as p:
        system_browser=shutil.which('chromium') or shutil.which('chromium-browser')
        try: b=p.chromium.launch(headless=True,**({'executable_path':system_browser} if system_browser else {}))
        except api.Error as exc: pytest.skip('Chromium unavailable: '+str(exc).splitlines()[0])
        yield b
        b.close()


@pytest.fixture
def page(browser):
    context=browser.new_context(); page=context.new_page()
    # No navigation or external requests: the form is entirely local HTML.
    context.route('**/*',lambda route:route.abort())
    page.set_content(HTML.replace('ACTIVITY',ENTRY['activity']))
    yield page; context.close()


def test_autofill_with_no_drawer_query_and_no_submission(page,monkeypatch):
    monkeypatch.setattr('app.oneadvanced.URL','about:blank')
    # Deliberately no query parameter: reproduces the fixed V0.3.3 URL check issue.
    populate(page,ENTRY)
    expected={'#activity-date':'07/12/2026','#activity-start-time':'09:30','#hours input':'3','#minutes input':'0','#impact':ENTRY['impact']}
    assert all(page.locator(selector).input_value()==value for selector,value in expected.items())
    assert page.locator('.mds-select__label').inner_text()==ENTRY['activity']
    assert page.evaluate('window.submitCount')==0
    with pytest.raises(RuntimeError,match='already contains values'): populate(page,ENTRY)
    assert page.evaluate('window.submitCount')==0


def test_autofill_refuses_wrong_page(page):
    with pytest.raises(RuntimeError,match='Timelog page'): populate(page,ENTRY)
