"""Recheck satellite geometry against original public positions, never against simplified art."""
import base64
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import sys


def verify(data,rows,table,manifest):
    for f in ('footprints','footprint-coverage','footprint-points','footprint-sources','footprint-studies','Bukuka-lakes','Batu-Hijau'):
        name='Vugg-'+f+'.csv'
        assert hashlib.sha256((Path(__file__).resolve().parents[2]/name).read_bytes()).hexdigest()==manifest['audits'][name]
    audit=table('Vugg-footprints.csv')
    matches=table('Vugg-footprint-points.csv')
    counts=table('Vugg-footprint-coverage.csv')
    raw=table('Vugg-footprint-studies.csv')
    assert len(audit)==74548 and len(matches)==manifest['footprint_pairs']==20872
    assert len(data['foot'])==manifest['footprints']==73913
    assert len(counts)==251 and len(raw)==17
    assert not any(k.startswith('TW-') for k in rows)
    assert len({r['record'] for r in matches})==20585
    positions=defaultdict(list)
    for r in data['rows']:positions[r[7]].append(r[:2])
    for i,x,y in data['extra']:positions[data['rows'][i][7]].append([x,y])
    pairs=defaultdict(list)
    for r in matches:
        k,n=r['record'],int(r['position'])
        assert n>=1 and positions[k][n-1]==[float(r['longitude']),float(r['latitude'])]
        pairs[r['footprint']].append([k,n])
    assert len(pairs)==8578 and sum(int(r['position'])>1 for r in matches)==198
    assert pairs['TW-36484']==[['COM00104.00',1],['SWA-IDN209',1]]
    assert Counter(r['record'].split('-')[0] for r in matches if r['record'].startswith(('DIA-','RFD-','KDM-')))=={'DIA':9,'RFD':15}
    assert pairs['TW-49653']==[['FJP-1',1]]
    assert pairs['TW-42503']==[['COM01195.00',1]]
    agg=defaultdict(Counter)
    seen={}
    sketches=0
    for f in data['foot']:
        i,x,y,code,area,links,outline=f
        r=audit[i-1]
        assert (r['id'],r['decision'],r['map_unit'])==('TW-'+str(i),'mapped',code)
        assert [x,y,area]==[float(r['longitude']),float(r['latitude']),round(float(r['area_m2']),2)]
        assert len(links)==int(r['interior_positions']) and links==pairs.get(r['id'],[])
        assert bool(outline)==(r['sketch']=='yes')
        if outline:
            b=base64.b64decode(outline,validate=True)
            assert len(b)%2==0 and 8<=len(b)<=360
            sketches+=1
        agg[code].update(polygons=1,no_points=int(not links),positions=len(links))
        seen[i]=f
    assert sketches==73732 and len(seen)==73913 and len(agg)==136
    assert seen[57521][3]=='GW' and seen[17386][3]=='SB'
    assert seen[57521][5]==[['GW-F',1]] and seen[17386][5]==[['IPP-SLB002',1]]
    assert all(int(r['objectid'])==i and (i in seen)==(r['decision']=='mapped') for i,r in enumerate(audit,1))
    assert sum('intersection' in r['decision'] for r in audit)==627
    assert sum(r['decision']=='under 100 m²' for r in audit)==8
    assert {r['code'] for r in counts}=={r['code'] for r in data['world']}|{''}
    for r in counts:
        for name in ['polygons','no_points','positions']:assert int(r[name])==agg[r['code']][name]
    from pyproj import Geod
    assert round(Geod(ellps='WGS84').inv(*rows['SB-1'][:2],*rows['IPP-SLB002'][:2])[2],2)==2749.88
    assert rows['SB-1'][3:6]==['Solomon Islands','Gold','Silver']
    assert [r['commodity'] for r in table('Vugg-Yearbook.csv') if r['site']=='SB-1']==['Gold','Silver']
    for key,file in [('footnotes','footprint-studies'),('batu','Batu-Hijau'),('lakes','Bukuka-lakes')]:
        assert [{k:str(v) for k,v in d.items()} for d in data[key]]==table('Vugg-'+file+'.csv')
    assert [v['wt_pct_NaCl_eq_max'] for v in data['batu']]==[49,10,48,10]
    assert [x['printed'] for x in data['lakes'] if x['field']=='Fe']==['75900','350,0']
    assert len(data['lakes'])==48 and sum(x['reading']=='not determined' for x in data['lakes'])==2
    if '--sources' in sys.argv:
        verify_raw(rows,positions,seen,audit,table,data)
    print(f'Checked {len(audit):,} land decisions, {len(matches):,} interior links, 251 comparison rows, Gold Ridge and separate water sources.')


def verify_raw(rows,positions,seen,audit,table,data):
    import numpy as np
    import pyogrio
    import shapely as sh
    from pyproj import Transformer
    import footprint_cases, footprints
    assert [{k:str(v) for k,v in d.items()} for d in footprints.sources()]==table('Vugg-footprint-sources.csv')
    assert footprint_cases.context()==data['footnotes'] and footprint_cases.batu()==data['batu']
    assert footprint_cases.lakes()==data['lakes']
    meta,fids,wkb,(ids,labels,_,areas)=pyogrio.raw.read('tmp/footprints.shp',return_fids=True)
    geo=sh.from_wkb(wkb)
    assert np.array_equal(ids,fids+1) and list(ids)==list(range(1,74549))
    geom=sh.is_valid(geo)
    assert np.array_equal(ids[geom&(areas>=100)],list(seen))
    for j,r in enumerate(audit):
        assert labels[j]==r['original_name'] and areas[j]==float(r['area_m2'])
        if not geom[j]:assert sh.is_valid_reason(geo[j]).split('[')[0]==r['decision'].split('[')[0]
    keys=[(key,i,x,y) for key,ps in positions.items() for i,(x,y) in enumerate(ps,1)]
    togrid=Transformer.from_crs(4326,6933,always_xy=True)
    allpts=sh.points(*togrid.transform(*np.array([r[2:] for r in keys]).T))
    selected=geo[np.array(list(seen))-1]
    coords=np.array([f[1:3] for f in seen.values()])
    assert sh.contains_xy(selected,*togrid.transform(*coords.T)).all()
    assert footprints.units(coords,data['world'])==[f[3] for f in seen.values()]
    # Reverse the tree and query order to cross-check every positive and negative.
    pt,polygon=sh.STRtree(selected).query(allpts,predicate='within')
    numbers=list(seen)
    assert sorted((numbers[j],*keys[i][:2]) for i,j in zip(pt,polygon))==sorted(
        (i,k,n) for i,f in seen.items() for k,n in f[5])
    utm=Transformer.from_crs(6933,32757,always_xy=True)
    shape=sh.transform(geo[17385],utm.transform,interleaved=False)
    plant=sh.Point(624400,8942000)
    assert abs(shape.distance(plant)-493.526)<.01
    assert sh.Point(*Transformer.from_crs(4326,32757,always_xy=True).transform(*rows['SB-1'][:2])).distance(plant)<.01
    assert tuple(round(v) for v in Transformer.from_crs(4326,32628,always_xy=True).transform(*seen[57521][1:3]))==(470372,1380720)
