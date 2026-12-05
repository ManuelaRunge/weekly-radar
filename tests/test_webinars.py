import datetime as dt
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from selection import event_format, item_kind
from public_feed import build_public_feed, topic_score
from collect import parse_cards
from brief import render_briefing

class WebinarTests(unittest.TestCase):
    def test_horizons_and_hybrid_precedence(self):
        today=dt.date(2026,12,5)
        item=dict(title='Malaria webinar',url='https://example.org/a',source='Example',event_date='2027-01-04')
        self.assertEqual(item_kind(item,today),'event')
        self.assertEqual(item_kind(dict(item,event_date='2027-01-05'),today),'event')
        self.assertIsNone(item_kind(dict(item,event_date='2027-06-04'),today))
        self.assertEqual(event_format(dict(item,title='Malaria seminar')),'unknown')
        hybrid=dict(item,url='https://example.org/b',title='Hybrid malaria webinar',event_date='2027-02-01')
        self.assertEqual(event_format(hybrid),'hybrid')
        self.assertEqual(item_kind(hybrid,today),'event')
        feed=build_public_feed([item,hybrid],today)
        self.assertEqual(feed['schema_version'],2)
        sections={s['id']:s['items'] for s in feed['sections']}
        self.assertEqual(len(sections['webinars']),1)
        self.assertEqual(len(sections['upcoming']),1)
        self.assertIn('[Hybrid]',sections['upcoming'][0]['title'])
        text=render_briefing([item,hybrid],today)
        self.assertIn('Webinars & online seminars',text)

    def test_swiss_date_is_event_date_not_deadline(self):
        source=dict(name='Swiss TPH',url='https://www.swisstph.ch/',category='events',item_selector='.event-card',title_selector='h3 a',date_selector='.timestamp .date',date_type='event')
        html='<div class="event-card"><div class="timestamp"><p class="date">16.11.2026</p></div><h3><a href="/event">AI for Advancing Health in Resource-Limited Settings</a></h3><p>Deadline: 01.10.2026</p></div>'
        item=parse_cards(html,source)[0]
        self.assertEqual(item['event_date'],'2026-11-16')
        self.assertEqual(item['published_date'],'')

    def test_ai_health_is_relevant(self):
        self.assertGreaterEqual(topic_score(dict(title='AI for Advancing Health in Resource-Limited Settings')),4)

if __name__=='__main__':unittest.main()
