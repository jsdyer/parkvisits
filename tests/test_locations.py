import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from locations import match


def row(name, lat=49, lng=-123, url='/pn-np/bc/example'):
    return f'<tr data-geometry="POINT ({lng} {lat})"><td><a href="{url}">{name}</a></td></tr>'


class Matching(unittest.TestCase):
    def test_unique_normalized_match_and_axis_order(self):
        result = match(row('Québec') * 2, ['Quebec', 'Other'])
        self.assertEqual(list(result), ['Quebec'])
        self.assertEqual(result['Quebec'][0]['lat'],49)
        self.assertEqual(result['Quebec'][0]['lng'],-123)

    def test_ambiguous_or_external_points_are_omitted(self):
        self.assertFalse(match(row('Test') + row('Test',lat=50), ['Test']))
        self.assertFalse(match(row('Test',url='https://example.com'), ['Test']))
        with self.assertRaises(ValueError):
            match(row('Test',lat=-123,lng=49), ['Test'])

    def test_combined_attendance_needs_both_points(self):
        site = 'Mount Revelstoke & Glacier National Parks'
        one = row('Mount Revelstoke National Park')
        self.assertFalse(match(one,[site]))
        self.assertEqual(len(match(one + row('Glacier National Park'),[site])[site]),2)
