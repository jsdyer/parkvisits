"""Compare posted crew bands and amounts with the last human-reviewed examples."""
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

DATA = Path(__file__).resolve().parents[1] / 'web/data'


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':
            self.row = []
        if tag in ('th','td'):
            self.cell = []

    def handle_data(self, text):
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag in ('th','td') and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split()))
            self.cell = None
        elif tag == 'tr':
            self.rows.append(self.row)


def matches(html, tiers):
    parser = Rows()
    parser.feed(html)
    expected = []
    for i,(start,app,daily) in enumerate(tiers):
        band = f'{start}-{tiers[i+1][0]-1}' if i+1<len(tiers) else f'{start}+'
        expected.append([band,f'${app/100:.2f}',f'${daily/100:.2f}'])
    def clean(cell):
        return re.sub(r'\s|,','',cell.lower().replace('and more','+').replace(' to ','-').replace('–','-'))
    rows = [[clean(c) for c in row] for row in parser.rows]
    return any(rows[i:i+len(expected)] == expected for i in range(len(rows)))


def download(url):
    req = Request(url,headers={'User-Agent':'CoolCode Park Visits (+https://coolcode.ca/parkvisits/)'})
    with urlopen(req,timeout=25) as r:
        return r.read().decode('utf-8')


def check(sites, fetch=download):
    statuses = {}
    for key, site in sites.items():
        try:
            status = 'matched' if matches(fetch(site['url']),site['tiers']) else 'review'
        except (OSError, HTTPException, UnicodeError, ValueError):
            status = 'unavailable'
        if status != 'matched':
            print(f"::warning::{key} film fee schedule {status}. Review {site['url']}. Keeping the dated example.")
        statuses[key] = status
    return statuses


def rules(sites,fetch=download):
    from drones import NATIONAL
    from html import unescape
    checks = {
        'national': (NATIONAL, ['field unit superintendent','recreational','25000','film and photography permit']),
        'fort': (sites['fort']['url'], ['no drones are used','restricted activity permit','six people']),
        'banff': (sites['banff']['url'], ['micro-drones','commercial film permit and a restricted activity permit']),
        'wapusk': (sites['wapusk']['url'], ['aerial filming','additional information and/or permissions'])
    }
    result = {}
    for key,(url,terms) in checks.items():
        try:
            page = ' '.join(unescape(re.sub('<[^>]*>', ' ', fetch(url))).lower().split())
            result[key] = 'matched' if all(term in page for term in terms) else 'review'
        except (OSError,HTTPException,UnicodeError,ValueError):
            result[key] = 'unavailable'
        if result[key]!='matched':
            print(f"::warning::Review drone guidance at {url}")
    return result


def refresh():
    config = json.loads((DATA/'money.json').read_text())
    now = datetime.now(timezone.utc)
    dates = {'checked':now.date().isoformat(), 'status':check(config['sites']), 'rules':rules(config['sites'])}
    (DATA/'film-checks.json').write_text(json.dumps(dates,indent=2)+'\n')


if __name__ == '__main__':
    refresh()
