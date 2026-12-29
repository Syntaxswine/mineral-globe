"""Build a small, edition-bound index of candidate mentions in public USGS notes."""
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
from lineage import COMPACT, FULL
from passages import index_passages

DEST = HERE/'notes.json.gz'


def build(compact, full):
    if HASH(compact.read_bytes()) != COMPACT or HASH(full.read_bytes()) != FULL:
        raise ValueError('Unexpected MRDS archive')
    wanted, _, digest = read_network(HERE.parents[2])
    ids = wanted['MRDS']
    original = gzip.decompress((HERE/'missing.json.gz').read_bytes())
    raw = json.loads(original)
    if digest != raw['network'] or set(ids) != set(raw['rows']['MRDS']):
        raise ValueError('Rebuild the original lists for this network first')
    # Compare to BOTH compact lists regardless of the live field filter.
    candidates = {raw['terms'][j][0] for row in raw['rows']['MRDS'].values() for j in row[2:]}
    names = {raw['names'][j].casefold() for j in candidates}
    compound = [re.compile(r'(?<!\w)'+re.escape(m)+r'(?!\w)', re.I)
                for m in sorted(names) if not m.isalpha()]
    words = re.compile(r'\w+')
    roles, paper, labels = {}, [], {}
    with zipfile.ZipFile(compact) as z, io.TextIOWrapper(z.open('mrds.csv'), encoding='latin1', newline='') as f:
        for r in csv.DictReader(f):
            code = r['dep_id']
            if code not in ids:
                continue
            labels[code] = r['site_name']
            roles[code] = [{s.strip().casefold() for s in r[field].split(',') if s.strip()}
                           for field in ('ore', 'gangue', 'other_matl')]
            if re.search(r'(?:PAP[EA]R|P\.\s*P\.)\s*445(?!\d)', r['ref'], re.I) and r['state'].upper() == 'IDAHO':
                paper.append(code)
    if set(roles) != set(ids):
        raise ValueError('Missing compact records')

    def read(table):
        with io.TextIOWrapper(z.open(table+'.txt'), encoding='latin1', newline='') as f:
            for d in csv.DictReader(f, delimiter='\t'):
                if d['dep_id'] in ids:
                    yield d['dep_id'], d

    rows, approx, hits = {}, set(), defaultdict(lambda: defaultdict(list))
    identical = {}
    geology = defaultdict(list)
    listed = defaultdict(dict)
    with zipfile.ZipFile(full) as z:
        for code, r in read('MRDS'):
            x, y = ids[code]
            if abs(float(r['longitude'])-x) < .00001 and abs(float(r['latitude'])-y) < .00001:
                rows[code] = 0
        for code, r in read('Coords'):
            if code in rows and r['pnt_ref'].strip().lower() == 'approximate':
                approx.add(code)
        for code, r in read('Comments'):
            text = ' '.join(r['cmt_txt'].split())
            if code not in rows or not text:
                continue
            kind = r['ctg']
            rows[code] |= {'Geology': 4, 'Deposit': 2}.get(kind, 1)
            # A hyphen separates names in a rock description. Never match a
            # substring like "talc" in "talcose". Keep the first hit per line.
            found = {}
            for match in words.finditer(text):
                key = match[0].casefold()
                if key in names:
                    found.setdefault(key, match)
            for rx in compound:
                if match := rx.search(text):
                    found.setdefault(match[0].casefold(), match)
            if kind == 'Geology':
                geology[code].append((r['line'], r['cmt_txt'], set(found)))
            for key, match in found.items():
                ore, gangue, other = roles[code]
                if key in ore or key in gangue:
                    if kind == 'Geology':
                        listed[code][key] = [['Geology']]
                    continue
                i, j = match.span()
                fragment = ('…' if i > 104 else '') + text[max(i-104, 0):j+88] + ('…' if j+88 < len(text) else '')
                # A short local phrase and an exact raw line are different
                # dependencies. Assign opaque integers before discarding text.
                before = words.findall(text[:i].casefold())
                after = words.findall(text[j:].casefold())
                left = max(min(4, len(before)), 8-len(after))
                window = (before[-left:] if left else []) + [key] + after[:8-left]
                phrase = ' '.join(window) if len(window) == 9 else ''
                signature = (kind, r['cmt_txt'])
                line_id = identical.setdefault(signature, len(identical)+1)
                hits[code][key].append([kind, r['line'], fragment, int(key in other),
                                        phrase, line_id, len(r['cmt_txt'])])
    print('Coordinate matches', len(rows), 'comment coverage', sum(bool(x) for x in rows.values()),
          'approximate', len(approx), 'PP 445', len(paper), 'record and name pairs', sum(map(len, hits.values())))
    # Apply the same sentence and comment tests to filed positives, without
    # entering them in the survey of omissions or importing prose as evidence.
    requested = {code: {**hits.get(code, {}), **listed.get(code, {})} for code in set(hits) | set(listed)}
    passages = index_passages(geology, requested, labels)
    links = {}
    for code, terms in listed.items():
        for key in terms:
            entries = passages.get(code, {}).pop(key, [])
            if not entries:
                continue
            peers = [{ref[1] for ref in p['related'] if ref[0] in ('Matching sentence', 'Identical comment')}
                     for p in entries]
            links.setdefault(code, {})[key] = [len(entries), sum(map(bool, peers)), sorted(set().union(*peers))]
    return dict(network=digest, full=FULL, compact=COMPACT, original=HASH(original), listed=links,
                passages={code: names for code, names in passages.items() if names},
                rows=rows, approx=sorted(approx), paper=sorted(paper), hits=hits)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('compact', type=Path)
    parser.add_argument('full', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = json.dumps(build(args.compact, args.full), sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
    if args.write:
        DEST.write_bytes(gzip.compress(data, compresslevel=8, mtime=0))
    if gzip.decompress(DEST.read_bytes()) != data:
        raise ValueError('Unexpected notes. Review inputs before using --write.')
    print('Verified', DEST.stat().st_size, 'compressed bytes', HASH(data))
