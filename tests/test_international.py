from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from international import fiscal, months, stays, listings


class InternationalTests(unittest.TestCase):
    def test_fiscal_wraps_and_preserves_missing(self):
        records = {(2024, month): month for month in range(1, 13)}
        records[2025, 1], records[2025, 3] = 0, 3
        self.assertEqual(fiscal(records, ['2024-25', '2025-26']),
                         {'2024-25': [4, 5, 6, 7, 8, 9, 10, 11, 12, 0, None, 3]})

    def test_recreation_only_and_duplicate_check(self):
        header = 'code,year,month,recreation_visits,nonrecreation_visits\n'
        row = 'YELL,2024,2,105,87\n'
        self.assertEqual(months(header + row, {'YELL'})['YELL'], {(2024, 2): 105})
        for bad in (row, 'YELL,2024,13,1,10\n', 'YELL,2024,3,-1,12\n'):
            with self.assertRaises(ValueError):
                months(header + row + bad, {'YELL'})

    def test_directory_ignores_other_sites_offsite_urls_and_comments(self):
        html = """<section><h5 class="panel-title">Banff National Park</h5>
            <a href="/pn-np/ab/banff/camping"><img alt="">Camping</a>
            <a href="javascript:void(0)">Invalid</a>
            <a href="https://example.org/pn-np/">Other</a>
            <!-- <a href="/pn-np/ab/banff">Yurt</a> --></section>
            <section><h5 class="panel-title">Banff National Park Archive</h5>
            <a href="/pn-np/ab/banff/camping">Cabin</a></section>"""
        places = stays(html, ['Banff National Park'])
        self.assertEqual(places['Banff National Park'], [
            {'site':'Banff National Park', 'label':'Camping', 'url':'https://parks.canada.ca/pn-np/ab/banff/camping'}])

    def test_ridb_uses_parent_ids_and_checks_labels(self):
        site = ['2988','Yellowstone National Park','Rec Area',None,None,'','',[],['128'],False,'',0,'']
        campground = ['100','Sample','Campground',None,None,'','',[],[],True,'2988',50,'']
        unrelated = ['101','Yellowstone path','Facility',None,None,'','',[],[],False,'1000',0,'']
        directory = {'agencies':{'128':'National Park Service'},'rows':[site, campground, unrelated]}
        codes = {'YELL':{'areas':'2988','park':'Yellowstone National Park'}}
        self.assertEqual([x['id'] for x in listings(directory,codes)['YELL']],['100'])
        site[1] = 'Unrelated National Park'
        with self.assertRaises(ValueError):
            listings(directory,codes)

    def test_featured_services_ignore_commented_icons_and_page_navigation(self):
        from park_services import parse
        source = """<title>Plan your visit - Sample</title><div class="col-sm-3 "><img>Elsewhere</div>
         <section class="well facilities-and-services">
          <div class="col-sm-3 "><img>Picnic area</div>
          <div class="col-sm-3 "><img>Boat &amp; paddle</div>
          <!-- <div class="col-sm-3 "><img>Hidden</div> -->
         </section>"""
        self.assertEqual(parse(source), {'title':'Plan your visit - Sample','services':['Boat & paddle', 'Picnic area']})
        self.assertIsNone(parse('<title>Missing</title><div>Other</div>'))
