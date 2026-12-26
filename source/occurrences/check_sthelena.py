"""Audit the Atlantic working register, distinct inclusion scopes and printed labels."""
from pathlib import Path
from collections import Counter
import hashlib
import sys

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    d=data['atlantic']
    sources={t['file']:t for t in table('Vugg-regional-sources.csv')}
    seen={}
    for k,n in dict(sites=5,records=19,heritage=7,inclusions=37,notes=10).items():
        f='Vugg-Atlantic-'+k+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
        assert len(d[k])==n and table(f)==[{a:str(b) for a,b in r.items()} for r in d[k]]
        for t in d[k]:
            s=sources[t['file']]
            assert t['file_sha256']==s['sha256']
            assert t['url']==s['input_or_query']+('#page='+str(t['page']) if t['page'] else '')
            assert seen.setdefault((t['file'],t['page']),t['text_sha256'])==t['text_sha256']
            assert bool(t['text_sha256'])==(t['file']!='sh20.pdf')
    assert len({k[0] for k in seen})==12
    codes={t['site'] for t in d['sites']}
    assert codes=={k for k in rows if k.startswith('SHQ-')}=={f'SHQ-{n}' for n in range(1,6)}
    assert {t['site'] for t in d['records']}==codes|{''}
    area=next(r for r in data['world'] if r['code']=='SH')
    assert area['public_records']==area['point_records']==5 and area['no_commodity']==1
    assert not codes.intersection(data['pointChanges'])
    assert [(r['utm30s_e'],r['utm30s_n']) for r in d['sites']]==[
        (208200,8236000),(214950,8235900),(206250,8234250),(210300,8237400),(206650,8235650)]
    for r in d['sites']:
        k=r['site']
        assert data['regional'][k]['shq']==k
        assert rows[k][:5]==[r['lon'],r['lat'],r['name'],area['name'],r['commodity']]
        assert rows[k][6:9]==[r['status'],k,'Quarry']
    h=d['heritage']
    assert [t['asset'] for t in h]==[10023,10034,10249,10596,10617,10800,10946]
    assert [(t['asset'],t['site']) for t in h if t['site']]==[(10800,'SHQ-5')]
    assert h[4]['parcel']==h[5]['parcel']=='NG0327' and h[4]['decision']=='Use uncertain'
    q=d['inclusions']
    assert all(t['id']==f'FI-{i:02}' for i,t in enumerate(q,1))
    assert (q[0]['low'],q[0]['high'],q[0]['unit'])==(50,70,'wt% NaCl')
    assert q[3]['kind']=='Excluded matrix' and q[3]['low']==0.054
    assert [t['low'] for t in q if t['host'].startswith('ER 63-133')]==[-6,-1.7,-1.5]
    assert [t['measure'] for t in q if t['kind']=='Pooled']==['I/Cl','Br/Cl','Cl/³⁶Ar']
    assert all('Bingham' in t['scope'] for t in q[9:12])
    assert Counter(t['kind'] for t in q[12:])==dict(Gas=5,Liquid=20)
    assert {t['measure'] for t in q if t['unit']=='rare'}=={'CH4','O2'}
    assert all(t['low']==t['high']=='' for t in q[12:])
    if '--sources' in sys.argv:
        import sthelena
        from pyproj import Transformer
        assert sthelena.build()==d
        to_grid=Transformer.from_crs(4326,32730,always_xy=True)
        for r in d['sites']:
            e,n=to_grid.transform(r['lon'],r['lat'])
            assert abs(e-r['utm30s_e'])<.1 and abs(n-r['utm30s_n'])<.1
            assert abs((e-208000)*.26125+2374-r['pixel_x'])<8
            assert abs((8240000-n)*.26125+461-r['pixel_y'])<8
