#!/usr/bin/env python3
"""Build data/ from the World Bank API (World Development Indicators).

python3 scripts/build.py            fetch, save raw responses in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/

Stops if the World Bank no longer marks a series CC BY-4.0, or if the API's figures look cut short.
"""
import csv, gzip, json, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
API = 'https://api.worldbank.org/v2/'
SERIES = {'SP.POP.TOTL.MA.ZS': 'male_percent', 'SP.POP.TOTL.FE.ZS': 'female_percent'}  # World Bank code -> column
DIGITS = {'male_percent': 2, 'female_percent': 2, 'men_per_100_women': 1}  # column -> decimals kept
NAME = 'gender-ratio'
AGG_NAME = 'gender-ratio-regions'
MIN_COUNTRIES = 150

def get(path, name):
    f = ROOT / 'archive' / name
    if '--offline' not in sys.argv:
        req = urllib.request.Request(API + path, headers={'User-Agent': 'DataHub (+https://datahub.io)'})
        for i in range(5):
            try: body = urllib.request.urlopen(req, timeout=120).read(); json.loads(body); break
            except (OSError, ValueError) as e:
                if i == 4 or getattr(e, 'code', 500) < 500: raise
                time.sleep(5 * (i + 1))
        f.write_bytes(gzip.compress(body, mtime=0))
    return json.loads(gzip.decompress(f.read_bytes()))

places = {c['id']: c for c in get('country/all?format=json&per_page=500', 'countries.json.gz')[1]}
iso2 = {c['iso2Code']: c['id'] for c in places.values()}
v, names = {}, {}
for code, col in SERIES.items():
    meta = {m['id']: m['value'] for m in get(f'sources/2/series/{code}/metadata?format=json', f'{code}.metadata.json.gz')['source'][0]['concept'][0]['variable'][0]['metatype']}
    assert meta['License_Type'] == 'CC BY-4.0', (code, meta['License_Type'])
    head, body = get(f'country/all/indicator/{code}?format=json&per_page=30000&source=2', f'{code}.json.gz')
    assert head['pages'] == 1 and head['total'] == len(body), head
    for r in body:
        if r['value'] is not None:
            # income groups come with a two-letter code only
            code3 = r['countryiso3code'] or iso2[r['country']['id']]
            v[code3, int(r['date']), col] = r['value']
            names[code3] = r['country']['value']
unknown = set(names) - set(places)
assert not unknown, f'codes not in the World Bank country list: {unknown}'
countries = {c for c in names if places[c]['region']['value'] != 'Aggregates'}
assert len(countries) >= MIN_COUNTRIES, len(countries)
COLS = [*SERIES.values(), 'men_per_100_women']
for c, y, k in list(v):
    if k == 'male_percent' and v.get((c, y, 'female_percent')): v[c, y, 'men_per_100_women'] = 100 * v[c, y, k] / v[c, y, 'female_percent']
def write(name, head, codes):
    rows = [[c, names[c], y, *[('' if (x := v.get((c, y, k))) is None else round(x, DIGITS[k] or None) or 0) for k in COLS]]
            for c in sorted(codes, key=lambda c: names[c]) for y in sorted({k[1] for k in v if k[0] == c})]
    with open(ROOT / 'data' / name, 'w', newline='') as f: csv.writer(f, lineterminator='\n').writerows([head, *rows])
    print(name, len(rows), 'rows', len(codes), 'places')
write(f'{NAME}.csv', ['country_code', 'country', 'year', *COLS], countries)
if AGG_NAME: write(f'{AGG_NAME}.csv', ['region_code', 'region', 'year', *COLS], set(names) - countries)
