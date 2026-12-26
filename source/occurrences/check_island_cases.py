"""Recheck unplaced Cayman and Bermuda evidence. Requires Poppler pdftotext on PATH.
Only local inputs are read. No coordinates, active-site counts or parcel geometries are created.
"""
import argparse
import csv
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
import html
import io
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / 'Vugg-island-cases.csv'
SOURCES = {
    'kygeo.pdf': 'https://conservation.ky/wp-content/uploads/2025/08/Appendix-E-Attachment-E-%E2%80%93-Geo-Environmental-%E2%80%93-Assessment-of-Alternatives.pdf',
    'kycpa.pdf': 'https://www.planning.ky/wp-content/uploads/meetings/Mcpa2523.pdf',
    'bmenv.pdf': 'https://planning.gov.bm/wp-content/uploads/2018/11/State-of-the-Environment.pdf',
    'bmgov.pdf': 'https://www2.gov.bm/media/019d84b2-3432-71e2-83fd-e9d639df6f0b',
    'kyncc.pdf': 'https://conservation.ky/wp-content/uploads/2025/09/2025-09-17-NCC-GM-Agenda-Documents.pdf',
    'ky18cpa.pdf': 'https://www.planning.ky/wp-content/uploads/meetings/CPA_Minutes_10_2018.pdf',
    'kypond.pdf': 'https://conservation.ky/wp-content/uploads/2020/03/Meagre-Bay-Pond-managament-plan-.pdf',
    'bmdepot.html': 'https://www.gov.bm/articles/government-quarry-depot-feasibility-study',
}

# (key, file, 1-based PDF page or 0 for the public statement, locator, local text anchors)
# Short anchors check source versions. Drawings, multi-column passages and case links require review.
CASES = [
    ('KY-map', 'kygeo.pdf', 18, 'Fig. 6 · visual review of the four legend classes', 'Figure 6: Quarry Locations'),
    ('KY-count', 'kygeo.pdf', 19, '§3.8 · study area only', '17 quarries', '6 active', '6 completed', '3 not active', '2 proposed', '22 parcels'),
    ('KY-east', 'kygeo.pdf', 22, '§3.9.4 · July 2023 field visit', 'east of the Meagre Bay Pond', 'actively being used', 'limestone or dolostone', 'filled with groundwater'),
    ('KY-photo', 'kygeo.pdf', 26, 'Figs. 15–16 · quarry and rock', 'Active Quarry (July 2023)', 'Quarried rock (July 2023)'),
    ('KY-closed', 'kypond.pdf', 12, '§2.2 · water and tide mechanism', 'closed quarry', 'remains flooded', 'marine tides', 'brackish', 'quarry rim road'),
    ('KY-west', 'kypond.pdf', 16, 'Monitoring network · proposed observations', 'quarry adjacent to the west', 'Pease Bay'),
    ('KY-Bloom', 'ky18cpa.pdf', 25, 'CPA/10/18 · §2.6 · 2 May 2018', '43A Parcels 419 and 422', 'P18-0154', 'Parcel Size 35.5 acres', 'adjourn'),
    ('KY-417', 'kycpa.pdf', 27, 'CPA/25/23 · §2.3 · 25 October 2023', '43A Parcel 417', 'P22-0839', '3.2 million', '66.4 acres', 'Current Use Vacant', 'adjourn'),
    ('KY-417-volumes', 'kycpa.pdf', 29, 'Screening opinion · two lake yields differ in sum from the agenda description', '2,943,740.532', '2,035,698.541'),
    ('KY-417-west', 'kycpa.pdf', 30, 'Screening opinion · site and history', '500 feet north-west', 'submerged quarries', 'by 2008'),
    ('KY-417-map', 'kycpa.pdf', 32, 'Fig. 1 · inspect blue outline and red protected area', 'Figure 1:', 'outlined in blue'),
    ('KY-resume', 'kyncc.pdf', 46, 'WP-07b · decision letter of 29 August 2025', '43A/419 and 43A/422', '21 August 2025', 'EIA shall resume'),
    ('KY-areas', 'kyncc.pdf', 49, 'WP-07d · three proposal areas', '35.55 acres', '66.4 acres', '28.8 acres', '130 acres'),
    ('KY-excavation', 'kyncc.pdf', 54, 'WP-07f · 2023 screening opinion', '35.55 acres', '28.64 acres', '2,315,000'),
    ('KY-northwest', 'kyncc.pdf', 55, 'WP-07f · site', '43A Parcels 419 and 422', 'northwest boundary', 'operational quarry'),
    ('KY-pair-map', 'kyncc.pdf', 56, 'WP-07f · Fig. 1 · inspect two parcels', 'light blue', '419 & 422'),
    ('KY-prior', 'kyncc.pdf', 57, 'WP-07f · same parcels and earlier applicant', 'previous application', '43A Parcels 419 and 422', 'Maurice Bloom', 'April 2018'),
    ('BM-caves', 'bmenv.pdf', 77, 'Quarry Caves · right column', 'Bermuda Government quarry', 'Walsingham rock', 'gravel for roads'),
    ('BM-Wilkinson', 'bmenv.pdf', 78, 'Admiral’s Cave · read by column', 'Government Quarry', 'Wilkinson’s Quarry', 'blasting'),
    ('BM-Bailey', 'bmenv.pdf', 204, 'Waste management · recycling proposal', 'Government Quarry in Bailey’s Bay'),
    ('BM-depot', 'bmdepot.html', 0, '15 July 2022 · statement and mandate', 'July 15 2022', 'Government Quarry Depot located in Hamilton Parish', 'Limestone Quarry'),
    ('BM-R1', 'bmgov.pdf', 1, '22 July 2022 · Addendum 1 · R1 and R2', '22 July 2022', 'no quarrying operations occur'),
    ('BM-R4', 'bmgov.pdf', 2, 'Addendum 1 · R4 and R5', 'R4.', 'R5.', 'no quarrying operations occur'),
]


def digest(data):
    return sha256(data).hexdigest()


@lru_cache(None)
def read(path):
    raw = path.read_bytes()
    if path.suffix == '.html':
        s = re.search(r'<article\b[^>]*id="news-top"[^>]*>(.*?)</article>', raw.decode(), re.S)
        if not s:
            raise ValueError('Expected the ministerial statement in news-top')
        pages = [html.unescape(re.sub(r'<[^>]*>', ' ', s[1]))]
    else:
        data = subprocess.check_output(['pdftotext', '-layout', '-enc', 'UTF-8', str(path), '-'])
        pages = data.decode().split('\f')
    return digest(raw), [' '.join(s.split()) for s in pages]


def extract(folder):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['key', 'file', 'pdf_page', 'locator', 'file_sha256', 'text_sha256', 'url'])
    for key, name, page, locator, *anchors in CASES:
        file_hash, pages = read(folder / name)
        txt = pages[max(0, page - 1)]
        for anchor in anchors:
            if anchor not in txt:
                raise ValueError(f'{key} · cannot find {anchor!r} on page {page}')
        url = SOURCES[name] + (f'#page={page}' if page else '')
        writer.writerow([key, name, page or '', locator, file_hash, digest(txt.encode()), url])
    return out.getvalue()


def check(folder):
    fresh = list(csv.DictReader(io.StringIO(extract(folder))))
    with TABLE.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    if len(saved) != len(fresh):
        raise ValueError('Page count changed')
    for before, after in zip(saved, fresh):
        if after['file'].endswith('.html') and before['text_sha256'] == after['text_sha256']:
            if before['file_sha256'] != after['file_sha256']:
                print('HTML bytes changed. Normalized article text still matches.')
                after['file_sha256'] = before['file_sha256']
        if before != after:
            raise ValueError(f"Review changes to {before['key']}")
    note = TABLE.with_suffix('.md').read_text(encoding='utf-8')
    if len({row['key'] for row in saved}) != len(saved):
        raise ValueError('Duplicate case key')
    if set(re.findall(r'\]\((https://[^)]+)\)', note)) != {row['url'] for row in saved}:
        raise ValueError('The note and source register no longer share the same locators')
    counts = read(folder / 'kygeo.pdf')[1][18]
    n, active, done, idle, proposed, parcels = map(int, re.findall(r'\d+', counts.split('total of ', 1)[1].split(' parcels.', 1)[0]))
    if active + done + idle + proposed != n or parcels != 22:
        raise ValueError('Quarry categories no longer reconcile')
    op = read(folder / 'kycpa.pdf')[1][28]
    yields = re.findall(r'([\d,.]+) cubic yards', op)
    volume = sum(Decimal(y.replace(',', '')) for y in yields)
    areas = read(folder / 'kyncc.pdf')[1][48].split('most recent applications')[1]
    a, b, c, total = map(Decimal, re.findall(r'([\d.]+) acres', areas))
    if volume != Decimal('4979439.073') or a + b + c != Decimal('130.75') or total != 130:
        raise ValueError('Review the volume or area comparison')
    print(f'{len(saved)} locators, {len(SOURCES)} sources. {n} listings, {parcels} parcels, {proposed} proposals.')
    print(f'Proposed yields sum to {volume} yd³. Listed areas sum to {a+b+c} acres. Neither implies extraction or unique land area.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    check(parser.parse_args().folder)
