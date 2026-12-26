"""Replay Slovak register positions, document joins and printed tables."""
from collections import Counter
import csv,json,hashlib
def verify(data,rows,table,manifest,original):
    import tatry as a,tatry_studies as m
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    t={}
    for k in m.NAMES:
        name='Vugg-Tatry-'+k+'.csv'
        assert hashlib.sha256((a.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        t[k]=table(name)
    assert data['tatry']==m.public(t,data['pointChanges'])
    mapped={r['site']for r in t['names']+t['permits']if r['action']=='map'}
    assert len(mapped)==135 and mapped=={k for k in rows if k.startswith(('SKP-','SKG-'))}
    assert len(t['names'])==89 and len(t['permits'])==76 and len(t['parcels'])==355
    for r in t['permits']:
        parts=[v for v in t['parcels']if v['site']==r['site']]
        if r['action']=='map':
            assert all(v['check']=='inside' for v in parts)
            assert r['reference']==max(parts,key=lambda v:float(v['area']))['ref']
        else:assert not r['lon']and not r['lat']and r['reason']
    assert Counter(r['book']for r in t['registers'])=={'CHLÚ':544,'DP':381,'LNN':195}
    assert len(t['facilities'])==60 and {r['facility']:r['site']for r in t['facilities']if r['site']}==a.PLACEMENTS
    assert len(t['output'])==1206 and len(t['editions'])==597
    assert Counter(v for r in t['editions']for k,v in r.items()if k.startswith('year_'))=={'same':1512,'neither numeric':865,'year unclear':9,'one numeric':2}
    assert Counter(r['unit']for r in t['output']for n in json.loads(r['numeric'])if n)=={'ct':10,'kt':3792}
    assert [r['reported']for r in t['output']if r['site'] and r['edition']=='2025']==['["7,000","0,220","0,210","0,114","0,012"]']
    assert [r['id']for r in t['growth']if r['status']=='order disputed']==['SK91-5']
    assert len(t['thermal'])==123 and len(t['leaches'])==34
    assert Counter(r['state']for r in t['analytes'])=={'numeric':371,'below detection':73,'dash':42}
    assert [r['sample']for r in t['leaches']if abs(float(r['gas_minus_100']))>.02]==['Bi-11/89a']
    assert all(not r['host']for r in t['analytes']if r['table']=='7')
    assert [r['sample']for r in t['labels']if r['comparison']=='group differs']==['Bi-14/89']
    assert [(r['parcel'],r['contains_name'],r['boundary_m']) for r in t['ladislav']]==[('959/56','True','0.35'),('959/98','False','157.69'),('1004/2','False','23.2')]
    assert any(r['facility']=='SVK0026' and r['gazetteer']=='SKG-75295|SKG-103017' and not r['site'] for r in t['facilities'])
    if original:
        assert list(m.pages())==m.j('grids')
        fresh=m.datasets({k:m.strings(v)for k,v in a.assemble(refresh=True).items()})
        for k in t:assert t[k]==fresh[k],k
    print('Slovakia · 135 map references, 1206 production rows, 486 chemical fields and 9 growth notes.')
