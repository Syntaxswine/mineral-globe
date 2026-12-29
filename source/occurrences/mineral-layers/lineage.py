"""Public, record-level documentation flags. No inference of mineral attribution."""
import argparse
import csv
import gzip
import io
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path
from missing import HERE, HASH, read_network

DEST = HERE/'lineage.json.gz'
FULL = '5ae9a451d862a7c4d0ef87b76751c9f3a74a025fd5e9fae3c469fbd0e6dd2b8d'
COMPACT = '31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477'
# Only fold reviewed bibliographic variants. Elsewhere use the full normalized
# citation. A date, first author, or a shared institution alone is insufficient.
WORKS = (
    (r'^CURREY.*1859, A GEOLOGICAL VISIT TO THE VIRGINIA COPPER REGION', 'Currey (1859) · Virginia copper region'),
    (r'^HENRY.*1979, ORE MINERALOGY OF THE GREAT GOSSAN LEAD', 'Henry, Craig & Gilbert (1979) · Great Gossan Lead'),
    (r'^BROWN.*1935, QUANTITATIVE STUDY OF ORE ZONING, AUSTINVILLE', 'Brown (1935) · Austinville ore zoning'),
    (r'^WRIGHT.*RAMAN.*1948, THE GOSSAN LEAD, CARROLL COUNTY', 'Wright & Raman (1948) · Gossan Lead'),
    (r'^1948 (?:RECON|OTHER) .*WRIGHT.*RAMAN.*OPEN.FILE REPORT', 'Wright & Raman (1948) · Gossan Lead'),
    (r'^WATSON, T\.L\., 1907, MINERAL RESOURCES OF VIRGINIA', 'Watson (1907) · Mineral Resources of Virginia'),
    (r'^(?:MCCREATH.*D.INVILLIERS.*1887, THE NEW? RIVER.CRIPPLE CREEK|SRC.REF: MCCREATH AND D.INVILLIERS \(1887\))', 'McCreath & d’Invilliers (1887) · New River–Cripple Creek'),
    (r'^WEED.*1911, COPPER DEPOSITS OF THE APPALACHIAN STATES', 'Weed (1911) · Appalachian copper deposits'),
    (r'^ROSS.*1935, ORIGIN OF THE COPPER DEPOSITS OF THE DUCKTOWN TYPE', 'Ross (1935) · Ducktown-type copper deposits'),
)


def citation(text):
    text = ' '.join(text.split())
    upper = text.upper()
    for pattern, label in WORKS:
        if re.search(pattern, upper):
            return label, label
    # Skip unidentifiable placeholders, production events and bare names.
    if not re.search(r'\b(?:1[789]|20)\d{2}\b', upper) or re.match(r'^\d{4} ', upper):
        return None, None
    key = re.sub(r'[\W_]', '', upper)
    if len(key) < 14:
        return None, None
    return key, text if len(text) <= 98 else text[:96]+'…'


def build(compact, full):
    if HASH(compact.read_bytes()) != COMPACT or HASH(full.read_bytes()) != FULL:
        raise ValueError('Unexpected MRDS archive. Check the edition before refreshing.')
    wanted, _, digest = read_network(HERE.parents[2])
    ids = wanted['MRDS']
    rows = {}
    with zipfile.ZipFile(compact) as z, io.TextIOWrapper(z.open('mrds.csv'), encoding='latin1', newline='') as f:
        for r in csv.DictReader(f):
            code = r['dep_id']
            if code in ids:
                rows[code] = [r['score'], 0, 0, '', 0]
    if set(rows) != ids.keys():
        raise ValueError('Missing compact records')
    sources, labels, reporters, names = {}, [''], {}, ['']
    seen = set()
    ref_counts = defaultdict(int)

    def read(table):
        with io.TextIOWrapper(z.open(table+'.txt'), encoding='latin1', newline='') as f:
            for row in csv.DictReader(f, delimiter='\t'):
                code = row['dep_id']
                if code in ids:
                    yield code, row

    with zipfile.ZipFile(full) as z:
        for code, r in read('MRDS'):
            lon, lat = ids[code]
            if abs(float(r['longitude'])-lon) < .00001 and abs(float(r['latitude'])-lat) < .00001:
                seen.add(code)
        for code, r in read('Reporter'):
            if code not in seen or r['rpr_tp'] != 'R':
                continue
            name = r['reporter'].split(' (')[0].strip()
            if not name or name.upper() in ('UNKNOWN', 'UNIDENTIFIED', 'ANONYMOUS'):
                continue
            # If the original reporter is ambiguous, do not choose one.
            if rows[code][2]:
                rows[code][2:4] = [-1, '']
                continue
            if name not in reporters:
                reporters[name] = len(names)
                names.append(name[:70])
            date = re.fullmatch(r'\d+-(\w{3})-(\d{2}|\d{4})', r['rpt_date'])
            when = ''
            if date:
                month, year = date.groups()
                if len(year) == 2:
                    year = ('20' if int(year) < 20 else '19')+year
                if 1900 <= int(year) <= 2019:
                    when = month.title()+' '+year
            rows[code][2:4] = [reporters[name], when]
        for code, r in read('Reference'):
            if code not in seen:
                continue
            key, label = citation(r['refs'])
            if not key:
                continue
            if key not in sources:
                sources[key] = len(labels)
                labels.append(label)
            ref = sources[key]
            if r['line'] == '1':
                rows[code][1] = ref
            if label.startswith('Wright & Raman (1948)'):
                rows[code][4] = max(rows[code][4], 1 if r['refs'].startswith('1948') else 2)
            if ref not in rows[code][5:]:
                rows[code].append(ref)
                ref_counts[ref] += 1
    # Store first entries and shared works. The compact, human-readable
    # labels are for display only. Equality was determined before truncation.
    keep = {r[1] for r in rows.values()} | {i for i, n in ref_counts.items() if n > 1} | {0}
    index = {i: j for j, i in enumerate(sorted(keep))}
    for r in rows.values():
        r[1] = index[r[1]]
        r[2] = max(0, r[2])
        r[5:] = sorted(index[i] for i in r[5:] if i in keep)
    print('MRDS', len(rows), 'matched positions', len(seen), 'first reference', sum(bool(r[1]) for r in rows.values()))
    return dict(network=digest, full=FULL, compact=COMPACT, rows=rows, reporters=names,
                works=[labels[i] for i in index])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('compact', type=Path)
    parser.add_argument('full', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = json.dumps(build(args.compact, args.full), ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    if args.write:
        DEST.write_bytes(gzip.compress(data, compresslevel=8, mtime=0))
    if gzip.decompress(DEST.read_bytes()) != data:
        raise ValueError('Unexpected lineage index. Review the inputs before using --write.')
    print('Verified', DEST.stat().st_size, 'compressed bytes', HASH(data))
