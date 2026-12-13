import pytest

from app.otj import ACTIVITIES


@pytest.fixture
def example_timetable():
    return [
        dict(name=f'Example session {number}', start=start, hours=1, minutes=minutes, activity=ACTIVITIES[-1])
        for number, (start, minutes) in enumerate([('08:00', 30), ('10:00', 30), ('13:00', 30), ('16:00', 0)], 1)
    ]
