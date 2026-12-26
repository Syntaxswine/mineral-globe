"""Reconcile the published Slovenia register, papers and polygon tests."""
from collections import Counter
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest,original):
    import sava_studies as M
    import sava as S
    d=data['sava']
    t={}
    for k in M.NAMES:
        name='Vugg-Sava-'+k+'.csv'
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        t[k]=table(name)
        if k not in ('sites','areas','documents','sources'):assert d[k]==t[k],k
    sites={r['site']:r for r in t['sites']}
    assert len(d['sites'])==len(sites)==4767
    shown={r['site']for r in d['sites']if r['action']=='map'}
    assert shown=={k for k in rows if k[:4] in ('SIQ-','SIR-','SIM-','SIC-')}
    assert sum(int(r['mapped'])for r in t['districts'])==len(shown)
    assert len(t['overlaps'])==287 and sum(v['site']in shown and v['right']in shown for v in t['overlaps'])==28
    assert len(t['sources'])==4951 and len(t['documents'])==13338
    assert len(t['districts'])==212 and len(t['areas'])==469
    assert len({r['site']for r in t['bulletin']})==147 and len(t['bulletin'])==155
    assert Counter(r['position_check']for r in sites.values())=={'inside':4702,'different municipality':54,'zero grid':7,'outside municipal union':4}
    assert sum(bool(r['shared'])for r in sites.values())==27
    for v in d['sites']:
        k=v['site']
        r=sites[k]
        assert r['action']==v['action'] and v['url']==r['url']
        if r['action']=='map':
            assert r['position_check']=='inside' and not r['shared']
            assert rows[k][:5]==[float(r['lon']),float(r['lat']),r['name'],'Slovenia',r['product']],k
            assert rows[k][8]==r['working'] and data['regional'][k]['url']==r['url']
            assert v['world']==data['pointChanges'].get(k,'SI')
        else:
            assert k not in rows
            if r['position_check']=='zero grid':assert 'lon' not in v and 'lat' not in v
    assert len(t['facilities'])==49 and {r['facility']:r['site']for r in t['facilities']if r['site']}==S.PLACEMENTS
    assert len(t['plans'])==18 and d['test']['delta']==260.405
    assert len(t['thermometry'])==64 and len(t['fluids'])==17 and len(t['concentrates'])==5
    assert len(t['growth'])==25 and sum(r['kind']=='order'for r in t['growth'])==24
    assert Counter((r['id'][0],r['result'])for r in t['ratios'])=={
        ('R','reproduced'):43,('R','rounding compatible'):8,('I','reproduced'):3,('I','rounding compatible'):3,('I','unresolved'):4}
    assert t['fluids'][1]['Q']=='9.66' and t['fluids'][13]['host']=='Galena' and t['concentrates'][3]['Br']=='BDL'
    assert sum(bool(r[k])for r in t['fluids'][:14] for k in M.IONS)==121
    assert all(not r['sha256'] and r['publisher']for r in t['fluids'][14:])
    if original:
        raw,pp=S.assemble()
        new=M.datasets(raw,pp)
        for k,v in new.items():assert M.clean(v)==t[k],k
        assert M.public(t,pp,data['pointChanges'])==d
    print('Sava ·',len(shown),'references ·',len(t['sources']),'sources · chemistry, history and location screens agree')
