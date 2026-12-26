"""Recount the Antarctic records, including the unplaced and unpaired evidence."""
import hashlib
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    d=data['polar']
    assert set(d)=={'sites','controls','pending','fluids','growth','bins'}
    for key,items in d.items():
        name='Vugg-Polar-'+key+'.csv'
        assert manifest['audits'][name]==hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        assert table(name)==[{k:str(v) for k,v in r.items()} for r in items]
    sites=d['sites']
    ids={s['site'] for s in sites}
    assert ids=={f'AQP-{i}' for i in range(1,12)}=={k for k in rows if k.startswith('AQP-')}
    assert {s['site'] for s in sites if s['area']=='Casey'}=={'AQP-11'}
    assert len([r for r in rows.values() if r[3]=='Antarctica'])==11
    for s in sites:
        k=s['site']
        assert rows[k][:2]==[s['lon'],s['lat']] and rows[k][3:6]==['Antarctica',s['commodity'],'']
        assert data['regional'][k]['aq']==k
        assert (data['pointChanges'].get(k)=='')==(k=='AQP-11')
    assert sum(bool(r['revised']) for r in sites)==9
    assert [s['code'] for s in sites if s['earlier'] and not s['revised']]==['GR-6']
    assert [sum(v in s['alternatives'] for s in sites) for v in 'ABC']==[10,4,4]
    assert len(d['pending'])==9 and sum(bool(p['sketch']) for p in d['pending'])==1
    assert [sum(p[k] or 0 for p in d['pending']) for k in ('area_m2','volume_m3')]==[288000,252000]
    assert len(d['controls'])==12
    assert {r['sample'] for r in d['fluids']+d['bins']}=={'Ts11011601M'}
    assert [f['n'] for f in d['fluids']]==[7,50,3,5]
    assert [g['sample'] for g in d['growth']]==['Ts11011601M']*4+['Ts11011405A2']
    fields=['primary_garnet','secondary_garnet','secondary_plagioclase','primary_quartz']
    # Independent stack totals from Fig. 3 and range endpoints from p. 134.
    for panel,totals in [('3a',[3,1,2,5,3,4,10,23,14]),('3b',[1,2,3,2,2,2,3,3,10,20,11,4,2])]:
        chart=[b for b in d['bins'] if b['figure']==panel]
        assert [b['n'] for b in chart]==[sum(b[k] for k in fields) for b in chart]==totals
        assert sum(totals)==65
        for k,f in zip(fields,d['fluids']):
            assert sum(b[k] for b in chart)==f['n']
            if panel=='3b':
                ticks=[b['tick_C'] for b in chart if b[k]]
                assert min(ticks)<=f['Th_low_C']<=min(ticks)+2
                assert max(ticks)<=f['Th_high_C']<=max(ticks)+2

def sources(table):
    from shapely.geometry import Point,Polygon
    from pyproj import Transformer
    import subprocess
    import ice_register as ice
    import polar_quarries as aq
    records={r['file']:r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('literature/icefield/')}
    assert len(records)==18
    for name,r in records.items():
        b=Path(name).read_bytes()
        assert len(b)==int(r['bytes']) and hashlib.sha256(b).hexdigest()==r['sha256']
        assert r['input_or_query']==aq.INPUTS[name]
    d=aq.build()
    for k,v in d.items():
        assert table('Vugg-Polar-'+k+'.csv')==[{a:str(b) for a,b in r.items()} for r in v]
    def page(file,num):
        b=subprocess.check_output(['pdftotext','-layout','-f',str(num),'-l',str(num),str(ice.P/file),'-'])
        return ' '.join(b.decode('utf8').split())
    crosswalk=page('mcm21.pdf',8)
    for r in d['sites'][:10]:
        assert r['code']+' '+r['name']+' '+r['material'] in crosswalk
        pts=r['revised'] or r['earlier']
        poly=Polygon([tuple(map(float,p.split(','))) for p in pts.split()])
        assert poly.is_valid and poly.contains(Point(r['x'],r['y']))
        e,n=Transformer.from_crs(4326,32758,always_xy=True).transform(r['lon'],r['lat'])
        assert math.dist((e,n),(r['east'],r['north']))<.60
    assert '1984' in page('casey.pdf',5) and 'Heidemann Bay' in page('davis06.pdf',11)
    assert '-66.282 110.519 -66.281 110.521' in (ice.P/'casey13.html').read_text(encoding='utf8')
    c=d['sites'][-1]
    assert 110.519<c['lon']<110.521 and -66.282<c['lat']<-66.281
    assert 24<math.dist(*[(r['east'],r['north']) for r in d['controls'][7:9]])<26
    report=page('mzsfinal.pdf',63)
    for i,r in enumerate(d['pending'][3:],1):
        assert f"{i} {r['area_m2']:,} {r['volume_m3']:,}" in report
    text=page('aust.pdf',3)
    for s in ('+1.8 to','+12.6 °C','+3.4 to +6.3 °C','+12.5 to +25.2 °C','+11.5 to +16.7 °C'):
        assert s in text
    for scene,row in zip(ice.SCENES,d['controls']):
        ice.check_tiles(scene)
        score,angle,e,n=ice.initial(scene)[0]
        assert (round(score,6),angle,e,n)==(row['score'],1,row['east'],row['north'])
    similarity,i,j=ice.compare_figures()
    assert similarity>.96 and (i,j)==(0,0)
    print('Antarctica · 18 source files, 11 positions, 3 dates and 2 histograms reconciled')
