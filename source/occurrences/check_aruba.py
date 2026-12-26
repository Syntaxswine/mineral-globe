"""Independent consistency checks for historical Aruba positions, passages and lots."""
from collections import Counter
import hashlib
import math
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[2]

def check_tables(table,data):
    for k,v in data.items():
        assert table('Vugg-Aruba-'+k+'.csv')==[{a:str(b) for a,b in r.items()} for r in v]

def verify(data,rows,table,manifest):
    a=data['aruba']
    for key in a:
        name='Vugg-Aruba-'+key+'.csv'
        assert manifest['audits'][name]==hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    check_tables(table,a)
    points=a['marks']
    assert Counter(r['kind'] for r in points)=={'phosphate':2,'tools':10,'gold':5,'shared':6}
    assert {r['site'] for r in points}=={k for k in rows if k.startswith('AWM-')}=={f'AWM-{n}' for n in range(1,24)}
    controls=a['controls']
    hills=[p for p in controls if p['role']=='Hill']
    assert len(hills)==11
    assert [(p['raw_m'],p['test_m']) for p in controls if p['role']=='Held out']==[(653,95),(629,29)]
    assert max(p['test_m'] for p in hills)==240
    dx,dy=[round(median(p[k]-p['grid_'+k] for p in hills),6) for k in ('lon','lat')]
    assert (dx,dy)==(.00585,.001064)
    for p in points:
        k=p['site']
        assert rows[k][:2]==[round(p['grid_lon']+dx,6),round(p['grid_lat']+dy,6)]
        assert rows[k][3:6]==['Aruba',{'phosphate':'Phosphate','gold':'Gold'}.get(p['kind'],''),'']
        assert data['regional'][k]['aw']==k
        assert (p['interior']=='no')==(p['kind']=='phosphate')==(data['pointChanges'].get(k)=='')
        # Forward interpolation of published rounded positions must recover each pixel.
        import json
        u=(3600*p['grid_lon']+p['west_arcsec'])/260
        v=(p['north_arcsec']-3600*p['grid_lat'])/260
        for axis,expected in enumerate([p['x'],p['y']]):
            nw,ne,se,sw=[xy[axis] for xy in json.loads(p['nw_ne_se_sw'])]
            test=(1-v)*((1-u)*nw+u*ne)+v*((1-u)*sw+u*se)
            assert math.isclose(test,expected,abs_tol=.04)
    survey=a['survey']
    assert [r['number'] for r in survey]==list(range(1,159)) and len({r['district'] for r in survey})==16
    assert [survey[i-1]['name'] for i in (32,47,130,158)]==['Meme','Henry','Sombrero','Serro Colorado II']
    assert Counter(r['evidence'] for r in survey)=={'Excavation described':61,'Work reported':18,
        'No work reported by Taylor':36,'Group account':21,'Branch only':1,'Work unresolved':21}
    lots={r['lot']:r for r in a['lots']}
    assert len(lots)==35 and sum(r['bags'] for r in lots.values())==1134
    assert [k for k,r in lots.items() if r['selection']=='Selected ore']==['SXX']
    assert [(lots[k]['gold_oz'],lots[k]['gold_dwt'],lots[k]['gold_gr']) for k in ('S','SXX')]==[('2','6','0'),('6','10','')]
    assert len(a['shipments'])==23
    for t in a['shipments']:
        assert sum(lots[k]['bags'] for k in t['lots'].split(','))==t['certificate']
        assert (t['certificate']==t['reported'])==(t['number']!=84)
    assert a['shipments'][0]['reported']==32 and a['shipments'][1]['certificate']==180

def sources(table):
    import aruba
    import aruba_scan
    registers=table('Vugg-regional-sources.csv')
    local=[r for r in registers if r['file'].startswith('literature/aruba/') or r['file']=='literature/nea/gn-AW.zip']
    assert len(local)==16
    for r in local:
        assert hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
    check_tables(table,aruba.build())
    aruba_scan.verify()
