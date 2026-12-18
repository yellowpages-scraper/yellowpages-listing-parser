import json
from pathlib import Path
import subprocess
import sys
import unittest

from listing_parser import extract

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'fixtures' / 'synthetic-listing.html'


def script(data):
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


class ParserTests(unittest.TestCase):
    def test_graph_and_postal_code(self):
        rows, malformed = extract(FIXTURE.read_text(encoding='utf-8'))
        self.assertEqual(malformed, 0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['types'], ['LocalBusiness', 'Store'])
        self.assertEqual(rows[0]['address']['postal_code'], '02108')

    def test_malformed_block_does_not_block_valid_one(self):
        rows, malformed = extract('<script type="application/ld+json">{broken}</script>' +
                                  script({'@type': 'Dentist', 'name': 'Example'}))
        self.assertEqual((len(rows), malformed), (1, 1))
        self.assertIsNone(rows[0]['address']['street'])

    def test_repeated_id_and_url_filter(self):
        item = {'@type': 'https://schema.org/Restaurant', '@id': '#one',
                'name': 'Example', 'url': 'javascript:alert(1)'}
        rows, _ = extract(script([item, item, {'@type': 'Other/Restaurant', 'name': 'No'}]))
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]['website'])

    def test_no_inferred_businesses_and_no_cross_location_merge(self):
        items = [{'@type': 'Store', 'name': 'Same brand'}] * 2
        items.append({'@type': 'WebPage', 'name': 'Not a business'})
        self.assertEqual(len(extract(script(items))[0]), 2)

    def test_cli_reads_fixture_and_emits_json(self):
        proc = subprocess.run([sys.executable, str(ROOT / 'listing_parser.py'), str(FIXTURE)],
                              check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(proc.stdout)[0]['name'], 'Pine Street Bookshop (fictional)')
        self.assertEqual(proc.stderr, '')

    def test_cli_reports_missing_input(self):
        proc = subprocess.run([sys.executable, str(ROOT / 'listing_parser.py'), str(ROOT / 'missing.html')],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, '')


if __name__ == '__main__':
    unittest.main()
