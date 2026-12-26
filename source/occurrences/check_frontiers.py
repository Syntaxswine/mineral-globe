"""Cross-check survey decisions against the public payload, then against the saved survey files."""
from pathlib import Path
from collections import Counter
import json,hashlib
import zbudza

ROOT=Path(__file__).resolve().parents[2]
def obj():
    return json.loads((ROOT/zbudza.FILE).read_bytes())
def strings(a):
    return [{k:str(v) for k,v in r.items()} for r in a]
def verify(data,rows,table,manifest):
    for file in ('Vugg-Frontier.csv','Vugg-Frontier-samples.csv',zbudza.FILE):
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==manifest['audits'][file]
    d=data['frontier']
    assert table('Vugg-Frontier.csv')==strings(d['sites'])
    assert table('Vugg-Frontier-samples.csv')==strings(d['samples'])
    places={r['key']:r for r in d['sites']}
    mapped={k:r for k,r in places.items() if r['status']}
    assert set(mapped)=={k for k in rows if k.startswith(('GMS-','ISP-','FKQ-'))}
    assert len(places)==57 and len(mapped)==34
    counts=Counter(r['code'] for r in mapped.values())
    assert counts==dict(GM=17,FK=6,AI=1,BL=1,BQ=3,CW=1,TC=3,VG=1,SX=1)
    assert all(x['public_records']==counts[x['code']] for x in data['world'] if x['code'] in counts)
    for k,r in places.items():
        assert (k in rows)==bool(r['longitude'])==bool(r['latitude'])==(r['decision']=='mapped')
        if k in mapped:
            assert rows[k][:3]==[r['longitude'],r['latitude'],r['name']]
            assert rows[k][4]==r['material']
        if k in ('GMS-1','GMS-3','GMS-7','GMS-8'):
            assert ' E ' in r['original'] and r['longitude']<0 and 'Inferred W' in r['position']
    assert not set('GMS-2 GMS-4 GMS-B8 GMS-B9 GMS-C5 GMS-C12 ISP-3576918 ISP-4796563'.split())&set(mapped)
    assert {x['id'] for x in table('Vugg-point-review.csv')
            if x['id'] in mapped}=={'ISP-3577679','FKQ-4','ISP-3513080'}
    s=d['samples']
    assert len(s)==36 and [r['difference_m'] for r in s[:11]]==[2599,616]+[0]*7+[673,12653]
    assert [r['table'] for r in s if r['observation']=='Cu']==['205']
    assert sum(not a['sha256'] for a in places.values())==14
    z=obj()
    zbudza.verify(z)
    assert json.loads((ROOT/'index.html').read_bytes().split(b'const zbudza=',1)[1].split(b';',1)[0])==z
def sources(table):
    import survey_frontiers as sf
    from shapely.ops import nearest_points
    from inventory_inputs import INPUTS
    sources={a['file']:a for a in table('Vugg-regional-sources.csv')}
    for f,u in INPUTS.items():
        if f.startswith('gaps26/'):
            assert sources[f]['sha256']==sf.digest(f.split('/')[1])
            assert sources[f]['input_or_query']==u
    def replay(f,records):
        assert table(f)==strings(records)
    d=sf.register(lambda *a,**kw:None,replay)
    _,_,geom,attr=sf.pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    coast={}
    for r in d['sites']:
        if not r['status']:continue
        p=sf.sh.Point(r['longitude'],r['latitude'])
        g=sf.sh.union_all(sf.sh.from_wkb(geom[attr[0]==r['code']]))
        if not g.contains(p):
            coast[r['key']]=sf.metres(*[tuple(t.coords[0]) for t in nearest_points(p,g)])
    assert coast=={'FKQ-4':713,'ISP-3513080':450,'ISP-3577679':1410}
    assert sf.metres(sf.point(sf.geo('VG')['3577679']),sf.point(sf.geo('VG')['11971736']))<150
    assert 'Town Salina middle: 2375676.00 m N' in sf.page('govtc.pdf',501)
    zbudza.sources(obj())
