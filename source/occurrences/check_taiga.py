"""Reconcile the nine conflict cases, source ordinals and shared analytical cells."""
from collections import Counter

def verify(data,rows,table,manifest,original):
    import taiga as f,taiga_studies as m
    t={}
    for k in m.NAMES:
        file='Vugg-Taiga-'+k+'.csv'
        assert f.sha((f.ROOT/file).read_bytes())==manifest['audits'][file]
        t[k]=table(file)
    assert m.public(t)==data['taiga']
    projects={r['project'] for r in data['forge']['projects']if r['decision']=='Competing positions'}
    assert len(projects)==len(t['cases'])==9 and projects=={x['project']for x in t['cases']}
    assert not any('GCO-'+k[1:] in rows for k in projects)
    events={r['ordinal']:r for r in data['forge']['events'] if r['layer']=='GCMT'and r['project']in projects}
    assert set(events)=={r['ordinal']for r in t['aliases']+t['sites']}|{'2953'}
    assert events['2953']['status']=='proposed'
    assert all(events['2953'][k]==events['930'][k] for k in ('lon','lat','project','owner'))
    assert {r['site']for r in t['sites']}=={k for k in rows if k.startswith('GCO-')and k.count('-')==2}
    assert Counter(r['iso']for r in t['sites'])=={'CN':4,'RU':2}
    links={r['record']:r['footprint']for r in table('Vugg-footprint-points.csv')if r['record'].startswith('GCO-')and r['record'].count('-')==2}
    assert len(links)==5 and len(set(links.values()))==4 and links['GCO-0173-533']==links['GCO-0173-810']
    assert 'GCO-1188-2575' not in links
    for r in t['sites']:
        k=r['site']
        e=events[r['ordinal']]
        assert rows[k][:2]==[float(e['lon']),float(e['lat'])]
        assert data['regional'][k]['project']==r['project']==e['project']
        assert rows[k][3]==r['country']==e['country'] and r['owner']==e['owner']
    a=t['aliases']
    assert len(a)==len({r['mine_id']for r in a})==12 and sum(float(r['distance_m'])==0 for r in a)==10
    assert {r['mine_id']for r in a if not r['site']}=={'4407355'}
    for r in a:
        if r['site']:assert rows[r['site']][:2]==[float(r['msha_lon']),float(r['msha_lat'])]
    assert len(t['hits'])==2306 and len(t['permits'])==2034
    assert {r['record']for r in t['hits']}=={r['record']for r in t['permits']}
    assert len(t['sources'])==133 and len({r['file']for r in t['hits']})==121
    assert sum('вольфрам'in r['terms']for r in t['permits'])==4
    assert Counter(x['country'] for x in t['local'])=={'China':13,'Russia':13}
    local={r['id']:r for r in t['local']}
    assert len(local['RU-2301']['cadastral'].split(' | '))==4 and not local['RU-2303']['feature']
    assert all(v['commodity']=='Coal'for v in t['local']if v['country']=='Russia')
    assert len(t['evidence'])==22 and len(t['growth'])==9
    v=t['fluids']
    assert len(v)==14 and sum(int(i) for r in v for i in r['n'].split(' + '))==148
    assert v[-1]['n']=='7 + 11' and v[-1]['Th_C']=='135-250'
    assert v[6]['Tm_minus_C']=='3,5-3,8 (6,4-5,5)' and v[3]['printed']=='пв'
    assert sum(x['salinity_wt_pct_NaCl_eq']!='nd'for x in v)==7
    if original:
        assert m.strings(f.sites())==t['sites']
        rebuilt=m.datasets(t['sites'])
        for k in m.NAMES:assert t[k]==rebuilt[k],k
    print('Verified nine competing IDs, six references, 2,034 environmental entries and 14 fluorite result blocks.')
