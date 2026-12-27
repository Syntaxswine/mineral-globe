"""Replay both Iceland services, lab sheets and the Japanese addition."""
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path

def verify(data,rows,table,manifest,original):
    import namur as g
    d={}
    for stem,keys in [('Namur',g.NAMES),('Nishiyama',g.JAPAN)]:
        for k in keys:
            name='Vugg-'+stem+'-'+k+'.csv'
            assert g.sha((g.ROOT/name).read_bytes())==manifest['audits'][name]
            if stem=='Namur':d[k]=table(name)
    assert list(map(len,d.values()))==[3684,6546,6,15,180,7020,476,9,9,61]
    assert data['namur']==g.compact(d)
    for k,v in data['namur'].items():
        if k!='channels':assert len(v)==len({r['id']for r in v})
    q={r['id']:r for r in d['quarries']}
    assert Counter(r['decision']for r in q.values())=={'Mapped':2948,'Status unknown':291,'Road cut':239,
        'No prior extraction':108,'Owner objection':50,'Position outside':24,'Protection':23,'Conflicting status':1}
    assert {k for k in rows if k.startswith('VGN-')}=={r['site']for r in q.values()if r['site']}
    assert sum(r['oid']!=r['FASTNR']for r in q.values())==239
    assert q['Q22918']['FRAGANGUR']=='Óopnuð' and not q['Q22918']['site']
    placed=[r for r in q.values()if r['site']]
    assert len({r['municipal']for r in placed})==56 and sum(not r['material']for r in placed)==516
    assert Counter(r['status']for r in placed)=={'Extraction ended':2155,'Reported in use':657,'Material exhausted':136}
    for r in placed:
        assert r['site']=='VGN-'+r['FASTNR'] and r['coast_uuid']and r['municipality_uuid'] and float(r['residual_mm'])<4
        assert rows[r['site']][:5]==[float(r['lon']),float(r['lat']),r['name'],'Iceland',r['material']]
    h=d['holes']
    assert Counter(r['review']for r in h)=={'Within 1 km':3883,'Over 1 km':109,'Repeated 200000 pair':611,'No join':1943}
    assert sum(r['decision']=='Mapped'for r in h)==3244
    assert len({r['IDNAMA']for r in h if not r['parent']})==168
    assert {r['parent']for r in h if r['parent']}=={k for k,r in q.items()if r['linked']=='1'}
    for r in h:
        k='Q'+r['IDNAMA']
        assert r['parent']==(k if k in q else '')
        assert bool(r['offset_m'])==(k in q and (float(r['PNT_X']),float(r['PNT_Y']))!=(200000,200000))
    assert all(q[r['parent']]['name']==r['name']for r in d['reports'])
    a={r['id']:r for r in d['spectra']}
    assert [k for k,r in a.items()if r['mismatches']!='0']==['A87','A171','A172','A178']
    assert [k for k,r in a.items()if not r['sigma_row']]==['A19']
    assert [k for k,r in a.items()if not r['limit_row']]==['A19','A137']
    assert a['A141']['sigma_row']=='142' and a['A146']['sigma_row']=='141'
    assert sum(r['scope']=='Fluid'for r in a.values())==169
    c=d['cells']
    assert Counter(r['review']for r in c)=={'':6941,'Detection differs':12,'Factor mismatch':67}
    assert len({r['cell']for r in c})==7020 and sum(bool(r['normalized_ppm'])for r in c)==2190
    assert sum(int(r['positive'])for r in a.values()if r['scope']=='Fluid' and r['mismatches']=='0')==1831
    for i in (171,172):
        lhs=[r for r in c if r['id']=='A'+str(i)]
        rhs=[r for r in c if r['id']=='A'+str(i+1)]
        assert len(lhs)==len(rhs)==39 and a[lhs[0]['id']]['code']!=a[rhs[0]['id']]['code']
        for x,y in zip(lhs,rhs):
            assert x['channel']==y['channel']
            assert abs(Decimal(x['normalized_ppm']or '0')-Decimal(y['replayed_ppm']or '0'))<Decimal('0.000001')
    for r in c:
        v=a[r['id']]
        if r['review']:continue
        if r['normalized_ppm']:
            x=Decimal(r['normalized_ppm'])
            assert abs(x-Decimal(r['pysills_ppm'])*Decimal(v['factor']))<Decimal('0.000001')
        else:assert Decimal(r['pysills_ppm'])==0
    t={r['id']:r for r in d['thermal']}
    assert t['T5-6']['salinity_wt_pct_NaCl_eq']=='0.71' and t['T5-6']['basis']=='Freezing'
    assert sum(r['review']=='Raman omitted'for r in t.values())==7
    assert [t[k]['Th_C']for k in ('T3-258','T4-37')]==['323','328']
    assert d['populations'][3]['units']=='wt% FeCl₂ eq'
    assert {v['accession']for v in d['archive']if v['year']=='1957'}=={'305670','122104'}
    assert 'ASI-995'not in rows
    nh=data['namur']['jreadings']
    assert len(nh)==8 and round(sum(float(v['salinity_wt_pct_NaCl_eq'])for v in nh if v['population']=='IIa')/3,6)==1.366667
    if not original:return
    import nishiyama
    from kalba import stringify
    for k,v in nishiyama.build().items():assert stringify(v)==table('Vugg-Nishiyama-'+k+'.csv')
    for r in d['sources']:
        p=Path(r['path'])
        assert p.stat().st_size==int(r['bytes'])and g.sha(p.read_bytes())==r['sha256'],p
    assert g.read('sib.pdf')==Path('tsukumi64/tpu.pdf').read_bytes()
    assert d==g.datasets()
