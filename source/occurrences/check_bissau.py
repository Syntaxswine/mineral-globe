"""Cross-check the public Guinea-Bissau evidence and optionally replay the local surveys."""
from collections import Counter
from pathlib import Path
import hashlib
import sys

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    d=data['bissau']
    src={t['file']:t for t in table('Vugg-regional-sources.csv')}
    digests={}
    for k,n in dict(sites=58,controls=25,points=3,comparison=1,notes=24,growth=6,
                    output=9,production=30,totals=4,water=63).items():
        f='Vugg-Bissau-'+k+'.csv'
        assert manifest['audits'][f]==hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
        assert len(d[k])==n and table(f)==[{a:str(b) for a,b in r.items()} for r in d[k]],k
        for t in d[k]:
            s=src[t['file']]
            assert s['sha256']==t['file_sha256']
            assert t['url']==s['input_or_query']+'#page='+str(t['page'])
            assert digests.setdefault((t['file'],t['page']),t['text_sha256'])==t['text_sha256']
    mapped={t['site']:t for t in d['sites'] if t['site']}
    assert sorted(t['number'] for t in mapped.values())==[
        11,12,21,23,24,33,34,39,40,41,42,53,54,58,59,60,61,62,63,64,65,66,85,86]
    assert Counter(t['decision'] for t in d['sites'])=={
        'Historic working':19,'Hold location':2,'Hold deposit or prospect':32,
        'Classifications differ':4,'Map evidence only':1}
    assert {t['name'] for t in d['sites'] if t['decision']=='Hold location'}=={'Catió'}
    assert all(not t['lon'] and not t['lat'] for t in d['sites'] if not t['site'])
    assert {k for k,r in rows.items() if r[3]=='Guinea-Bissau'}==set(mapped)|{'GW-S','GW-F'}
    for k,v in mapped.items():
        assert rows[k][:2]==[v['lon'],v['lat']] and rows[k][4]==v['commodity']
        assert data['regional'][k]['gw']=='sites/'+str(v['number'])
    assert rows['DGGM-11'][:2]==rows['DGGM-12'][:2]
    assert len({tuple(rows[k][:2]) for k in mapped})==23
    assert {r['id'] for r in table('Vugg-point-review.csv') if r['source_code']=='GW'}=={'DGGM-42','DGGM-65'}
    assert next(t for t in data['world'] if t['code']=='GW')['point_records']==24
    assert len({v['site'] for v in d['output']})==5
    for v in d['totals']:
        assert v['printed_m3']==v['sum_m3']==sum(t['m3'] for t in d['production'] if v['commodity']==t['commodity'])
    assert sum(v['sum_m3'] for v in d['totals'])==186892
    a,b,c=d['points']
    for t in (a,c):assert rows[t['id']][:2]==[t['lon'],t['lat']]
    assert b['id']=='GB 2' and b['in_TW57521'] and not b['in_symbol'] and b['id'] not in rows
    assert a['in_symbol'] and a['in_TW57521'] and not c['in_TW57521']
    # Independent area check from the rounded paths embedded for plotting.
    def area(ring):
        return abs(sum((x-u)*(y+v)/2 for (x,y),(u,v) in zip(ring,ring[1:])))
    comp=d['comparison'][0]
    for k,field in [('tw','outline_m2'),('pit','symbol_m2')]:
        assert abs(area(d['paths'][k])-comp[field])<4
    assert (comp['symbol_pct'],comp['outline_pct'],comp['separation_m'])==(97.5,47.61,235.7)
    assert len({(t['field'],t['sample']) for t in d['water']})==63
    for r in d['water']:
        assert r['sample']=='BC-SW-15-0'+str(r['column']) and r['site']=='GW-F'
        assert 'surface water' in r['medium'] and r['field']!='Salinity'
        if r['field']=='Mercury':assert r['qualification'].startswith('Non-detect') and r['printed']=='0.05'
    if '--sources' in sys.argv:
        import bissau as g
        assert g.build()==d
        # Re-read specific columns, not the well measurements in 11.15.
        import subprocess
        doc=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',g.KP,'-'],
            stderr=subprocess.DEVNULL).decode().split('\f')
        for i in range(0,63,3):
            cells=d['water'][i:i+3]
            a=cells[0]
            for page in ([111,136] if i<54 else [136]):
                lines=[' '.join(line.split()) for line in doc[page-1].splitlines()]
                line,=[l for l in lines if l.startswith(a['field']+' ')]
                assert line.split()[-3:]==[v['printed'] for v in cells]
                assert a['unit'].replace('₃','3') in line
    print('Guinea-Bissau · 26 records, 2 unresolved locations, 30 regional volumes and 63 surface-water cells.')
