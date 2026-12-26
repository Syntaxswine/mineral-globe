"""Compare registered deposit outlines without deduplicating mine identities."""
from collections import defaultdict
from pathlib import Path
import csv
import hashlib
import json
import shapely as sh
from poland import read_survey,shape

ROOT=Path(__file__).resolve().parents[2]

def compare():
    with (ROOT/'Vugg-Poland-fields.csv').open(encoding='utf-8-sig') as stream:
        ids=sorted({r['site'][4:] for r in csv.DictReader(stream)},key=int)
    live,old=read_survey()
    shapes=[]
    notes=defaultdict(list)
    for n in ids:
        parts=live.get(n) or old[n]
        shapes.append(sh.union_all([shape(a) for a in parts]))
        for a in parts:
            note=(a['NAKLADANIE'] or '').strip()
            if note:
                notes[n].append([a['layer'],a['OBJECTID'],hashlib.sha256(note.encode('utf-8')).hexdigest()])
    assert len(ids)==7342 and all(sh.is_valid(shapes))
    i,j=sh.STRtree(shapes).query(shapes,predicate='intersects')
    pairs=[]
    for a,b in sorted(zip(i,j)):
        if a>=b:continue
        x,y=shapes[a],shapes[b]
        area=sh.intersection(x,y).area
        if area<1:continue
        pairs.append([ids[a],ids[b],round(x.area,3),round(y.area,3),round(area,3)])
    # Curves here are display copies. Only the original polygons above
    # determine pair membership and areas.
    sketches={}
    involved={n for pair in pairs for n in pair[:2]}
    for n,geom in zip(ids,shapes):
        if n not in involved:continue
        reduced=sh.simplify(geom,1,preserve_topology=True)
        sketches[n]=[[[round(x,1),round(y,1)] for x,y in list(r.coords)[:-1]]
                     for g in sh.get_parts(reduced) for r in sh.get_rings(g)]
    return dict(notes=notes,pairs=pairs,sketches=sketches)

if __name__=='__main__':
    report=compare()
    print(len(report['notes']),len(report['pairs']),sum(1 for a,b,x,y,t in report['pairs'] if t/min(x,y)>.9))
    print([p for p in report['pairs'] if '19198' in p])
    (ROOT/'Vugg-Poland-overlap.json').write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
