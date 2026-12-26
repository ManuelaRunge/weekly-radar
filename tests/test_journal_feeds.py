import datetime as dt
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from collect import collect_source
from public_feed import public_sections

SOURCES = {s['name']: s for s in json.loads((ROOT / 'config/sources.json').read_text(encoding='utf-8'))}
TODAY = dt.date(2026, 12, 26)


class JournalFeedTests(unittest.TestCase):
    def test_all_new_sources_are_configured(self):
        for name in ('ECDC News', 'ECDC Guidance', 'ECDC Risk assessments'):
            self.assertEqual(SOURCES[name]['method'], 'feed')
        for name in ('PLOS Medicine', 'PLOS Computational Biology', 'eLife Epidemiology and Global Health'):
            self.assertTrue(SOURCES[name]['journal'])
            self.assertTrue(SOURCES[name]['keyword_groups'])

    @patch('collect.requests.get')
    def test_journal_matching_and_publication_dates(self, get):
        long_title = 'Vaccine study ' + 'in multiple countries ' * 10 + 'with follow-up'
        get.return_value.content = f"""<feed xmlns="http://www.w3.org/2005/Atom">
          <entry><title>{long_title}</title><link href="https://example.org/1"/>
            <published>2026-12-20T12:00:00Z</published><updated>2026-12-25T12:00:00Z</updated></entry>
          <entry><title>Decision support</title><link href="https://example.org/2"/>
            <published>2026-12-23T12:00:00Z</published><summary>Disease transmission models</summary></entry>
          <entry><title>Computational modelling</title><link href="https://example.org/3"/>
            <published>2026-12-22T12:00:00Z</published><summary>Synaptic transmission</summary></entry>
          <entry><title>Malaria update</title><link href="https://example.org/4"/>
            <updated>2026-12-25T12:00:00Z</updated></entry>
          <entry><title>Malaria news with no link</title></entry>
        </feed>""".encode()
        records = collect_source(SOURCES['PLOS Medicine'])
        self.assertEqual(len(records), 3)
        self.assertNotIn('Disease transmission models', json.dumps(records))
        self.assertEqual(records[-1]['published_date'], '')
        selected = public_sections(records, TODAY)[0]['items']
        self.assertEqual([i['title'] for i in selected], ['Decision support', long_title])
        self.assertEqual([i['date'] for i in selected], ['2026-12-23', '2026-12-20'])
