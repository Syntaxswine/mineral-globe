"""Checks independent of the rendered panels. For full raster replay run hebron_fit.py."""
import csv, hashlib, json, math
from pathlib import Path
from collections import Counter
from pyproj import Transformer

ROOT=Path('../..')
def digest(path):
    with Path(path).open('rb') as fp:
        return hashlib.file_digest(fp,'sha256').hexdigest()

def verify(data,rows,table,manifest):
    for name in ['Hebron.md','Hebron-fit.csv','Hebron-marks.csv','Hebron-plans.csv','Hebron-quarries.csv',
                 'Halite-laser.csv','Halite-cells.csv','Halite-core.csv','Halite-growth.csv','Halite-inputs.csv','Halite-study.json']:
        f='Vugg-'+name
        assert digest(ROOT/f)==manifest['audits'][f]
    sites=data['hebron']['rows']
    assert len(sites)==305 and {r['site'] for r in sites}=={k for k,r in rows.items() if r[3]=='Palestine, State of'}
    assert table('Vugg-Hebron-quarries.csv')==[{k:str(v) for k,v in t.items()} for t in sites]
    survey=next(r for r in data['world'] if r['code']=='PS')
    assert (survey['public_records'],survey['point_records'],survey['by_inventory'])==(305,311,'HBQ 305')
    assert not any(r['site'] in data['pointChanges'] for r in sites)
    assert Counter(r['proposal'] for r in sites)=={'':42,'Open space':229,'Development':34}
    assert {r['site'] for r in sites if not r['proposal'] and r['page']!=37}=={'HBQ-63-096','HBQ-54-008'}
    assert {r['area'] for r in sites if r['plan_label']=='107'}=={'Irbea','Beit Fajjar'}
    assert sum(bool(r['plan_label']) for r in sites)==223
    inputs={r['site']:r for r in table('Vugg-Hebron-marks.csv')}
    matches={(r['plan_page'],r['plan_x'],r['plan_y']):r for r in table('Vugg-Hebron-plans.csv')}
    fwd=Transformer.from_crs(4326,32636,always_xy=True)
    frames={r['map_page']:r for r in data['hebron']['controls']}
    for r in sites:
        key=r['site']
        assert rows[key][:2]==[r['longitude'],r['latitude']] and rows[key][4]=='Limestone'
        assert key.startswith('HBQ-'+str(r['page'])+'-')
        x,y=float(r['x']),float(r['y'])
        assert [x,y]==[float(inputs[key][k]) for k in ('x','y')]
        # Reverse from shipped degrees to source pixels using polar coordinates.
        a=frames[r['page']]
        e,n=fwd.transform(*rows[key][:2])
        u=e-699965-a['oct_x']*10
        v=3505995-n-a['oct_y']*10
        angle=math.atan2(v,u)+math.radians(1.1)
        length=math.hypot(u,v)*a['bar_px']/a['bar_m']/a['factor']
        assert math.dist([x,y],[a['cx']+length*math.cos(angle),a['cy']+length*math.sin(angle)])<.6
        if r['proposal']:
            p=matches.pop((r['plan_page'],r['plan_x'],r['plan_y']))
            assert (r['plan_label'],r['proposal'])==(p['label'],p['proposal']) and float(r['residual_px'])<16
    assert not matches
    fits=table('Vugg-Hebron-fit.csv')
    assert len(fits)==14 and all(float(r['peak'])>float(r['other_peak']) for r in fits)
    for a in frames.values():
        assert math.hypot(a['oct_x']-a['feb_x'],a['oct_y']-a['feb_y'])<=1
    s=(ROOT/'index.html').read_bytes().split(b'const brineStudy=',1)[1]
    d,end=json.JSONDecoder().raw_decode(s[:400000].decode('utf8','ignore'))
    assert d==json.loads((ROOT/'Vugg-Halite-study.json').read_bytes())
    assert table('Vugg-Halite-growth.csv')==[{k:str(v) for k,v in t.items()} for t in d['groups']]
    laser=d['laser']
    assert [list(r.values()) for r in table('Vugg-Halite-laser.csv')]==laser
    assert Counter(t[0] for t in laser)=={'DS-MS':12,'ZBZ-69':12,'WJ-3':8,'DN-6':22}
    assert set(range(1,24))-{int(t[1]) for t in laser if t[0]=='DN-6'}=={16}
    assert laser[1][4]=='' and sum(int(r[6]) for r in laser[:12])==2530
    assert [r[5] for r in laser]==['2250']*12+['860']*12+['740']*8+['1540']*22
    cells=table('Vugg-Halite-cells.csv')
    assert len(cells)==648 and sum(t['role']=='upper limit' for t in cells)==120
    for j,t in enumerate(cells):
        fi=laser[j//12]
        assert [t['sample'],t['inclusion'],t['value']]==[fi[0],fi[1],fi[5+j%12]]
        assert t['unit']==('mmol' if j%12<8 else 'umol')+'/kg H2O'
        assert t['field']==d['columns'][j%12].rsplit('_',1)[0]
        assert (t['role']=='Mg standard')==(j%12==0)
        assert t['value'].startswith('<')==(t['role']=='upper limit')
    assert [list(r.values())[1:-1] for r in table('Vugg-Halite-core.csv')]==d['core']
    assert len(d['core'])==1745 and len(set(map(tuple,d['core'])))==1733
    assert Counter(t[0] for t in d['core'])=={'MIS 7c':615,'MIS 7a':114,'MIS 5e':860,'MIS 5c':156}
    print('305 quarry symbols, 263 plan candidates, 648 laser-table entries and 1,745 inclusion sound measurements.')

def sources(table):
    from pypdf import PdfReader
    import hebron as h
    import brine_audit as b
    registered={t['file']:t for t in table('Vugg-regional-sources.csv')}
    registered.update({t['file']:t for t in table('Vugg-Halite-inputs.csv')})
    for name,url in {**h.FILES,**b.FILES}.items():
        t=registered[name]
        assert digest(name)==t['sha256'] and url==t.get('source',t.get('input_or_query'))
    doc=PdfReader('west30/abuk.pdf')
    assert 'MOTASEM ABUKHALAF' in Path('west30/psthesis.html').read_text('utf8').upper().replace('%20',' ')
    flat=' '.join(doc.pages[60].extract_text().split())
    assert all(str(k)+' quarries' in flat for k in [62,26,9])
    # The overlap pairs are checked as coloured regions, not independent pits.
    im=doc.pages[36].images[0].image.convert('RGB')
    for r in h.read('marks')[:40]:
        x,y=int(r['x']),int(r['y'])
        assert sum(g>red+25 for red,g,blue in im.crop((x-3,y-3,x+4,y+4)).getdata())>=22
    assert json.loads(Path('west30/q3.json').read_bytes())['error']['code']==499
    entries=json.loads(Path('west30/scene17.json').read_bytes())['features']
    assert {h.FILES[f'west30/{s}.tif'] for s in ('febN','febY','octN','octY')}<={e['assets']['red']['href'] for e in entries}
    assert [{k:str(v) for k,v in r.items()} for r in h.sites()]==table('Vugg-Hebron-quarries.csv')
    source=b.DATA.read_text(encoding='utf8').split('*/',1)[1].strip().splitlines()
    assert list(csv.reader(source[1:],delimiter='\t'))==json.loads((ROOT/'Vugg-Halite-study.json').read_bytes())['core']
    assert json.loads(Path('west30/chemref.json').read_bytes())['message']['DOI']==b.DOI.split('doi.org/')[1]
    print('Checked Hebron and halite file hashes, overview symbols, catalogue, article DOI and all core cells.')
