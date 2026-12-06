import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from film_checks import check, matches
from money import accounts


class FinanceTests(unittest.TestCase):
    def test_table_matching_catches_rate_and_band_changes(self):
        text='<table><tr><td>1 to 6</td><td>$177.25</td><td>$589.25</td></tr><tr><td>7 and more</td><td>$442.00</td><td>$1,178.75</td></tr></table>'
        tiers=[[1,17725,58925],[7,44200,117875]]
        self.assertTrue(matches(text,tiers))
        self.assertFalse(matches(text.replace('1 to 6','1 to 5'),tiers))
        self.assertFalse(matches(text.replace('589.25','589.26'),tiers))
        sites={k:dict(url=k,tiers=tiers) for k in ('ok','blocked','changed')}
        def fetch(url):
            if url=='blocked':
                raise TimeoutError()
            return text if url=='ok' else '<p>No table</p>'
        self.assertEqual(check(sites,fetch),dict(ok='matched',blocked='unavailable',changed='review'))

    def test_actual_columns_and_year_matched_visits(self):
        config=json.loads((ROOT/'web/data/money.json').read_text())
        edition=json.loads((ROOT/'web/data/edition.json').read_text())
        html=accounts(config,edition)
        for value in ['$194.268M','$70.390M','$53.117M','$1,398.826M','$1,193.815M','$726.229M','$580.974M']:
            self.assertIn(value,html)
        edition['sites']={'one':{'2024-25':0,'2025-26':5},'two':{'2024-25':'UR','2025-26':'TC'}}
        edition['end']='2026-27'
        html=accounts(config,edition)
        self.assertIn('1 of 2 rows numeric',html)
        self.assertIn('rose by 5',html)
        self.assertIn('newer attendance year',html)

    def test_changed_drone_rules_and_unreachable_source(self):
        from film_checks import rules
        def fetch(url):
            if url=='fort':
                return 'No drones are used. Restricted <b>activity</b> permit. Six people.'
            if url=='wapusk':
                raise TimeoutError()
            return 'Different wording'
        sites={key:dict(url=key) for key in ('fort','banff','wapusk')}
        self.assertEqual(rules(sites,fetch),dict(national='review',fort='matched',banff='review',wapusk='unavailable'))
