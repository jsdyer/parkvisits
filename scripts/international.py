"""Join published park visits and visitor directories without using visitor input."""
from collections import defaultdict
import csv
from datetime import date, datetime, timezone
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit

from locations import key
from source_io import EDITION, fetch

US_MONTHS = ('https://raw.githubusercontent.com/Data4ThePeople/NationalParks-public/'
             'main/data/processed/visits_monthly.csv')
CAMPING = 'https://parks.canada.ca/voyage-travel/hebergement-accommodation'
RIDB = 'https://coolcode.ca/recreationatlas/us-data/places.json'
OUTPUT = EDITION.with_name('international.json')
# A January–March quarter after this is explicitly marked preliminary.
# Advance only after checking the final NPS release and monthly source.
FINAL = 2025
ALIASES = {
    'Kejimkujik National Park and National Historic Site': 'Kejimkujik National Park and Historic Site',
    'Fort Rodd Hill and Fisgard Lighthouse National Historic Sites': 'Fort Rodd Hill/Fisgard Lighthouse National Historic Sites',
    'Kluane National Park': 'Kluane National Park and Reserve',
    'Mingan Archipelago National Park Reseve': 'Mingan Archipelago National Park Reserve',
    'Mount Revelstoke National Park': 'Mount Revelstoke & Glacier National Parks',
    'Glacier National Park': 'Mount Revelstoke & Glacier National Parks',
}


class Overnight(HTMLParser):
    """Read only labelled links in the official site panels. Ignore comments and contacts."""
    def __init__(self):
        super().__init__()
        self.records = defaultdict(list)
        self.heading = self.link = self.site = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'h5' and attrs.get('class') == 'panel-title':
            self.heading, self.site = '', None
        if tag == 'a' and self.site:
            href = urljoin(CAMPING, attrs.get('href', ''))
            url = urlsplit(href)
            if url.scheme == 'https' and url.netloc == 'parks.canada.ca' and url.path.startswith(('/pn-np/', '/lhn-nhs/', '/amnc-nmca/')):
                self.link, self.label = href, ''

    def handle_data(self, text):
        if self.heading is not None:
            self.heading += text
        if self.link:
            self.label += text

    def handle_endtag(self, tag):
        if tag == 'h5' and self.heading is not None:
            self.site = ' '.join(self.heading.split())
            self.heading = None
        if tag == 'a' and self.link:
            label = ' '.join(self.label.split())
            if label and len(label) <= 50:
                self.records[self.site].append((label, self.link))
            self.link = None
        if tag == 'section':
            self.site = None


def stays(html, sites):
    directory = Overnight()
    directory.feed(html)
    names = defaultdict(list)
    for site in sites:
        names[key(site)].append(site)
    result = defaultdict(list)
    for title, entries in directory.records.items():
        match = names[key(ALIASES.get(title, title))]
        if len(match) != 1:
            continue
        for label, url in entries:
            link = {'label': label, 'url': url, 'site': title}
            if link not in result[match[0]]:
                result[match[0]].append(link)
    return dict(result)


def months(text, codes):
    records = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(text)):
        code = row['code']
        if code not in codes:
            continue
        year = int(row['year'])
        month = int(row['month'])
        count = int(row['recreation_visits'])
        if not 1979 <= year <= 2100 or not 1 <= month <= 12 or count < 0:
            raise ValueError('Invalid IRMA monthly count')
        if (year, month) in records[code]:
            raise ValueError('Duplicate park-month')
        records[code][year, month] = count
    return records


def fiscal(records, years):
    """Preserve holes in the April to March series, including whole missing years."""
    result = {}
    for label in years:
        start = int(label[:4])
        values = [records.get((start + int(m <= 3), m)) for m in (4,5,6,7,8,9,10,11,12,1,2,3)]
        if any(x is not None for x in values):
            result[label] = values
    return result


def listings(directory, codes):
    rows = directory['rows']
    parents = {r[0]: r for r in rows if r[2] == 'Rec Area' and '128' in r[8]}
    if directory['agencies']['128'] != 'National Park Service':
        raise ValueError('Check NPS organisation code')
    children = defaultdict(list)
    for row in rows:
        rid, name, kind, _, _, _, _, _, _, reserve, area, units, _ = row
        if kind != 'Rec Area' and area in parents:
            if not rid or not name or not kind or type(reserve) is not bool or type(units) is not int or units < 0:
                raise ValueError('Review RIDB format')
            children[area].append({'id': rid, 'name': name, 'kind': kind, 'reserve': reserve, 'units': units})
    result = {}
    for code, park in codes.items():
        areas = park['areas'].split()
        if any(a not in parents for a in areas):
            raise ValueError('Review RIDB area mapping for ' + code)
        title = ' '.join(parents[a][1] for a in areas)
        if key(park['park'].split(' National Park')[0]) not in key(title):
            raise ValueError('Unexpected area name for ' + code)
        matched = {x['id']: x for a in areas for x in children[a]}
        result[code] = sorted(matched.values(), key=lambda x: (x['kind'], x['name'].casefold()))
    return result


def collect():
    data = json.loads(EDITION.read_text())
    with Path(__file__).with_name('us-parks.csv').open(encoding='utf8') as f:
        codes = {p['code']: p for p in csv.DictReader(f)}
    raw = months(fetch(US_MONTHS).decode('utf-8-sig'), codes)
    # Independent calendar-year cross-check from the IRMA Annual Park Recreation Visitation report.
    if len(codes) != 63 or set(raw) != set(codes) or sum(raw['GRCA'][2025, m] for m in range(1, 13)) != 4430653:
        raise ValueError('Review park coverage or monthly source')
    ca = stays(fetch(CAMPING).decode('utf-8'), data['sites'])
    directory = json.loads(fetch(RIDB))
    us = listings(directory, codes)
    records = {}
    for code, info in codes.items():
        series = fiscal(raw[code], data['years'])
        if not any(None not in seq for seq in series.values()):
            raise ValueError('Missing comparable year for ' + code)
        records[code] = {'name': info['park'], 'months': series, 'listings': us[code]}
    latest = max(label for park in records.values() for label, seq in park['months'].items() if None not in seq)
    count = sum(len(x) for x in us.values())
    exported = directory['status']['exportDate']
    previous = json.loads(OUTPUT.read_text()) if OUTPUT.exists() else {}
    if (latest < previous.get('end', '2024-25') or len(ca) < 35 or 'Banff National Park' not in ca
            or count < max(350, previous.get('listings', 0) * .85)
            or date.fromisoformat(exported) < date.fromisoformat(previous.get('exported', '2025-01-01'))):
        raise ValueError('Review reduced directory or attendance coverage')
    if previous:
        for code, park in previous['parks'].items():
            for year, values in park['months'].items():
                new = records[code]['months'].get(year)
                if None not in values and (not new or None in new):
                    raise ValueError('A previously complete park year disappeared')
    result = {'checked': datetime.now(timezone.utc).date().isoformat(), 'exported': exported,
              'finalCalendarYear': FINAL, 'count': len(records), 'listings': count, 'end': latest,
              'monthlySource': US_MONTHS, 'canada': ca, 'parks': records}
    tmp = OUTPUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n')
    tmp.replace(OUTPUT)
    print(f'{len(records)} NPS series through {latest}, {count} RIDB entries and {len(ca)} Canadian places with stays')


if __name__ == '__main__':
    collect()
