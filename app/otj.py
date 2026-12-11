"""Validation for manually reviewed OTJ drafts."""
from datetime import date, datetime, timedelta

ACTIVITIES = ('Virtual Training Session','Trainer or assessor led training','Electronic or distance learning, or self-study','Coaching or mentoring','Guided learning with no trainer/assessor present','Gaining technical experience by doing my job','Review/feedback/support','Other','Furloughed','Traditional face-to-face session')
DEFAULT_PRESETS = [dict(name='University morning', start='09:30', hours=3, minutes=0, activity=ACTIVITIES[-1]), dict(name='University afternoon', start='14:00', hours=3, minutes=0, activity=ACTIVITIES[-1])]

SEM_B = [dict(name=name,start=start,hours=1,minutes=minutes,activity=ACTIVITIES[-1]) for name,start,minutes in [
    ('IOT4000U Software Engineering Tools, Techniques, and Practice — Lecture','10:00',30),
    ('IOT4000U Software Engineering Tools, Techniques, and Practice — Lab','11:30',30),
    ('IOT453U Quality Driven Development — Lecture','14:00',30),
    ('IOT4000U Software Engineering Tools, Techniques, and Practice — Lab','15:30',0),
]]

def semester_presets(data):
    return {'Semester A':data.get('otj_presets',DEFAULT_PRESETS), 'Semester B':SEM_B, 'Semester C':[], **data.get('otj_semesters',{})}

def validate(entry, now=None):
    now = now or datetime.now()
    day = date.fromisoformat(entry['date'])
    start = datetime.strptime(entry['start'], '%H:%M').time()
    h,m = entry['hours'],entry['minutes']
    if type(h) is not int or type(m) is not int or not 0 <= h <= 23 or not 0 <= m < 60 or h*60+m == 0:
        raise ValueError('Enter a positive duration with minutes from 0 to 59.')
    begin = datetime.combine(day,start); end = begin+timedelta(hours=h,minutes=m)
    if end > now or end.date()!=day: raise ValueError('Only completed sessions within the selected day can be logged.')
    if entry['activity'] not in ACTIVITIES: raise ValueError('Select a valid activity type.')
    if not entry['impact'].strip() or len(entry['impact'].encode('utf-16-le'))//2 > 2000: raise ValueError('Enter an actual learning description (1–2000 characters).')
    return begin,end

def validate_batch(entries, now=None):
    if not entries: raise ValueError('Select at least one session.')
    periods=sorted(validate(e,now) for e in entries)
    if any(a[1]>b[0] for a,b in zip(periods,periods[1:])): raise ValueError('Selected sessions overlap.')
