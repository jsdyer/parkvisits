"""Read the service lists on the matched Parks Canada visitor pages."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import unescape
import json
import re
import time
from urllib.request import Request, urlopen

from source_io import EDITION

OUTPUT = EDITION.with_name('services.json')


def parse(html):
    clean = re.sub(r'<!--.*?-->', '', html, flags=re.S)
    featured = re.search(r'<section[^>]+\bfacilities-and-services\b[^>]*>(.*?)</section>', clean, re.S)
    title = re.search(r'<title>([^<]+)</title>', clean, re.S)
    if not title or not featured:
        return None
    labels = set()
    for cell in re.findall(r'<div class="col-sm-3\b[^"]*">(.*?)</div>', featured[1], re.S):
        if not re.search(r'<img[ >]', cell):
            continue
        text = ' '.join(unescape(re.sub(r'<[^>]+>', ' ', cell)).split())
        if text and len(text) <= 65:
            labels.add(text)
    if labels:
        return {'title': ' '.join(unescape(title[1]).split()), 'services': sorted(labels)}


def download(url):
    time.sleep(.75)
    request = Request(url, headers={'User-Agent': 'CoolCode.ca Park Visits park services index'})
    with urlopen(request, timeout=15) as page:
        if not page.url.startswith('https://parks.canada.ca/'):
            return None
        return page.read().decode('utf-8')


def collect(fetch=download):
    points = json.loads(EDITION.with_name('locations.json').read_text())['points']
    targets = [(name, p['url'].rstrip('/') + '/visit') for name, records in points.items()
               for p in records if re.fullmatch(r'https://parks\.canada\.ca/(?:pn-np|amnc-nmca)/[a-zA-Z0-9._/-]+', p['url'])]
    previous = json.loads(OUTPUT.read_text()) if OUTPUT.exists() else {}
    old = {record['url']: record for group in previous.get('places', {}).values() for record in group}
    today = datetime.now(timezone.utc).date().isoformat()

    def retrieve(pair):
        name, url = pair
        try:
            extracted = parse(fetch(url) or '')
        except (OSError, UnicodeError):
            extracted = None
        if extracted:
            return name, dict(extracted, url=url, checked=today)
        if url in old:
            print('::warning::Retained dated visitor facilities for', name)
        return name, old.get(url)

    places = {}
    with ThreadPoolExecutor(max_workers=2) as workers:
        for name, result in workers.map(retrieve, targets):
            if result:
                places.setdefault(name, []).append(result)
    if len(places) < 18 or len(places) < len(previous.get('places', {})) * .9:
        raise ValueError('Review facility page coverage')
    result = {'places': places, 'count': len(places)}
    tmp = OUTPUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n')
    tmp.replace(OUTPUT)
    print('Matched Canadian visitor service records:', len(places))


if __name__ == '__main__':
    collect()
