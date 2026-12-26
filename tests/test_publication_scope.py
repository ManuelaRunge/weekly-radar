import datetime as dt
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from brief import render_briefing
from newsletter_ai import shortlist
from public_feed import public_sections
from selection import excluded


class PublicationScopeTests(unittest.TestCase):
    def test_source_list_keeps_ecdc_and_omits_scientific_feeds(self):
        sources = json.loads((ROOT / 'config/sources.json').read_text(encoding='utf-8'))
        names = {s['name'] for s in sources}
        self.assertTrue({'ECDC News', 'ECDC Guidance', 'ECDC Risk assessments'} <= names)
        self.assertFalse(any(s.get('journal') or excluded(s) for s in sources))

    def test_papers_in_saved_items_do_not_reappear_in_any_output(self):
        today = dt.datetime.now(dt.timezone.utc).date()
        data = dict(title='Malaria modelling study', published_date=today.isoformat(),
                    source='Network', category='malaria', editorial_status='featured')
        items = [dict(data, method='journal', url='https://example.org/paper')]
        for url in ('https://journals.plos.org/plosmedicine/article?id=123',
                    'https://elifesciences.org/articles/123',
                    'https://www.medrxiv.org/content/10.1101/example',
                    'https://doi.org/10.1000/example',
                    'https://malariajournal.biomedcentral.com/articles/10.1186/example',
                    'https://pubmed.ncbi.nlm.nih.gov/123/'):
            items.append(dict(data, method='manual', url=url))
        self.assertTrue(all(excluded(item) for item in items))
        self.assertFalse(any(s['items'] for s in public_sections(items, today)))
        self.assertNotIn(data['title'], render_briefing(items, today))
        self.assertEqual(shortlist(items), [])

    def test_swiss_tph_and_teaching_are_excluded_across_sources(self):
        today = dt.datetime.now(dt.timezone.utc).date()
        items = [dict(dict(title='Malaria event', source='Partner', url='https://example.org/news',
                           method='manual', event_date=today.isoformat(), editorial_status='featured'), **fields)
                 for fields in (
                     dict(source='Swiss TPH Events'), dict(publisher='Swiss Tropical and Public Health Institute'),
                     dict(url='https://jobs.swisstph.ch/Vacancies/1255'),
                     dict(url='https://example.org/study-with-us/postgraduate'),
                     dict(title='Malaria modelling short course'), dict(title='Malaria training workshop'),
                     dict(title='Last day to claim CME credit'), dict(title='Virtual Professional Development Learning Series'),
                     dict(category='teaching'), dict(title='Summer school in epidemiology'),
                 )]
        self.assertTrue(all(excluded(item) for item in items))
        self.assertFalse(any(s['items'] for s in public_sections(items, today)))
        self.assertNotIn('https://', render_briefing(items, today))
        self.assertEqual(shortlist(items), [])
        for title in ('Annual malaria conference', 'Public health webinar', 'Changing the course of malaria',
                      'Training data for epidemic forecasts'):
            self.assertFalse(excluded(dict(title=title)))

    def test_programme_reports_guidance_tools_and_events_stay_eligible(self):
        for url in ('https://www.who.int/publications/journals/weekly-epidemiological-record/wer101-40#update',
                    'https://www.ecdc.europa.eu/en/publications-data/guidance',
                    'https://www.snt-toolbox.org/new-tool/',
                    'https://www.bluesquarehub.com/malaria-data/',
                    'https://example.org/events/clinical-study-panel'):
            self.assertFalse(excluded(dict(url=url)))
