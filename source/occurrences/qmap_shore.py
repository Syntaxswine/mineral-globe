"""Cross-check published positions against LINZ topographic islands on ArcGIS."""
from pathlib import Path
import hashlib,json
import shapely as sh
from pyproj import Transformer
from shapely.geometry import Polygon
import numpy as np

ROOT='https://services3.arcgis.com/fp1tibNcN9mbExhG/arcgis/rest/services/NZ_Coastlines_and_Islands_Polygons_Topo_1_50k/FeatureServer/0'
SOURCES={'shore0.json':ROOT+'?f=pjson','shoreids.json':ROOT+'/query?where=1%3D1&returnIdsOnly=true&f=json'}
PAGES=['coast'+str(n)+'.json' for n in range(0,10000,2000)]
for n,key in enumerate(PAGES):
    SOURCES[key]=ROOT+'/query?where=1%3D1&outFields=OBJECTID%2Cname%2Cgrp_name&outSR=3994&returnGeometry=true&geometryPrecision=1&orderByFields=OBJECTID&resultRecordCount=2000&resultOffset='+str(n*2000)+'&f=json'

def compare(rows,changes,table):
    def raw(f):return (Path('lagoon39')/f).read_bytes()
    def read(f):return json.loads(raw(f))
    table('Vugg-QMAP-shore-sources.csv',[dict(file='lagoon39/'+k,url=u,sha256=hashlib.sha256(raw(k)).hexdigest()) for k,u in SOURCES.items()])
    assert 'LINZ' in read('shore0.json')['copyrightText']
    ids=read('shoreids.json')['objectIds']
    polys={}
    for f in PAGES:
        data=read(f)
        assert data['spatialReference']['wkid']==3994
        for r in data['features']:
            rings=r['geometry']['rings']
            land=Polygon(rings[0])
            for ring in rings[1:]:
                land=sh.symmetric_difference(sh.make_valid(land),sh.make_valid(Polygon(ring)))
            a=r['attributes']
            polys[a['OBJECTID']]=(sh.make_valid(land) if not sh.is_valid(land) else land,a['name'] or a['grp_name'] or '')
    assert list(polys)==sorted(ids) and len(polys)==9133
    # Topo50 boundaries describe high water. Use strict point containment.
    nz=[r for r in rows if r[3]=='New Zealand']
    t=Transformer.from_crs(4326,3994,always_xy=True)
    pts=sh.points([t.transform(*r[:2]) for r in nz])
    tree=sh.STRtree(pts)
    inside=[[] for _ in nz]
    for key,(poly,name) in polys.items():
        for j in tree.query(poly,predicate='contains'):inside[j].append(key)
    assert all(len(v)<=1 for v in inside)
    land_tree=sh.STRtree([g for g,n in polys.values()])
    keys=list(polys)
    out=[]
    for j,r in enumerate(nz):
        key=inside[j][0] if inside[j] else keys[land_tree.nearest(pts[j])]
        poly,name=polys[key]
        distance=0
        if not inside[j]:
            epsg=3793 if r[0]<0 else 2193
            local=Transformer.from_crs(3994,epsg,always_xy=True)
            projected=sh.transform(poly,local.transform,interleaved=False)
            distance=round(projected.distance(sh.Point(*local.transform(*pts[j].coords[0]))),2)
        out.append(dict(site=r[7],lon=r[0],lat=r[1],natural_earth=changes.get(r[7],'NZ'),
            topo50='inside' if inside[j] else 'outside',island=name,objectid=key,
            outside_m=distance,role='contains' if inside[j] else 'nearest polygon in EPSG:3994'))
    table('Vugg-QMAP-shore.csv',out)
    return {d['site']:[d['topo50'],d['island'],d['objectid'],d['outside_m']] for d in out}
