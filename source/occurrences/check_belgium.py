"""Cross-check Belgian survey, mine, Yearbook, archive and inclusion evidence."""
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
import json

def verify(data,rows,table,manifest,original):
    import belgium as g
    d={}
    for k in g.NAMES:
        name='Vugg-Belgium-'+k+'.csv'
        assert g.sha((g.ROOT/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
    assert list(map(len,d.values()))==[155,309,197,123,5393,1550,40,64,57,10,8,278,58]
    assert data['belgium']==g.compact(d)
    for k,v in d.items():
        if k not in ('communes','sources'):assert len(v)==len({r['id']for r in v})
    q={r['id']:r for r in d['wallonia']+d['flanders']}
    assert {k for k in rows if k.startswith(('BEW-','BEF-'))}=={r['site']for r in q.values()}
    for r in q.values():
        assert r['site']=='BE'+r['id'][0]+'-'+r['id'][1:] and float(r['boundary_m'])>0
        assert rows[r['site']][:5]==[float(r['lon']),float(r['lat']),r['name'],'Belgium',r['material']],r['id']
    assert [q[i]['boundary_m']for i in ('W6','F48','F55')]==['416.922','170.847','268.388']
    for r in d['shapes']:
        a,b=json.loads(r['rings_dm'])
        assert r['id']in q and b and bool(a)==bool(q[r['id']].get('oid20'))
        for ring in a+b:
            assert len(ring)>=8 and not len(ring)%2
            assert sum(ring[2::2])==sum(ring[3::2])==0
    surveys={r['id']:r for r in d['surveys']}
    assert max(float(v['boundary_check_m'])for v in surveys.values())<.25
    assert Counter(r['change']for r in d['wallonia'])=={'Changed outline':102,'Same outline':52,'First in 2022':1}
    for r in d['wallonia']:
        for year in ('20','22'):
            if r['oid'+year]:
                s=surveys['S20'+year+'-'+r['oid'+year]]
                assert (s['poty'],s['name'],s['area_m2'])==(r['poty'],r['name'],r['area'+year+'_m2'])
                if r['oid20']:
                    delta=Decimal(s['area_m2'])-Decimal(r['shared_m2'])-Decimal(r['removed_m2'if year=='20'else 'added_m2'])
                    assert abs(delta)<=Decimal('.001')
        assert [c['municipal']for c in d['communes']if c['id']==r['id']and c['contains_reference']=='1']==[r['municipal']]
    h=d['history']
    assert Counter(r['quality']for r in h)=={'Valid':5045,'Missing':195,'Invalid':153}
    assert sum(not r['label']for r in h)==549
    named=defaultdict(set)
    for r in h:
        if r['label']:
            assert q[r['parent']]['label']==r['label']
            named[r['number']].add(r['label'])
    assert sum(len(v)>1 for v in named.values())==280
    assert len(set(r['code']for r in d['flanders']))==120
    for r in d['flanders']:
        candidates=[t for t in h if t['parent']==r['id']and t['decision']in ('Eligible','Selected')]
        assert len(candidates)==int(r['eligible'])
        assert [t['id']for t in candidates if t['decision']=='Selected']==[r['test']]
        assert r['year']==max(t['year']for t in candidates)
    assert sum(r['year']=='2025'for r in d['flanders'])==115
    assert Counter(r['review']for r in d['permits'])=={'General register':1087,'Fields agree':440,
        'Absent from general':13,'Fields differ':9,'Repeated number':1}
    for r in d['permits']:
        if r['parent']:assert q[r['parent']]['label']==r['label']
    listed=defaultdict(list)
    for r in table('Vugg-Yearbook.csv'):
        if r['country']=='Belgium':listed[r['facility']].append(r)
    assert len(listed)==40 and sum(map(len,listed.values()))==41
    assert sum(bool(r['site'])for r in d['yearbook'])==17
    for r in d['yearbook']:
        assert r['candidate']in q or not r['candidate']
        assert {v['site']for v in listed[r['id']]}=={r['site']}
        if r['site']:
            assert r['source'] and r['site']==q[r['candidate']]['site']
        if r['offset_m']:assert bool(r['site'])==(Decimal(r['offset_m'])==0)
    assert sum(int(r['trials'])for r in d['raman'])==101
    assert Counter(r['detected_sum']for r in d['raman'])=={'1.0':42,'':21,'0.994':1}
    for r in d['raman']:
        cells=[Decimal(r[k])for k in ('Z_N2','Z_CO2','Z_CH4')if r[k]!='nd']
        assert sum(cells)==Decimal(r['detected_sum']or '0')
    assert Counter(r['printed_sum']for r in d['fluids'])=={'100.0':47,'':6,'100.1':2,'99.8':1,'99.9':1}
    for r in d['fluids']:
        if r['kind']=='C':
            assert not r['printed_sum'] and r['Th_species']=='N2'
        else:
            assert sum(Decimal(v)for k,v in r.items()if k.startswith('X_')and v)==Decimal(r['printed_sum'])
    assert len({r['passage_sha256']for r in d['archive']if r.get('duplicate')})==6
    if not original:return
    for r in d['sources']:
        p=Path(r['path'])
        assert p.stat().st_size==int(r['bytes'])and g.sha(p.read_bytes())==r['sha256'],p
    assert d==g.datasets()
