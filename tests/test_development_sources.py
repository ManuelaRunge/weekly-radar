import datetime as dt
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from collect import collect_source
from public_feed import public_sections
from selection import excluded

SOURCES = {s['name']: s for s in json.loads((ROOT / 'config/sources.json').read_text(encoding='utf-8'))}
TODAY = dt.date(2026, 12, 15)


class DevelopmentSourceTests(unittest.TestCase):
    @patch('collect.requests.get')
    def test_future_snt_post_needs_no_manual_entry(self, get):
        get.return_value = Mock(content=b"""<rss version="2.0"><channel><item>
          <title>New SNT Explorer features</title>
          <link>https://www.snt-toolbox.org/openmalaria-scenarios/?utm_source=mail</link>
          <pubDate>Mon, 14 Dec 2026 13:34:28 GMT</pubDate>
          </item></channel></rss>""")
        post, = collect_source(SOURCES['SNT Toolbox'])
        self.assertEqual(post['url'], 'https://www.snt-toolbox.org/openmalaria-scenarios/')
        self.assertEqual(post['method'], 'feed')
        self.assertFalse(excluded(post))
        self.assertTrue(excluded(dict(post, url='https://example.org/openmalaria/releases')))
        self.assertTrue(excluded(dict(post, method='page')))
        self.assertTrue(excluded(dict(post, url='https://www.snt-toolbox.org/malariasimulation/')))
        item, = public_sections([post, post], TODAY)[0]['items']
        self.assertEqual(item['date'], '2026-12-14')
        self.assertEqual(item['topic'], 'Malaria & subnational planning')

    @patch('collect.requests.get')
    def test_bluesquare_product_post_uses_original_date_and_readable_title(self, get):
        link = 'https://www.bluesquarehub.com/product/'
        post = dict(title={'rendered': 'IASO &amp; <b>OpenHEXA</b> updates'},
                    link=link, date_gmt='2026-12-09T18:30:00', modified_gmt='2026-12-15T14:35:00')
        get.return_value.json.return_value = [
            post, dict(post, link='https://outside.example/post/'),
            dict(post, link=link + 'undated/', date_gmt=None)]
        dated, undated = collect_source(SOURCES['Bluesquare'])
        self.assertEqual(undated['published_date'], '')
        self.assertEqual(dated['title'], 'IASO & OpenHEXA updates')
        item, = public_sections([dated, undated], TODAY)[0]['items']
        self.assertEqual(item['date'], '2026-12-09')
        self.assertEqual(item['publisher'], 'Bluesquare')
        self.assertEqual(item['url'], link)
        self.assertEqual(item['topic'], 'Digital health tools & systems')
        for other in (undated, dict(dated, editorial_status='private'),
                      dict(dated, published_date='2026-10-12')):
            self.assertFalse(any(s['items'] for s in public_sections([other], TODAY)))

    @patch('collect.requests.get')
    def test_empty_sources_raise_collection_errors(self, get):
        get.return_value.content = b'<html>Moved</html>'
        get.return_value.json.return_value = []
        for source in ('SNT Toolbox', 'Bluesquare'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                collect_source(SOURCES[source])
