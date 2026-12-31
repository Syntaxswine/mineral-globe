"""Reconcile each edition independently of the shared catalog IDs."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib

def verify(data,rows,table,manifest,original):
    d={}
    for k in 'americas lines africa earlier links fluids growth archive populations sources'.split():
        fname='Vugg-Kafubu-'+k+'.csv'
        assert hashlib.sha256((Path(__file__).resolve().parents[2]/fname).read_bytes()).hexdigest()==manifest['audits'][fname]
        d[k]=table(fname)
    assert [len(v)for v in d.values()]==[596,1557,880,504,1205,18,11,8,28,23]
    assert data['kafubu']=={k:[{c:v for c,v in r.items() if v and c!='page_text_sha256'}
        for r in rr if k!='lines'or r['key']]for k,rr in d.items()if k!='sources'}
    places={r['key']:r for r in d['americas']}
    assert len(places)==596 and {k for k in rows if k.startswith('LMF-')}=={k for k,r in places.items()if r['site']}
    assert Counter(r['hold']for r in places.values())=={'':578,'Plant name without an identified excavation':7,
        'Construction or development':5,'Land or country conflict':4,'Different positions over 5 km apart':2}
    assert len({r['code']for r in places.values()if r['site']})==23
    products=defaultdict(list)
    for r in d['lines']:
        assert bool(r['key'])==(r['FACTYPE']in ('M','MP','B'))
        if r['key']:products[r['key']].append(r)
    assert products.keys()==places.keys() and sum(map(len,products.values()))==779
    for key,g in products.items():
        a=places[key]
        assert a['ids'].split(' | ')==[r['ROWID']for r in g]
        assert {r['FACID']for r in g}=={a['facility']}
        assert {r['COMMODITY']for r in g}==set(a['product'].split(' | '))
        if a['hold']:continue
        assert a['site']==key and a['ref_row']==g[0]['ROWID'] and float(a['span_m'])<=5000
        assert rows[key][:4]==[float(g[0]['DDLONG']),float(g[0]['DDLAT']),a['name'],a['country']]
        assert data['regional'][key]['locator']=='MINFAC_LAC.csv · ROWID '+a['ids']
    assert places['LMF-CL226R659']['product']=='Copper' and places['LMF-CL226R757']['product']=='Salt'
    assert all(not places[k]['site']for k in ['LMF-CL181','LMF-PE39'])
    af={r['ref']:r for r in d['africa']}
    assert len(af)==880 and {k for k in rows if k.startswith('AFR-')}=={k for k,r in af.items()if r['site']}
    assert sum(bool(r['site'])for r in af.values())==878
    old=d['earlier']
    assert Counter(r['offset']for r in old)=={'':395,'Within 25 km':49,'Over 25 km':41,'Near +1° longitude':19}
    assert Counter(r['comparison']for r in old)=={'Within 1 arcsecond':228,'Decimal only':182,'Missing decimal pair':82,
        'Incomplete DMS':5,'Conflict':4,'Within 0.00501°':3}
    for r in old:
        if r['offset']:
            t=af[r['candidate']]
            assert abs(float(r['lon_decimal'])-float(t['lon'])-float(r['delta_lon']))<1e-6
            assert abs(float(r['lat_decimal'])-float(t['lat'])-float(r['delta_lat']))<1e-6
        if r['offset']=='Near +1° longitude':
            assert r['comparison']=='Decimal only' and abs(float(r['delta_lon'])-1)<=.06 and abs(float(r['delta_lat']))<=.06
    assert Counter(r['decision']for r in d['links'])=={'Operation reference':107,'Prior placement':83,
        'Pipe study':3,'No name candidate':736,'Multiple candidates':67,'Review only':206,'Manual comparison':3}
    assert [r['site']for r in d['links']if r['facility']=='CPV0002'and r['decision']=='Prior placement']==['CVS-2']
    import tarn
    assert {r['facility']:r['site'] for r in d['links'] if r['facility'] in tarn.PLACE and r['decision']=='Prior placement'}==tarn.PLACE
    import rutile
    assert {r['facility']:r['site'] for r in d['links'] if r['facility'] in rutile.PLACE and r['decision']=='Prior placement'}==rutile.PLACE
    import wit
    assert {r['facility']:r['site'] for r in d['links'] if r['facility'] in wit.PLACE and r['decision']=='Prior placement'}==wit.PLACE
    from tanzania_sites import PLACE
    assert {r['facility']:r['site'] for r in d['links'] if r['facility']in PLACE and r['decision']=='Prior placement'}==PLACE
    yb={r['entry']:r for r in table('Vugg-Yearbook.csv')}
    selected=[r for r in d['links']if r['decision']=='Operation reference']
    assert len({r['code']for r in selected})==25 and sum(len(r['articles'].split(' | '))for r in selected)==168
    assert Counter(af[r['site']]['accuracy']for r in selected)=={'Approximate':93,'Exact':14}
    for r in selected:
        k=r['site']
        assert k==r['candidates']==af[k]['site'] and r['same_operator']=='1' and k in rows
        assert r['common_commodity']or (r['facility'],k)==('ZMB0055','AFR-ZMB018')
        for e in r['articles'].split(' | '):
            assert yb[e]['site']==k and yb[e]['facility']==r['facility']
    sources={r['file']:r for r in d['sources']}
    for group in ['fluids','growth','archive']:
        for r in d[group]:
            assert r['source'].split('#')[0]==sources[r['file']]['url'].split('#')[0]
            assert bool(r['page_text_sha256'])==(r['file']not in ('spectrum.pdf','buk.html'))
    spectra={r['id']:r for r in d['fluids']}
    assert [r['id']for r in d['fluids']if r['phase']=='Host']==['R1','R12','R13']
    assert sum(bool(r['shift_cm_1'])for r in d['fluids'])==14
    assert [spectra[k]['shift_cm_1']for k in ['R2','R5','R10']]==['1284, 1388','1281, 1382','1281, 1384']
    assert 'Pit 18 remains unresolved' in d['archive'][1]['note']
    pop={r['id']:r for r in d['populations']}
    assert len(pop)==28 and all(float(r['low'])<=float(r['high'])for r in pop.values())
    assert [(r['low'],r['high'])for r in pop.values()if r['unit']=='wt% NaCl equivalent']==[
        ('0','1'),('5','8'),('15','17'),('23','25'),('34','35')]
    assert pop['A4']['sample']==pop['A5']['sample']=='KA-7'
    assert pop['E1P']['sample']==pop['E1T']['sample']=='MA3a, ME3, ME5' and pop['E1T']['host']=='Quartz'
    if original:
        import kafubu as ka,kafubu_studies as ks
        def strings(rr):return [{k:str(v)for k,v in r.items()}for r in rr]
        a,b=ka.atlas()
        assert strings(a)==d['americas'] and strings(b)==d['lines']
        assert {k:strings(v)for k,v in ks.datasets().items()}==d
    print('Checked 596 Latin American and Caribbean groups, 504 archival rows, 1,205 African comparisons and Kafubu observations.')
