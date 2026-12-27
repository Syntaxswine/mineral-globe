"""Independent land evidence from Maus et al. (2022), PANGAEA.942325 v2.

The adapted spatial tables and MV payload are licensed CC BY-SA 4.0.
No polygon implies an operating mine, ownership or an occurrence.
"""
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path
import csv, hashlib
import numpy as np
import pyogrio
import shapely as sh
from pyproj import Transformer
import footprints as tw

D=Path("portal70")
DOI="https://doi.org/10.1594/PANGAEA.942325"
LICENSE="https://creativecommons.org/licenses/by-sa/4.0/"
PLACE={'MEX0055':'XDR-D16','MEX0057':'XDR-D111','MEX0176':'XDR-D20'}
def sha(b):return hashlib.sha256(b).hexdigest()

@lru_cache(None)
def shapes():
    meta,fids,raw,(iso,country,area)=pyogrio.raw.read(D/'world.gpkg',return_fids=True)
    assert list(meta['fields'])==['ISO3_CODE','COUNTRY_NAME','AREA'] and meta['crs']=='EPSG:4326'
    assert np.array_equal(fids,np.arange(1,44930)) and np.all(area>0)
    p=sh.from_wkb(raw)
    assert np.all(sh.get_type_id(p)==3)
    ok=sh.is_valid(p)
    assert list(fids[~ok])==[44005,44649]
    return p,ok,iso,country,area

@lru_cache(None)
def lookup():
    poly,ok,*_=shapes()
    return sh.STRtree(poly[ok]),np.flatnonzero(ok)+1

def land(x,y):
    tree,ids=lookup()
    return ' '.join('MV-'+str(i) for i in sorted(ids[tree.query(sh.Point(x,y),predicate='within')]))

def country_check():
    _,ok,iso,names,area=shapes()
    with (D/'country.csv').open(encoding='utf-8-sig') as f:
        groups=list(csv.DictReader(f))
    assert len(groups)==len(set(iso))==145
    for r in groups:
        mask=iso==r['ISO3_CODE']
        assert set(names[mask])=={r['COUNTRY_NAME']}
        assert int(mask.sum())==int(r['N_FEATURES'])
        assert abs(area[mask].sum()-float(r['AREA']))<1e-6
        yield dict(r,held=int((mask&~ok).sum()))

def crosswalk():
    # Only for comparison, project the original vertices into Tang & Werner's grid.
    source,valid,*_=shapes()
    ids=np.flatnonzero(valid)
    cv=Transformer.from_crs(4326,6933,always_xy=True)
    mv=sh.transform(source[ids],cv.transform,interleaved=False)
    valid_grid=sh.is_valid(mv)
    assert list(ids[~valid_grid]+1)==[44079]
    # Native containment remains available for 44079. No planar comparison or repair.
    ids,mv=ids[valid_grid],mv[valid_grid]
    raw,_,m2=tw.geometry()
    allow=sh.is_valid(raw)&(m2>=100)
    tid=np.flatnonzero(allow)
    other=raw[allow]
    # Compute positive intersection areas, including small slivers. No buffering or snapping.
    a,b=sh.STRtree(other).query(mv)
    print('Envelope candidates',len(a),flush=True)
    order=np.lexsort((b,a))
    a,b=a[order],b[order]
    area=np.zeros(len(a))
    for start in range(0,len(a),1024):
        chunk=slice(start,start+1024)
        area[chunk]=sh.area(sh.intersection(mv[a[chunk]],other[b[chunk]]))
        if start%10240==0:print('Overlay',start,flush=True)
    ma=sh.area(mv)
    out=[]
    for k in np.flatnonzero(area>0):
        i,j=a[k],b[k]
        one,two=ma[i],m2[tid[j]]
        overlap=area[k]
        assert overlap<=min(one,two)+.01
        out.append(dict(maus='MV-'+str(ids[i]+1),tang='TW-'+str(tid[j]+1),
                        m2=format(overlap,'.12g'),maus_fraction=format(overlap/one,'.10g'),
                        tang_fraction=format(overlap/two,'.10g'),both_half=int(overlap*2>=max(one,two))))
    return out

def relations(overlaps):
    pairs=defaultdict(list)
    for r in overlaps:
        # Parts per ten thousand are for display only. The half-area test uses full numbers.
        pairs[int(r['maus'][3:])].append([int(r['tang'][3:]),
             round(float(r['maus_fraction'])*10000),round(float(r['tang_fraction'])*10000),int(r['both_half'])])
    return pairs

def build(rows,extra,world,table):
    raw,ok,iso,names,area=shapes()
    selected=np.flatnonzero(ok)
    mv=raw[ok]
    # Keep the native geographic rings, including multipart exclusions and holes, for membership.
    xy=sh.get_coordinates(sh.point_on_surface(mv))
    rounded=np.round(xy,7)
    assert np.all(sh.contains_xy(mv,*rounded.T))
    codes=tw.units(rounded,world)
    pts=tw.positions(rows,extra)
    hits=defaultdict(list)
    aa,bb=sh.STRtree(sh.points([r[2:] for r in pts])).query(mv,predicate='contains')
    for a,b in zip(aa,bb):hits[selected[a]].append(pts[b])
    print('MV position tests',len(pts),len(aa),len(hits),flush=True)
    # Preserve the original outline if it cannot be represented with a single simple sketch.
    cv=Transformer.from_crs(4326,6933,always_xy=True)
    subset=selected[(sh.get_num_interior_rings(mv)==0)&(selected!=44078)]
    plane=sh.transform(raw[subset],cv.transform,interleaved=False)
    sketches=tw.sketches(plane,np.column_stack(cv.transform(*rounded[np.searchsorted(selected,subset)].T)))
    art={subset[j]:s for j,s in sketches.items()}
    cross=crosswalk()
    pairs=relations(cross)
    table('Vugg-Maus-overlap.csv',cross)
    table('Vugg-Maus-original.csv',list(country_check()))
    checked,positions,payload=[],[],[]
    count=defaultdict(Counter)
    for k,p in enumerate(raw):
        ident='MV-'+str(k+1)
        r=dict(id=ident,fid=k+1,country=names[k],iso3=iso[k],area_km2=area[k],decision='',map_unit='',
               lon='',lat='',positions='',tang_overlaps='',both_half='',sketch='')
        checked.append(r)
        if not ok[k]:
            r['decision']=sh.is_valid_reason(p)
            continue
        i=np.searchsorted(selected,k)
        x,y=rounded[i]
        code=codes[i]
        members=sorted(hits.get(k,()))
        adj=pairs[k+1]
        test=k!=44078
        mutual=any(u[3] for u in adj)
        r.update(decision='Mapped' if test else 'Native only',map_unit=code,lon=x,lat=y,
                 positions=len(members),tang_overlaps=len(adj) if test else '',both_half=sum(u[3]for u in adj)if test else '',
                 sketch='yes'if k in art else 'no')
        payload.append([int(k+1),float(x),float(y),code,round(area[k]*1e6,2),
                        [[key,n]for key,n,_,_ in members],art.get(k,''),adj if test else None])
        for rid,n,lon,lat in members:
            positions.append(dict(footprint=ident,record=rid,position=n,longitude=lon,latitude=lat))
        count[code].update(dict(mapped=1,empty=int(not members),positions=len(members),
               intersects=int(bool(adj)),mutual=int(mutual),not_tested=int(not test),
               no_overlap=int(test and not adj),open=int(not members and test and not adj),
               open_km2=area[k]if not members and test and not adj else 0))
    table('Vugg-Maus-areas.csv',checked)
    table('Vugg-Maus-points.csv',positions)
    fields='mapped positions empty intersects mutual not_tested no_overlap open'.split()
    summary=[]
    for unit in [*world,dict(code='',name='No single mapped unit')]:
        code=unit['code']
        c=count[code]
        summary.append(dict(code=code,name=unit['name'],**{k:c[k]for k in fields},open_km2=round(c['open_km2'],6)))
    table('Vugg-Maus-coverage.csv',summary)
    print('MV totals',sum(count.values(),Counter()),'sketches',len(art),'ids',len(set(t['record']for t in positions)))
    return payload
