"""Public and source checks for former workings, the paired grid test and Bt23C."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def verify(data,rows,table,manifest,original):
    def read(key):
        name='Vugg-'+key+'.csv'
        assert sha256((ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        return table(name)

    def strings(items):
        return [{k:'' if v is None else str(v) for k,v in t.items()} for t in items]

    study=data['former']
    assert read('Czech-former')==strings(study['cards'])
    assert read('Czech-followup')==strings(study['audit'])
    offsets=read('Czech-offsets')
    assert len(offsets)==len({d['drawing'] for d in offsets})==2245
    assert max(float(r['hausdorff_m']) for r in offsets)==15.241
    diff=read('Czech-grid')
    assert Counter(d['change'] for d in diff)=={'both':988,'native only':48,'web only':74}
    assert {(r['site'],r['district']):r['native_m2'] for r in diff if r['native_m2']}=={
        (r['site'],r['district']):r['overlap_m2'] for r in table('Vugg-Czech-intersections.csv') if r['district']}
    assert len(study['audit'])==451
    districts={a['district']:a for a in study['audit']}
    leads={k:d for k,d in districts.items() if d['review'].startswith('54')}
    assert len(districts)==195 and len(leads)==54
    assert sum(not a['registers'] for a in leads.values())==13
    assert sum('U' in a['registers'] for a in leads.values())==30
    assert sum(bool(a['linked_refs']) for a in leads.values())==25
    assert sum(bool(a['native_B']) for a in leads.values())==5
    assert max(a['district_pct'] for a in study['audit'] if a['district'] in leads and
               a['native_B'] and a['deposit'].startswith('B'))<1
    cards=study['cards']
    assert len(cards)==20 and sum(t['inside_district'] for t in cards)==16
    assert {k for k in rows if k.startswith('CZU-')}=={d['site'] for d in cards}
    for d in cards:
        k=d['site']
        assert rows[k][:4]==[d['longitude'],d['latitude'],d['area'],'Czech Republic']
        assert rows[k][4:6]==[d['commodity'].partition(', ')[i] for i in (0,2)]
        assert d['district'] in leads and d['site'] in leads[d['district']]['linked_refs']
        assert data['regional'][k]['czOld']==k[4:]
    shaft=next(x for x in data['czech']['dd'] if x[0]==5944)
    assert rows['CZU-5213600'][:2]==shaft[1:3] and shaft[12]=='GF P132716'
    assert 'CZU-3004001' not in rows
    w=study['wet']
    assert w==dict(area=653958.23,first=340516.95,second=153725.98,common=46.46,union=494196.47)
    assert round(w['union']/w['area']*100,1)==75.6
    assert read('Bytiz-archive')==strings(study['archive'])
    assert [t['number'] for t in study['archive']]==[2,4,5,47,*range(341,354),404]
    b=study['bt']
    for key,items in [('table3',b['thermal'][:45]),('table4',b['thermal'][45:]),('table5',b['stable']),
                      ('table6',b['bulk']),('Raman',b['gas']),('growth',b['growth'])]:
        assert read('Bytiz-'+key)==strings(items)
    assert len(b['thermal'])==67 and sum(int(t['n']) for t in b['thermal'])==561
    assert len({t['inclusion'] for t in b['bulk']})==15 and len(b['stable'])==5
    for t in b['bulk']:
        candidates=[r for r in b['thermal'] if r['type']=='C' and r['trail']==t['trail']]
        assert len(candidates)==1 and t['candidate_rows']==str(candidates[0]['row'])
        assert abs(sum(float(t['X_'+k]) for k in ('CO2','CH4','N2','H2O'))-1)<.00021
    assert [v['Th_carbonic'] for v in b['bulk'] if v['trail']=='3']==['28.8 (V)','28.5 (V)']
    assert b['thermal'][8]['Th_carbonic']=='28.5–29.1 (V)'
    assert len(b['gas'])==7
    assert [[t[k] for k in ('CO2','N2','CH4')] for t in b['gas'] if t['reported_n']==1]==[
        ['99','0','1'],['11','68','21'],['31','11','58']]
    assert len(b['growth'])==14 and sum(t['locality']=='Bt23C' for t in b['growth'])==11
    if original:
        import bytiz,czech_grid
        from xml.etree import ElementTree as ET
        def match(file,items):
            assert table(file)==strings(items),file
        links={}
        fresh=bytiz.register(lambda *a,**kw:None,links,match)
        assert study==fresh
        sources={x['file']:x for x in table('Vugg-regional-sources.csv')}
        for key,url in links.items():
            assert sources[key]['input_or_query']==url
            assert sha256(Path(key).read_bytes()).hexdigest()==sources[key]['sha256']
        # Re-read the ordered body cells independently of the importer headers.
        blocks=ET.parse('survey38/bt38.xml').findall('.//table-wrap')
        for n in (3,4,5,6):
            body=blocks[n-1].findall('.//tbody/tr')
            records=table(f'Vugg-Bytiz-table{n}.csv')
            assert len(body)==len(records)
            for tr,rec in zip(body,records):
                assert [' '.join(''.join(v.itertext()).split()) for v in tr]==list(rec.values())[:len(tr)]
        # Directly recheck strict DD containment without projecting any geometry.
        import shapely as sh
        obs=[r for r in table('Vugg-Czech-observations.csv') if not r['withheld']]
        pts=sh.points([[float(r['geom_x']),float(r['geom_y'])] for r in obs])
        tree=sh.STRtree(pts)
        raw=czech_grid.drawings()
        for n,z in data['czech']['deposits'].items():
            g=sh.union_all([raw[t[0]][1] for t in z['drawings']])
            assert sorted(int(obs[i]['id_dd']) for i in tree.query(g,predicate='contains'))==sorted(z['dd'])
    print('Reconciled 195 districts, 20 former references, 561 measurements, 15 bulk models and 14 growth observations.')
