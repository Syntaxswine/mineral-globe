"""Derive the unplaced facility search list without rebuilding the globe or needing its source cache."""
import argparse
import csv
import hashlib
import io
import re
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
COLUMNS=('mine','mine_with_other','blank_quarry_word','blank_mine_word','blank_no_word','other_type')

def read(path):
    with path.open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))

def category(entries):
    # Empty fields do not vote against an explicit type. Never infer a type from the commodity.
    types={r['type'] for r in entries if r['type']}
    if 'Mine'in types:return 'mine'if types=={'Mine'}else 'mine_with_other'
    if types:return 'other_type'
    names='\n'.join(r['name']for r in entries)
    if re.search(r'\bquarr(?:y|ies)\b',names,re.I):return 'blank_quarry_word'
    if re.search(r'\bmines?\b',names,re.I):return 'blank_mine_word'
    return 'blank_no_word'

def export(coverage,facilities):
    groups=defaultdict(list)
    for r in read(facilities):groups[r['facility']].append(r)
    pending=defaultdict(lambda:defaultdict(list))
    placed=set()
    for ident,entries in sorted(groups.items()):
        # A disagreement about a placement requires review before refreshing this list.
        assert len({(r['site'],r['code']) for r in entries})==1
        if entries[0]['site']:
            placed.add(ident)
            continue
        pending[entries[0]['code']][category(entries)].append(ident)
    fingerprint=hashlib.sha256(facilities.read_bytes()).hexdigest()
    seen=set()
    for r in read(coverage):
        cats=pending.pop(r['code'],{})
        lists={k:cats.get(k,[]) for k in COLUMNS}
        ids={x for group in lists.values() for x in group}
        assert not seen.intersection(ids)
        seen.update(ids)
        assert len(ids)==int(r['unplaced_ids'])==sum(map(len,lists.values()))
        yield dict(code=r['code'],name=r['name'],public_records=r['public_records'],
            yearbook_ids=r['yearbook_ids'],placed_ids=r['placed_ids'],unplaced_ids=len(ids),
            **{k:len(v) for k,v in lists.items()},**{k+'_ids':' '.join(v) for k,v in lists.items()},
            yearbook_sha256=fingerprint)
    assert not pending and seen==groups.keys()-placed

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Regenerate the companion CSV. Default checks the saved file.')
    opts=parser.parse_args()
    rows=list(export(ROOT/'Vugg-country-coverage.csv',ROOT/'Vugg-Yearbook.csv'))
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content=buf.getvalue().encode('utf-8-sig')
    out=ROOT/'Vugg-Yearbook-gaps.csv'
    if opts.write:out.write_bytes(content)
    assert out.read_bytes()==content,'Stale breakdown. Review and refresh with --write.'
    print(len(rows),'geographic labels,',sum(r['unplaced_ids']for r in rows),'unplaced IDs.')
    for name in COLUMNS:
        top=sorted((r for r in rows if r[name]),key=lambda r:(-r[name],r['code']))[:5]
        print(name,sum(r[name]for r in rows),[(x['code'],x[name])for x in top])
if __name__=='__main__':main()
