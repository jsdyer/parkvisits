"""Match attendance names to the public point table in the Parks Canada directory."""
from collections import defaultdict
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import re
import unicodedata
from urllib.parse import urljoin, urlsplit

from source_io import EDITION, fetch

URL = 'https://parks.canada.ca/voyage-travel/recherche-tous-parks-all?wbdisable=true'
OUTPUT = EDITION.with_name('locations.json')
ALIASES = {
    'Kejimkujik National Park and Historic Site': ['Kejimkujik National Park and National Historic Site'],
    "St. Peter's Canal National Historic Site": ['St. Peters Canal National Historic Site'],
    'Mount Revelstoke & Glacier National Parks': ['Mount Revelstoke National Park', 'Glacier National Park'],
    'Fort Rodd Hill/Fisgard Lighthouse National Historic Sites': [
        'Fort Rodd Hill National Historic Site', 'Fisgard Lighthouse National Historic Site'],
}


def key(name):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD', name.casefold()))


class Directory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.points = defaultdict(set)
        self.coords = self.link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'tr':
            point = re.fullmatch(r'POINT\s*\(\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*\)',
                                 attrs.get('data-geometry', ''))
            self.coords = None
            if point:
                lng, lat = map(float, point.groups())
                if not (41 <= lat <= 84 and -142 <= lng <= -51):
                    raise ValueError('Review unexpected Parks Canada point')
                self.coords = (lat, lng)
        if tag == 'a' and self.coords:
            url = urljoin(URL, attrs.get('href', ''))
            if urlsplit(url).scheme == 'https' and urlsplit(url).netloc == 'parks.canada.ca':
                self.link, self.name = url, ''

    def handle_data(self, text):
        if self.link:
            self.name += text

    def handle_endtag(self, tag):
        if tag == 'a' and self.link:
            name = ' '.join(self.name.split())
            self.points[key(name)].add((name, *self.coords, self.link))
            self.link = None
        if tag == 'tr':
            self.coords = self.link = None


def match(html, sites):
    directory = Directory()
    directory.feed(html)
    matches = {}
    for site in sites:
        names = ALIASES.get(site, [site])
        groups = [directory.points[key(n)] for n in names]
        if all(len(group) == 1 for group in groups):
            matches[site] = [dict(zip(('name', 'lat', 'lng', 'url'), next(iter(g)))) for g in groups]
    return matches


def refresh():
    sites = json.loads(EDITION.read_text())['sites']
    points = match(fetch(URL).decode('utf-8'), sites)
    prior = json.loads(OUTPUT.read_text())['points'] if OUTPUT.exists() else {}
    if len(points) < 115 or (set(prior) & sites.keys()) - points.keys():
        raise ValueError('Review lost Parks Canada map matches')
    result = dict(source=URL, checked=datetime.now(timezone.utc).date().isoformat(), points=points)
    temp = OUTPUT.with_suffix('.tmp')
    temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    temp.replace(OUTPUT)
    print(f'{len(points)} of {len(sites)} attendance names matched. Unmatched: {sorted(sites.keys()-points.keys())}')


if __name__ == '__main__':
    refresh()
