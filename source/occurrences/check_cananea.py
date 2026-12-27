"""Verify membership, chart references, sample conflicts and original layer receipts."""
from pathlib import Path
from collections import Counter,defaultdict
import json

def verify(data,rows,table,manifest,original):
    import cananea as c
    d={}
    for k in c.NAMES:
        name='Vugg-Cananea-'+k+'.csv'
        assert c.sha((Path('../..')/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
        key='file'if k=='sources'else 'id'
        assert len(d[k])==len({t[key]for t in d[k]})
    assert data['cananea']==c.compact(d)
    assert list(map(len,d.values()))==[7085,133,568,557,29,8,16,16,11,203]
    p=d['survey'];e=d['entries']
    current={r['site']for r in p+e if r['site']}
    assert current=={k for k in rows if k.startswith(('XMI-','XBA-','XSA-','XDR-'))}
    assert Counter(v[:3]for v in current)=={'XMI':1112,'XBA':5047,'XSA':171,'XDR':41}
    assert Counter(r['decision']for r in p)=={'Mapped':6330,'Waste only':593,'Natural salt occurrence':162}
    assert all(r['admin']=='Interior'for r in p)
    assert Counter(r['world']for r in p+e if r['world'])=={'US':2,'GT':2,'unassigned':11}
    assert sum(bool(v['pages'])for v in e)==125
    assert Counter(r['decision']for r in e)=={'Mapped':41,'Shared directory point':2,'No independent spatial support':65,
      'No extraction activity listed':6,'Check municipality':19}
    by_id={t['id']:t for t in p+e+d['deposits']}
    for t in p+e:
        if t['id'][0]=='S':
            assert bool(t['site'])==(t['spec']=='Artificial')
        if not t['site']:continue
        r=rows[t['site']]
        assert r[:4]==[float(t['lon']),float(t['lat']),t['name'],'Mexico'],t['id']
        assert [r[4],r[5]]==[t['material'].partition(', ')[i]for i in (0,2)]
        if t['id'][0]=='D':
            assert t['declared']==t['detail']and t['admin']=='Interior'
            assert any(term in t['activity'].casefold() for term in ('extracción', 'explotación'))
            assert t['footprint'] or t['maus'] or t['same_name']and float(t['same_m'])<=1000 and t['mun']==by_id[t['same_name']]['mun']
    assert by_id['D21']['lon']==by_id['D22']['lon']and not by_id['D21']['site']and not by_id['D22']['site']
    assert by_id['D24']['same_name']=='M326470319'and not by_id['D24']['site']
    assert len(set(t['key']for t in d['deposits']))==550
    assert sum(t['admin']=='Same code'for t in d['deposits'])==549
    assert Counter(t['screen']for t in d['land'])=={'First position':95,'Had position':80,'Open':271,
        'Other lead':1,'Waste reference':30,'Tailings reference':80}
    # The public global point overlay independently indexed the entire EPSG:6933 catalogue.
    hits=defaultdict(list)
    for t in table('Vugg-footprint-points.csv'):hits[t['footprint']].append(t['record'])
    for t in d['land']:
        expected=t['before'].split()+[by_id[k]['site']for k in t['added'].split()]
        assert sorted(hits[t['id']])==sorted(expected)
        markers=json.loads(t['points'])
        for k in ('added','waste','deposits','other'):
            for i in t[k].split():assert i in markers and t['id']in by_id[i]['footprint'].split()
    assert by_id['J57']['key']=='10SON01'and by_id['J57']['footprint']=='TW-3516'
    assert by_id['D16']['footprint']==by_id['M379618']['footprint']=='TW-3511'
    tests=d['samples']
    assert len({t['sample']for t in tests})==28 and tests[18]['sample']==tests[19]['sample']
    assert set(range(1,31))-{int(t['seq'])for t in tests}=={14,17}
    assert all(t['footprint']==(''if t['profile'].startswith('SN')else 'TW-3516')for t in tests)
    assert {t['id']for t in d['fit']if float(t['offset_m'])>150}=={'PC01','PB02','PC02','PD02'}
    assert sum(int(t['n']or 0)for t in d['fluids'])==346
    assert sum(bool(t['n'])for t in d['fluids'])==12
    assert all(not t['salinity_wt_NaCl_eq']for t in d['fluids'][12:])
    assert [r['sample']for r in d['gas']if r['gas_column']=='5']==['M-1','C-5']
    assert [r['reading']for r in d['gas']if r['gas_column']=='5']==['H2 in text','Unresolved']
    assert [r['sample']for r in d['gas']if r['gas_column']=='3']==['5A','6A']
    gas=defaultdict(float)
    for r in d['gas']:gas[r['sample']]+=float(r['relative_mol_pct'])
    assert len(gas)==7 and all(abs(x-100)<1e-7 for x in gas.values())
    if not original:return
    for t in d['sources']:
        raw=c.b(t['file'])
        assert len(raw)==int(t['bytes'])and c.sha(raw)==t['sha256']
    assert len(c.members())==519
    assert len(c.municipalities()[0])==2478
    assert d==c.datasets()
