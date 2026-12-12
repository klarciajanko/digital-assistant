"""Pure review rendering shared by the staged OTJ dialog and its tests."""
from .otj import validate_batch


def review_text(entries, now=None):
    validate_batch(entries, now)
    total=sum(e['hours']*60+e['minutes'] for e in entries)
    date=entries[0]['date']
    year,month,day=date.split('-')
    count=f'{len(entries)} '+('entry' if len(entries)==1 else 'entries')
    lines=[f'{day}/{month}/{year}  |  {count}  |  {total//60}h {total%60}m','']
    for i,e in enumerate(entries,1):
        lines.extend([f"{i}. {e['name']}",f"{e['start']} · {e['hours']}h {e['minutes']}m",e['activity'],e['impact'],''])
    return '\n'.join(lines)
