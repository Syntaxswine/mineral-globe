"""Check the held Greenland leads from the public CSV or against six local PDFs."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess

from pyproj import Geod

ROOT = Path(__file__).resolve().parents[2]
# One or more page anchors per evidence row. Printed punctuation and the north
# arrow on Fig. 6 require inspection of the page images listed in the ledger.
ANCHORS = (
    ('main vein', 'Strache'), ('Fig. 6.', 'Bernard (1915)', '130 tons', '571', '1922'),
    ('Amitsoq', '6000', '21%'), ('1914 and 1924', '6000', 'Nielsen'),
    ('60.2910', '-45.1190', 'Closed mine'),
    ('Ekalugssuit', '250 tons', '100 tons'), ('At Eqalussuit', 'Akuliaruseq'),
    ('Akuliaruseq', '67.6460', '-53.5820', 'Unexploited'),
    ('80 t', '164 m', '21.0%', '5.5%'), ('Pamiua', '1845', '25 t'),
    ('1845', '100', 'shallow pits'), ('Niaqornaat', '1860s'),
    ('Qaarsuarsuk', '1908 until 1924'), ('1853-1855', '1905-1914', '90 tons'),
    ('Lillian', '1.5 km', 'adit'), ('1904–15', 'Amitsoq'),
    ('2200 t', '3.5%'), ('1915–1924', '6.000', '21.5%'),
    ('King Frederik VIIs', '1851,1912', '18.0', '5.4%'),
)


def rows(file):
    with (ROOT / file).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def angle(s):
    if '°' not in s:
        return float(s)
    d, m, *sec = map(float, re.findall(r'\d+(?:\.\d+)?', s))
    assert len(sec) <= 1 and m < 60 and sum(sec) < 60
    return (-1 if s[-1] in 'WS' else 1) * (d + m/60 + sum(sec)/3600)


def check(folder):
    data = rows('Vugg-Greenland-review.csv')
    history = {r['position']: r for r in rows('Vugg-Arctic-operations.csv')}
    assert len(data) == len(ANCHORS) == 19
    files, pages, pts = {}, {}, {}
    for n, (r, anchors) in enumerate(zip(data, ANCHORS), 1):
        assert r['id'] == f'GR-{n:02}' and r['decision'] == 'held'
        ref = r['table4_candidate']
        assert (not ref) == (n in (12, 15))
        if ref:
            assert history[ref]['commodity'].split(',')[0] == (
                'Coal' if n == 13 else 'Copper' if n in (14, 16, 17, 19) else 'Graphite')
        assert r['limit'] and r['evidence'] and r['locator']
        assert bool(r['latitude_as_printed']) == bool(r['longitude_as_printed'])
        if r['latitude_as_printed']:
            lon, lat = (angle(r[k+'_as_printed']) for k in ('longitude', 'latitude'))
            assert -75 < lon < -10 and 59 < lat < 84
            pts[n] = (lon, lat)
        file = r['file']
        assert file in ('amits.pdf', 'early.pdf', 'mima.pdf', 'noble.pdf', 'graphite.pdf', 'thrane.pdf')
        pg = int(r['pdf_page'])
        url, anchor = r['source'].split('#')
        assert pg > 0 and url.startswith('https://data.geus.dk/') and anchor == f'page={pg}'
        assert re.fullmatch('[a-f0-9]{64}', r['sha256'])
        info = (url, r['bytes'], r['sha256'], r['retrieved_utc'])
        assert files.setdefault(file, info) == info
        if folder:
            if file not in pages:
                path = folder / file
                assert path.stat().st_size == int(r['bytes'])
                assert hashlib.sha256(path.read_bytes()).hexdigest() == r['sha256']
                text = subprocess.check_output(['pdftotext', '-layout', '-enc', 'UTF-8',
                                                str(path), '-']).decode()
                pages[file] = text.split('\f')
            page = ' '.join(pages[file][pg-1].split())
            for fragment in anchors:
                assert fragment in page, (r['id'], fragment)
    assert len(files) == 6 and set(pts) == {1, 5, 6, 8, 9, 10, 12, 13}
    geod = Geod(ellps='WGS84')
    for a, b, expect in [(1, 5, 0.934), (6, 8, 77.853)]:
        km = geod.inv(*pts[a], *pts[b])[2] / 1000
        assert round(km, 3) == expect
        print(f'{data[a-1]["name"]} nominal separation {km:.3f} km')
    print(f'19 held readings, 8 position references. Checked {len(pages)} source PDFs.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, help='Directory of six original GEUS PDFs')
    check(parser.parse_args().sources)
