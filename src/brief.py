"""Create a source-linked review inbox; no generative AI or publication."""
import datetime as dt
import json
from pathlib import Path
from selection import select_items, event_format
from formatting import display_text

ROOT=Path(__file__).resolve().parents[1]


def render_briefing(items, today):
    groups=select_items(items,today)
    groups['webinar']=[i for i in groups['event'] if event_format(i)=='online']
    groups['event']=[i for i in groups['event'] if event_format(i)!='online']
    lines=[f'# RIDA Radar – briefing ({today.isoformat()})','',
           '> Discovery candidates only. Verify dates, claims, event status and LinkedIn permalinks before sharing.', '',
           'News covers the previous 30 days, with the last 7 days first and WHO leading within each period. '
           'Conferences and other events cover the next 180 days; webinars and online seminars cover the next 30 days, soonest first. '
           'Undated leads remain in data/items.json and are excluded from recent news.']
    for kind,heading,limit in (
        ('last_7_days','Priority updates – last 7 days',30),
        ('last_30_days','Other updates – 8–30 days ago',30),
        ('event','Conferences & other events – by date',20),
        ('webinar','Webinars & online seminars – next 30 days',20),
    ):
        lines.extend(['',f'## {heading}'])
        for item in groups[kind][:limit]:
            date=item['event_date'] if kind in ('event','webinar') else item['published_date']
            title=display_text(item['title'])
            publisher=display_text(item.get('publisher') or item['source'])
            title += ' [Hybrid]' if event_format(item)=='hybrid' else ''
            lines.append(f'- **{date}** [{title}]({item["url"]}) ({publisher})')
        if not groups[kind]:lines.append('No eligible dated items in this section.')
    return '\n'.join(lines)+'\n'


def main():
    inbox=ROOT/'data'/'items.json'
    items=json.loads(inbox.read_text(encoding='utf-8')) if inbox.exists() else []
    today=dt.datetime.now(dt.timezone.utc).date()
    (ROOT/'output').mkdir(exist_ok=True)
    (ROOT/'output'/'latest.md').write_text(render_briefing(items,today),encoding='utf-8')
    print('Created output/latest.md')


if __name__=='__main__':
    main()
