from app.otj import semester_presets, validate_batch
from datetime import datetime

def test_saved_semester_b(example_timetable):
    presets=semester_presets({'otj_semesters': {'Semester B': example_timetable}})['Semester B']
    assert presets == example_timetable
    assert sum(p['hours']*60+p['minutes'] for p in presets)==330
    validate_batch([dict(p,date='2026-01-01',impact='Example') for p in presets],datetime(2026,1,2))

def test_migration():
    old=[{'name':'old'}]
    assert semester_presets({'otj_presets':old})['Semester A']==old
    assert semester_presets({})['Semester B']==[]
    assert semester_presets({})['Semester C']==[]
