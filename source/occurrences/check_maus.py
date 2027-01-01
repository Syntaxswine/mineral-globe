"""Audit the Maus survey, its joins, national controls and study registers.

Membership is independently reconstructed with a polygon index in the native
grid. Comparisons use a second index and intersect the opposite way around.
"""
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import shapely as sh
from pyproj import Transformer
import maus as m,pilares as p
import footprints as tw

def verify(data,rows,table,manifest,original):
    def load(key):
        name='Vugg-'+key+'.csv'
        assert m.sha((Path('../..')/name).read_bytes())==manifest['audits'][name]
        return table(name)
    d={key:load('Pilares-'+key) for key in p.NAMES}
    assert data['pilares']==p.compact(d)
    assert list(map(len,d.values()))==[192,10,7,15,7,4,16]
    identities={t['facility']:t['site'] for t in d['identity']}
    assert identities==m.PLACE
    assert sum(bool(t['inclusion_C'])for t in d['veins'])==9
    assert d['veins'][0]['inclusion_C']=='480–>500'
    assert Counter(t['form']for t in d['samples']if t['quantity']=='Element')=={'Value':145,'Dash':16,'With ±':7,'Range':2}
    assert len(set(t['id']for t in d['samples']))==192
    assert sum(int(t['n'])for t in d['thermal'])==153
    assert d['thermal'][0]['sample']==d['thermal'][1]['sample']
    assert sum(int(t['n_Th'])for t in d['urals'])==148 and sum(int(t['n_sal'])for t in d['urals'])==145
    assert [(r['tang'],r['maus'])for r in d['plan']]==[
        ('TW-3514','MV-32235'),('','MV-32235'),('TW-3514','MV-32235'),('TW-3514','MV-32235'),
        ('TW-3516','MV-11436'),('TW-3511','MV-44417'),('','')]
    assert all(r['same_50m']=='8' for r in d['plan'])
    areas=load('Maus-areas')
    controls=load('Maus-original')
    matches=load('Maus-points')
    pairs=load('Maus-overlap')
    counts=load('Maus-coverage')
    assert len(data['maus'])==manifest['maus_areas']==44927
    assert len(matches)==manifest['maus_pairs']==28649 and len({r['record']for r in matches})==28424
    assert len(areas)==44929 and len(controls)==145 and len(pairs)==36639 and len(counts)==251
    assert not any(key.startswith('MV-')for key in rows)
    assert {int(x['fid'])for x in areas if not x['positions']}=={44005,44649}
    ids=defaultdict(list)
    for x in matches:
        key=x['record']
        assert key in rows
        ids[x['footprint']].append([key,int(x['position'])])
    related=m.relations(pairs)
    by_code=defaultdict(Counter)
    for fid,x,y,unit,area,hits,sketch,cross in data['maus']:
        r=areas[fid-1]
        assert r['id']=='MV-'+str(fid) and [float(r['lon']),float(r['lat'])]==[x,y]
        assert r['map_unit']==unit and abs(area-float(r['area_km2'])*1e6)<.00501
        assert bool(sketch)==(r['sketch']=='yes') and hits==ids[r['id']] and len(hits)==int(r['positions'])
        assert (cross is None)==(fid==44079)
        assert (cross or [])==related[fid]
        if cross is not None:
            assert len(cross)==int(r['tang_overlaps']) and sum(a[3]for a in cross)==int(r['both_half'])
        open_area=not hits and cross==[]
        by_code[unit].update(dict(mapped=1,positions=len(hits),empty=int(not hits),intersects=int(bool(cross)),
            mutual=int(any(a[3]for a in cross or [])),not_tested=int(cross is None),
            no_overlap=int(cross==[]),open=int(open_area),open_km2=float(r['area_km2'])if open_area else 0))
    assert set(by_code)<={t['code']for t in counts}
    for t in counts:
        for key,value in t.items():
            if key not in ('code','name'):assert abs(float(value)-by_code[t['code']][key])<.000001
    totals=sum(by_code.values(),Counter())
    assert (totals['empty'],totals['open'],totals['mutual'])==(35876,19906,15199)
    assert ['XDR-D20',1] in ids['MV-31505'] and ['XMI-M380220',1] in ids['MV-31505']
    assert ['XDR-D111',1] not in ids['MV-31420'] and ['XMI-M326222692',1]in ids['MV-31420']
    if not original:return
    for t in d['sources']:
        b=p.raw(t['file'])
        assert len(b)==int(t['bytes'])and m.sha(b)==t['sha256']
    assert d==p.datasets() and controls==p.stringify(m.country_check())
    poly,ok,iso,names,area=m.shapes()
    for t,a,tag in zip(areas,area,iso,strict=True):
        assert t['iso3']==tag and float(t['area_km2'])==a
    assert sh.contains_xy(poly[ok],*[np.array([v[n]for v in data['maus']])for n in (1,2)]).all()
    pts=tw.positions(data['rows'],data['extra'])
    xx,yy=sh.STRtree(poly[ok]).query(sh.points([v[2:]for v in pts]),predicate='within')
    active=np.flatnonzero(ok)
    assert len(xx)==len(matches)
    assert {(active[j]+1,*pts[i])for i,j in zip(xx,yy)}=={
        (int(t['footprint'][3:]),t['record'],int(t['position']),float(t['longitude']),float(t['latitude']))for t in matches}
    reverse(poly,ok,pairs)
    print(f'Verified 44,929 Maus IDs, {len(matches):,} position links, 36,639 positive areas and all Pilares inputs.')

def reverse(poly,ok,pairs):
    cv=Transformer.from_crs(4326,6933,always_xy=True)
    selected=np.flatnonzero(ok & (np.arange(len(poly))!=44078))
    mv=sh.transform(poly[selected],cv.transform,interleaved=False)
    old,_,area=tw.geometry()
    t=np.flatnonzero(sh.is_valid(old)&(area>=100))
    a,b=sh.STRtree(mv).query(old[t])
    remaining={(int(u['maus'][3:]),int(u['tang'][3:])):u for u in pairs}
    assert len(remaining)==len(pairs)
    for start in range(0,len(a),512):
        take=slice(start,start+512)
        v=sh.area(sh.intersection(old[t[a[take]]],mv[b[take]]))
        for i,j,size in zip(a[take],b[take],v):
            if size<=0:continue
            row=remaining.pop((selected[j]+1,t[i]+1))
            assert np.isclose(float(row['m2']),size,rtol=1e-10,atol=.00001)
            assert int(row['both_half'])==(size*2>=max(area[t[i]],mv[j].area))
            assert abs(float(row['maus_fraction'])-size/mv[j].area)<1e-8
            assert abs(float(row['tang_fraction'])-size/area[t[i]])<1e-8
    assert not remaining
