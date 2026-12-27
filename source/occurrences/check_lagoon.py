"""Validate the public evidence, then reread the local survey packets on --sources."""
from pathlib import Path
from hashlib import sha256
from collections import Counter

BASE=Path(__file__).resolve().parents[2]


def verify(data,rows,table,manifest,original):
    def match(file,items):
        assert table(file)==[{k:'' if v is None else str(v) for k,v in t.items()} for t in items],file

    for file in ["Vugg-Matapu-controls.csv","Vugg-Matapu-zones.csv","Vugg-Matapu-headlands.csv","Vugg-Matapu-events.csv","Vugg-QMAP-resources.csv","Vugg-QMAP-neighbours.csv","Vugg-QMAP-shore-sources.csv","Vugg-QMAP-shore.csv","Vugg-Hauraki-fluids.csv","Vugg-Hauraki-growth.csv"]:
        assert sha256((BASE/file).read_bytes()).hexdigest()==manifest['audits'][file]
    n,m=data['nz'],data['matapu']
    assert {k for k,r in rows.items() if r[3]=='Wallis and Futuna'}=={'WFM-853'}
    assert rows['WFM-853'][:2]==[-178.156061,-14.248]
    assert rows['WFM-853'][4]=='Basalt' and 'WFM-853' not in data['pointChanges']
    for key,field in [('events','events'),('headlands','names'),('controls','ties'),('zones','zones')]:
        match('Vugg-Matapu-'+key+'.csv',m[field])
    assert len(m['ties'])==12 and len(m['events'])==10
    assert [r['metres'] for r in m['names']]==[198,7485]
    assert [(r['lower_m2'],r['upper_m2']) for r in m['zones']]==[(2479,2528),(1558,2117)]
    assert m['stats']==dict(rms=4.15,maximum=9.17,max_omit=10.83)
    assert m['events'][3]['date']=='2021-05-19' and m['events'][6]['pdf_page']==15
    assert len(n['study']['chem'])==25 and len(n['study']['events'])==5
    match('Vugg-Hauraki-fluids.csv',n['study']['chem'])
    match('Vugg-Hauraki-growth.csv',n['study']['events'])
    assert [t['value'] for t in n['study']['chem'][:7]]==['~260–10,200','~9,700–13,700','0.3–988','3.33–418','up to 231','below detection','below detection']
    assert [t['value'] for t in n['study']['chem'] if t['kind']=='Salinity']==['<3.9','<1.7','<1.7','~4.0','3.2–4.2','<1.2']
    raw=table('Vugg-QMAP-resources.csv')
    assert len(raw)==len({t['featureid'] for t in raw})==1857
    active={t['site']:t for t in raw if t['site']}
    assert set(active)=={k for k in rows if k.startswith('NZQ-')}
    assert Counter(t['typeclass'] for t in active.values())=={'pit':385,'mine':241,'quarry':441,'dredge':47,'dredge/pit':3}
    assert {t['site'] for t in raw if t['typename']=='mineral locality'}=={''}
    assert sum(t['typename']=='mineral locality' for t in raw)==44
    assert len(n['hidden'])==13 and sum(n['excluded'].values())==740 and n['max_gap']<.001
    for k,t in active.items():
        v=data['regional'][k]
        assert v['url']==t['url'] and t['commodity']==v['raw']
        assert v['qmap'][:4]==[t['featureid'],t['source'],t['gname'],t['gmapsym']]
        assert t['epsg']==('3793' if k=='NZQ-C3' else '2193')
        assert float(t['check_m'])<.001 and t['posacc_m']=='500'
        assert rows[k][:2]==[float(t['longitude']),float(t['latitude'])]
        assert ', '.join(filter(None,rows[k][4:6]))==t['search']
    assert rows['NZQ-C3'][0]<0 and rows['NZQ-C3'][4]=='Limestone'
    assert len(n['shore'])==7146
    coast=table('Vugg-QMAP-shore.csv')
    assert {t['site']:[t['topo50'],t['island'],int(t['objectid']),float(t['outside_m'])] for t in coast}==n['shore']
    assert sum(k in data['pointChanges'] for k in active)==97
    assert sum(n['shore'][k][0]=='outside' for k in active)==14
    assert n['shore']['NZQ-M1549'][3]==7318.26 and active['NZQ-M1549']['typename']=='former dredge'
    match('Vugg-QMAP-neighbours.csv',n['near'])
    assert len(n['near'])==898 and sum(p['comparison']=='another inventory' for p in n['near'])==877
    assert [p['metres'] for p in n['near'] if p['site']=='NZQ-M1777' and p['candidate']=='COM01350.00']==[89.1]
    if original:
        from pyproj import Geod
        import qmap,matapu,hauraki,qmap_shore
        links={}
        new=qmap.register(lambda *args,**kw:None,links,match)
        assert all(n[k]==v for k,v in new.items())
        assert m==matapu.register(lambda *args,**kw:None,links,match)
        assert n['study']==hauraki.read(match)
        sources={r['file']:r for r in table('Vugg-regional-sources.csv')}
        for key,url in links.items():
            r=sources[key]
            assert r['input_or_query']==url and sha256(Path(key).read_bytes()).hexdigest()==r['sha256']
        assert n['shore']==qmap_shore.compare(list(rows.values()),data['pointChanges'],match)
        # Independently screen all pairs by latitude ordering. One degree at
        # these latitudes exceeds 110 km. 0.01 degree is a conservative bound.
        geo=Geod(ellps='WGS84')
        nz=sorted((r[1],r[0],k) for k,r in rows.items() if r[3]=='New Zealand')
        distances={}
        for i,(lat,lon,k) in enumerate(nz):
            for y,x,other in nz[i+1:]:
                if y-lat>.01:break
                if k not in active and other not in active:continue
                d=geo.inv(lon,lat,x,y)[2]
                if d<=500:distances[frozenset((k,other))]=round(d,2)
        assert distances=={frozenset((p['site'],p['candidate'])):p['metres'] for p in n['near']}
    print('Futuna order chain, 1,857 GNS records, 7,146 shore tests, 898 proximity pairs and 25 Hauraki fields checked.')
