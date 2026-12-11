import pytest
from datetime import datetime
from app.otj import validate_batch, DEFAULT_PRESETS
NOW=datetime(2026,12,11,18)
def entry(**kw): return dict(DEFAULT_PRESETS[0],date='2026-12-07',impact='Actual learning description',**kw) if not kw else {**entry(),**kw}
def test_valid(): validate_batch([entry(),entry(start='14:00')],NOW)
@pytest.mark.parametrize('changes',[{'date':'2026-12-12'},{'impact':''},{'minutes':60},{'hours':0},{'activity':'invalid'},{'date':'2026-12-11','start':'17:00'}])
def test_invalid(changes):
    with pytest.raises(ValueError): validate_batch([entry(**changes)],NOW)
def test_overlap():
    with pytest.raises(ValueError): validate_batch([entry(),entry(start='10:00')],NOW)
