"""Rebuild the public original-list index. No requests or changes to the source files."""
import argparse
import base64
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEST = HERE / 'missing.json.gz'
SOURCES = ('MRDS', 'MED', 'VMS', 'pCu', 'sedCu', 'TAS', 'VIC')
FIELDS = ('Ore', 'Gangue', 'Other material', 'Locality list', 'Column 41', 'Minerals', 'Associated')
HASH = lambda b: hashlib.sha256(b).hexdigest()


@lru_cache(maxsize=60000)
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.casefold()) if c.isalnum())


def read_network(root):
    """Only the shipped public membership IDs may enter this artifact."""
    page = (root / 'index.html').read_bytes()
    manifest = json.loads((root / 'provenance.json').read_bytes())

    def decode(marker, file):
        packed = base64.b64decode(page.split(marker, 1)[1].split(b'"', 1)[0])
        if HASH(packed) != manifest['payload_sha256'][file]:
            raise ValueError('Wrong public payload for '+file)
        return json.loads(gzip.decompress(packed))

    catalog = decode(b'const bytes=Uint8Array.from(atob("', 'catalog.gz')
    network = decode(b'const networkPayload=()=>"','network.gz')
    sites = catalog['sites'] + network['extra']
    wanted = {src: {} for src in SOURCES}
    for i, _, ids in network['records']:
        lon, lat, _, _, src, code = sites[i][:6]
        if src not in wanted:
            continue
        if str(code) in wanted[src]:
            raise ValueError('Repeated source ID '+str(code))
        wanted[src][str(code)] = (lon, lat)
    # Same normalisation as coverage.py, including group subtypes and aliases
    # found in the public network (not just catalogue key spellings).
    known = {norm(k.removeprefix('native_')) for k in catalog['items']}
    for key, term, *_ in network['terms']:
        known.update(norm(part) for part in term.split(' / '))
    known.update('celestite baryte lollingite niccolite kottigite sulphur haematite sphene fluorspar'.split())
    return wanted, known, manifest['payload_sha256']['network.gz']


def extract(base, root):
    wanted, known, digest = read_network(root)
    register = json.loads((HERE.parent / 'sources.json').read_bytes())
    files = {}
    for src in ('MED', 'MRDS', 'VMS', 'pCu'):
        for entry in register[src]['files']:
            files[entry['file']] = entry['sha256']
    files['tbl_mineral.csv'] = '452a5a8feba57dcf628eedd381d3be0121f44c48790bf729b4c698f70d650975'
    for name, sha in files.items():
        if HASH((base/name).read_bytes()) != sha:
            raise ValueError('Unexpected archive '+name)

    lookup = {}
    with (base/'tbl_mineral.csv').open(encoding='utf-8', newline='') as f:
        for item in csv.DictReader(f, delimiter='\t'):
            name = item['mineral_name'].strip()
            # Avoid confusing bare elements / commodities with native minerals.
            if len(item['chemistry_elements'].strip().split()) < 2 or norm(name) in known:
                continue
            lookup[name.casefold()] = name

    rows = {src: {} for src in SOURCES}
    names, tokens, signatures = {}, {}, {}
    depths = [None]  # indexed by signature, including lists without any new name
    source_counts = Counter()

    def add(src, code, number, fields, x=None, y=None):
        code = str(code)
        if code not in wanted[src]:
            return
        if code in rows[src]:
            raise ValueError('Multiple input rows for '+src+' '+code)
        if x is not None:
            lon, lat = wanted[src][code]
            if abs(float(x)-lon) > .00001 or abs(float(y)-lat) > .00001:
                raise ValueError('Coordinates changed for '+src+' '+code)
        ids, signature = set(), []
        for role, text in fields:
            if role != 'Other material':
                signature.append((role, text or ''))
            for piece in (text or '').split(','):
                term = piece.strip()
                name = lookup.get(term.casefold())
                if not name:
                    continue
                key = names.setdefault(name, len(names))
                token = (key, FIELDS.index(role), term)
                ids.add(tokens.setdefault(token, len(tokens)))
        # Equal ordered primary-field lists share an integer, even at different
        # coordinates. Keep that diagnostic separate from position counts.
        family = signatures.setdefault((src, tuple(signature)), len(signatures)+1)
        if family == len(depths):
            # Count a term once per role. Preserve the original lists, including
            # order and spelling, for equality. Only MRDS has the two roles.
            fields = [set(), set()]
            for role, text in signature:
                j = int(src == 'MRDS' and role == 'Gangue')
                fields[j].update(x.strip().casefold() for x in text.split(',') if x.strip())
            depths.append([len(f) for f in fields])
        rows[src][code] = [number, family, *sorted(ids)]
        source_counts[src] += bool(ids)

    with zipfile.ZipFile(base/'mrds.zip') as z, io.TextIOWrapper(z.open('mrds.csv'), encoding='latin1', newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            add('MRDS', row['dep_id'], i, zip(FIELDS, [row['ore'], row['gangue'], row['other_matl']]),
                row['longitude'], row['latitude'])
    with (base/'MED_export.csv').open(encoding='utf-8') as f:
        next(f)
        for i, line in enumerate(f, 2):
            row = line.rstrip('\r\n').split('\t')
            if row[2] == '1' and row[7] == 'mindat' and row[0] in wanted['MED']:
                y, x = row[6].split(',')
                add('MED', row[0], i, [('Locality list', row[-1])], x, y)
    with (base/'../of2009-1034_data/VMS.tab').open(encoding='mac_roman', newline='') as f:
        for i, row in enumerate(csv.reader(f, delimiter='\t'), 1):
            add('VMS', i, i, [('Column 41', row[40])], row[13], row[9])

    sys.path.insert(0, str(base.parent/'deps'))
    import pyogrio
    gdb = '/vsizip/{'+(base.parent/'copper.zip').as_posix()+'}/sir20105090z_gis.zip/USGS_global_copper.gdb'
    for src in ('pCu', 'sedCu'):
        meta, _, _, columns = pyogrio.raw.read(gdb, layer=src+'_deps_pros', read_geometry=False,
                                               columns=['GMRAP_ID', 'Longitude', 'Latitude', 'Minerals'])
        for record in zip(*columns):
            row = dict(zip(meta['fields'], record))
            add(src, row['GMRAP_ID'], 0, [('Minerals', row['Minerals'])], row['Longitude'], row['Latitude'])

    # Read only the two public regional mineral fields. No private inventories,
    # commodities or unrelated material from regional.json is copied.
    regional = json.loads((base/'regional.json').read_bytes())
    for src, role in [('TAS', 'Gangue'), ('VIC', 'Associated')]:
        for code in sorted(wanted[src]):
            row = regional[code]
            if row['source'] != src:
                raise ValueError('Regional source mismatch '+code)
            fields = [(r, term) for r, term, _ in row['fields'] if r == role]
            add(src, code, 0, fields, row['lon'], row['lat'])
    for src in SOURCES:
        if rows[src].keys() != wanted[src].keys():
            raise ValueError('Missing '+src+' records '+str(list(wanted[src].keys()-rows[src].keys())[:5]))
    print('Records with additional names / checked', {s: (source_counts[s], len(rows[s])) for s in SOURCES})
    print(len(names), 'candidate names across', sum(map(len, rows.values())), 'source records')
    return dict(network=digest, files=files, fields=FIELDS, names=list(names), terms=list(tokens), rows=rows,
                depths=depths)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, default=HERE.parent, help='Original source/occurrences directory')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    extracted = extract(args.inputs.resolve(), HERE.parents[2])
    raw = json.dumps(extracted, separators=(',', ':'), ensure_ascii=False, sort_keys=True).encode()
    if args.write:
        DEST.write_bytes(gzip.compress(raw, compresslevel=8, mtime=0))
    if gzip.decompress(DEST.read_bytes()) != raw:
        raise ValueError('Rebuild missing.json.gz with --write after reviewing the input changes')
    print('Verified original-list index', len(DEST.read_bytes()), 'bytes', HASH(raw))
