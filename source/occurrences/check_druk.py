"""Reconcile Bhutan, the Bukuka catalogue and the comparative fluid populations."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
def verify(data,rows,table,manifest,original):
    d=data['druk']
    assert len(d)==len([n for n in manifest['audits']if n.startswith('Vugg-Druk-')])==16
    def stripped(items):
        return [{k:str(v)for k,v in a.items()if not k.endswith('sha256')}for a in items]
    def eq(name,items):
        assert table(name)==[{k:str(v)for k,v in a.items()}for a in items],name
    for k,v in d.items():
        file='Vugg-Druk-'+k+'.csv'
        assert sha256((ROOT/file).read_bytes()).hexdigest()==manifest['audits'][file]
        assert stripped(table(file))==stripped(v),k
    sites={v['site']:v for v in d['centres']if v['action']=='map'}
    keys={k for k in rows if k.startswith(('BTM-','BTQ-'))}
    assert len(keys)==len(sites)==95 and keys==sites.keys()
    assert Counter(r['record'][:3]for r in d['centres'])=={'BTM':29,'BTQ':67}
    assert [(v['record'],v['site'])for v in d['centres']if v['site']!=v['record']]==[('BTQ-6','BTM-5')]
    assert sum(not r['material']for r in sites.values())==4
    for k,v in sites.items():
        assert rows[k][:5]==[float(v['lon']),float(v['lat']),v['name'],'Bhutan',v['material']],k
        assert data['regional'][k]['url']==v['url'] and rows[k][8]==v['kind']
    assert {r['site']for r in d['map']if r['world']=='IN'}=={'BTM-17','BTQ-3','BTQ-16','BTQ-19'}
    assert Counter(r['result']for r in d['map'])=={'same':60,'spelling':19,'different district':16}
    assert all(r['boundary_m']>0 and data['pointChanges'].get(r['site'],'BT')==r['world'] for r in d['map'])
    assert [(r['first'],r['second'],r['metres'])for r in d['pairs']if r['match']=='same label']==[('BTQ-63','BTQ-64',1137.1)]
    leases={v['id']:v for v in d['leases']}
    assert Counter(k[0]for k in leases)=={'B':81,'C':38}
    assert sum('invalid' in v['review']for v in leases.values())==7
    assert sum('not started'in v['review']for v in leases.values())==4
    assert Counter(r['basis']for r in d['annex'])=={'deposit':48,'FMFS mineable reserve':44}
    assert len(d['links'])==55 and len({v['lease']for v in d['links']})==51
    for v in d['links']:
        assert v['lease_name']==leases[v['lease']]['name'] and v['centre_name']==sites[v['candidate']]['name']
    assert len(d['profiles'])==6 and len(d['facilities'])==17
    assert {v['facility']:v['site']for v in d['facilities']if v['site']}=={'BTN0012':'BTM-28','BTN0020':'BTQ-30','BTN0021':'BTM-2'}
    def tonnes(s):return Decimal(str(s).replace(',',''))
    outputs={v['id']:v for v in d['output']}
    assert len(outputs)==39 and len(d['chart'])==19
    assert all(v['site'] in sites for v in outputs.values()if v['site'])
    for b in d['balances']:
        chart=[v for v in d['chart']if v['material']==b['material']]
        assert sum(v['figure_MT']for v in chart)==tonnes(b['actual_MT'])
        assert abs(sum(v['figure_target_MT']or 0 for v in chart)-tonnes(b['target_to_2022_MT']))<1
        for v in chart:
            if v['compare']:
                p=outputs[v['compare']]
                assert p['year']==v['year'] and p['quantity']==v['operator_MT'] and p['scope']=='total'
                assert tonnes(v['figure_MT'])-tonnes(p['quantity'])==tonnes(v['figure_minus_operator_MT'])
    dol={v['year']:v for v in d['chart']if v['material']=='Dolomite'}
    assert round(sum(tonnes(dol[y]['operator_MT'])for y in [2020,2021]))==dol[2021]['figure_MT']
    assert sum(tonnes(v['figure_minus_operator_MT'])for v in dol.values())==Decimal('307314.52')
    assert len(d['archive'])==14 and len(d['growth'])==6
    assert Counter(v['classification']for v in d['fluids'])=={'reconstruction':3,'population summary':11}
    assert [v['id']for v in d['fluids']if v['salinity_wt_pct_NaCl']not in ('-','N/A')]==['H03','H04','H10']
    if original:
        import druk,druk_studies
        snapshot=table('Vugg-Druk-sources.csv')
        assert len(snapshot)==len({r['file']for r in snapshot})==48
        for r in snapshot:
            assert druk.url(r['file'])==r['url'] and druk.sha(r['file'])==r['sha256']
        def capture(k,src,x,y,country,area,name,status,material,secondary,method,url,raw,**other):
            assert rows[k][:10]==[x,y,name,country,material,secondary,status,k,method,area]
            assert data['regional'][k]['locator']==other['locator']
        druk.register(capture,{},eq)
        assert druk_studies.build(data['pointChanges'],eq)==d
        # Second coordinate check from service Web Mercator, independent of pyproj.
        from math import atan,exp,degrees
        for key,v in sites.items():
            x,y=[float(v['mercator_'+k])/6378137 for k in 'xy']
            assert abs(degrees(x)-rows[key][0])<1e-7
            assert abs(2*degrees(atan(exp(y)))-90-rows[key][1])<1e-7
    print('Bhutan · 96 survey rows, 119 leases, 17 yearbook decisions, 39 quantities. Bukuka archive and 14 fluid populations checked.')
