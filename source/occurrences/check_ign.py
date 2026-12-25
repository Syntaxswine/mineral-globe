"""Reconcile the released activity zones, supporting comparisons and fluid cells."""
from collections import Counter
from pathlib import Path
import sys
import hashlib
import json
import gzip

def strrow(d):
    return {k:str(v) for k,v in d.items()}

def verify(data,rows,table,manifest):
    def read(suffix=''):
        name='Vugg-IGN'+suffix+'.csv'
        assert manifest['audits'][name]==hashlib.sha256((Path(__file__).resolve().parents[2]/name).read_bytes()).hexdigest()
        return table(name)
    sites=read()
    links=read('-links')
    lots=read('-Turbie')
    checks=read('-boundaries')
    assert len(sites)==len({t['cleabs'] for t in sites})==5538
    assert len({t['site'] for t in sites if t['site']})==5507
    ids={t['site'] for t in sites if t['site']}
    assert ids=={k for k in rows if k.startswith('IGN-')}
    assert Counter(t['code'] for t in sites if t['site'])==dict(FR=5334,GP=25,GF=91,RE=24,PM=3,MQ=16,MF=1,YT=13)
    assert Counter(t['nature'] for t in sites if t['site'])=={'Mine':1078,'Carrière':4429}
    assert sum(t['fictif']=='True' for t in sites)==1981
    regions=data['regional']
    docs=data['french']
    assert [strrow(d) for d in docs['boundaries'].values()]==checks
    assert len(checks)==40 and {t['site'] for t in checks}==ids.intersection(data['pointChanges'])
    assert [t['site'] for t in checks if t['map_code']=='MC']==['IGN-73939889']
    assert docs['boundaries']['IGN-73939889']['distance_to_edge_m']==339.9
    assert len(lots)==len(docs['turbie']['lots'])==31
    assert [r['number'] for r in lots if r['held_icpe']=='True' or r['marker']=='True']==['347']
    assert 'ICPE-0006401566' not in rows and docs['turbie']['overlap']==76.6
    assert all(t['inside']=='True' and t['map_code']==data['pointChanges'][t['site']] for t in checks)
    for t in sites:
        k=t['site']
        if not k:continue
        v=regions[k]
        assert rows[k][:5]==[float(t['longitude']),float(t['latitude']),t['display'],v['country'],t['material']]
        assert k=='IGN-'+str(int(t['cleabs'][8:])) and v['url']==t['url']
        assert all(t[field]==('' if val is None else str(val)) for field,val in v['ign'].items())
        if t['fictif']=='True':
            assert not t['extent_m2'] and not v['ignMap']
        else:
            assert float(t['extent_m2'])>0 and v['ignMap']['shape'].startswith('M')
            x,y=v['ignMap']['pin']
            assert 0<x<220 and 0<y<150
    assert len(links)==len(set((t['site'],t['peer']) for t in links))==1755
    assert Counter(t['relation'] for t in links)=={'Inside':1367,'Nearby':378,'Source ID':10}
    assert sum(len(v.get('ignNear',[])) for v in regions.values())==2*len(links)
    for t in links:
        a,b=t['site'],t['peer']
        assert rows[b][2]==t['other_name']
        assert rows[b][:2]==[float(t['longitude']),float(t['latitude'])]
        for i,j in [(a,b),(b,a)]:
            rel=next(x for x in regions[i]['ignNear'] if x[0]==j)
            assert rel[1]==t['relation'] and abs(rel[2]-float(t['distance_m']))<=.501 and rel[3]==(t['inside']=='True')
        if t['relation']=='Source ID':
            assert regions[a]['ign']['source_ids']=='ICPE:'+b.split('-')[1]
        else:assert float(t['distance_m'])<=100
    for label,n in [('Raman',17),('bulk',5),('thermal',10),('studies',29)]:
        assert len(docs[label])==n and [strrow(t) for t in docs[label]]==read('-'+label)
    readings=docs['Raman']
    assert len({t['sample'] for t in readings})==17
    assert [t['sample'] for t in readings if t['thermal_event']=='decrepitation']==['L1-2.2.7','L1-2.2.11']
    assert readings[1]['volatile_CO2']=='99.7' and readings[1]['bulk_CO2']=='4.1'
    assert [t['sample'] for t in docs['bulk'] if not t['rounded_match']]==['L8C-3']
    assert all(t['pair_sum']=='1.00' for t in docs['bulk'])
    assert docs['thermal'][-1]['Th_n']=='2' and docs['thermal'][-1]['Tm_ice_n']=='11'
    if '--sources' in sys.argv:raw_checks(docs,sites,links,lots,checks,table,regions)
    print('Reconciled 5,538 IGN decisions, 1,755 links, 40 boundary checks, 31 parcels and 32 inclusion rows or summaries.')

def raw_checks(docs,sites,links,lots,checks,table,regions):
    import ign, lucette, shapely as sh
    # Second reader: compare the nonempty cells in Poppler text order to
    # the positioned pdfplumber cells, including dashes, censoring and stars.
    fields='sample Tm_CO2_C Tm_ice_C Tm_clathrate_C Th_CO2_C Th_column_C volatile_CO2 volatile_N2 volatile_CH4 bulk_H2O bulk_CO2 bulk_N2 bulk_CH4 bulk_NaCl density_g_cm3'.split()
    lines=[s.split() for s in lucette.text('pochon.pdf',176).splitlines() if s.strip().startswith(('L1-','L8-'))]
    for raw,t in zip(lines,docs['Raman'],strict=True):
        assert raw==[t[k] for k in fields if t[k]]
    assert '0.000557' in lucette.text('bodnar.pdf',97)
    for t in docs['bulk']:
        x=float(t['Tm_ice_C'])
        assert abs(float(t['ice_replay'])+x*(1.78+x*(.0442+.000557*x)))<1e-7
    assert docs['thermal']==lucette.summary() and docs['bulk']==lucette.bulk()
    assert docs['studies']==lucette.studies()
    for t in table('Vugg-regional-sources.csv'):
        if t['file'].startswith('literature/ign/'):
            assert hashlib.sha256(Path(t['file']).read_bytes()).hexdigest()==t['sha256']
    def points(code):
        v=regions[code]
        return sh.Point(v['lon'],v['lat'])
    items={}
    for name in ('sites.json','sites2.json'):
        q=json.loads((ign.BASE/name).read_bytes())
        for i,f in enumerate(q['features'],1):items['literature/ign/'+name,i]=f
    assert json.loads((ign.BASE/'spot.json').read_bytes())['features'][0]==next(f for f in items.values() if f['properties']['cleabs']=='SURFACTI0000000097822497')
    areas={}
    repeats=set()
    for r in sites:
        f=items.pop((r['file'],int(r['feature'])))
        p=f['properties']
        assert p['cleabs']==r['cleabs'] and r['feature_sha256']==ign.canon(f)
        assert p['nature']==r['nature'] and (p['toponyme'] or '')==r['name']
        assert (p['insee_commune'] or '')==r['insee']
        if not r['site']:continue
        k=r['site']
        g=sh.geometry.shape(f['geometry'])
        assert g.contains(points(k))
        a=sh.transform(g,ign.proj(int(r['metric_crs'])),interleaved=False)
        if p['fictif']:
            if abs(a.area-25)>1:repeats.add(k)
            areas[k]=sh.transform(points(k),ign.proj(int(r['metric_crs'])),interleaved=False)
        else:
            assert abs(a.area-float(r['extent_m2']))<=.051
            areas[k]=a
    assert not items and repeats=={'IGN-357616667'}
    for r in links:
        pos=sh.transform(points(r['peer']),ign.proj(2154),interleaved=False)
        assert abs(pos.distance(areas[r['site']])-float(r['distance_m']))<=.0051
    towns={t['properties']['code_insee']:t for t in json.loads((ign.BASE/'communes.json').read_bytes())['features']}
    for r in checks:
        feature=towns[r['code']]
        assert ign.canon(feature)==r['sha256']
        assert sh.geometry.shape(feature['geometry']).contains(points(r['site']))
    data=json.loads(gzip.decompress((ign.BASE/'lots.json.gz').read_bytes()))['features']
    assert {t['number'] for t in lots}=={str(i) for i in ign.SECTION_A}
    parcel=next(t for t in lots if t['number']=='347')
    assert parcel['lot']=='061500000A0347'
    for t in lots:
        feature=data[int(t['feature'])-1]
        assert ign.canon(feature)==t['feature_sha256'] and feature['properties']['id']==t['lot']
        g=sh.geometry.shape(feature['geometry'])
        assert g.contains(points(ign.TURBIE))==(t['number']=='347')
        a=sh.transform(g,ign.proj(2154),interleaved=False)
        assert a.contains(sh.Point(1053500,6304745))==(t['number']=='347')
        assert abs(a.intersection(areas[ign.TURBIE]).area-float(t['inside_ign_m2']))<=.0051
