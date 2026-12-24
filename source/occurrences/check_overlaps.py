"""Recount candidate pairs and trace publication to the two national data services."""
import base64
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile
import zipfile

BASE=Path(__file__).resolve().parent

def verify_public(table,rows,data):
    survey=table('Vugg-CVC-workings.csv')
    stations={s['site_id']:s for s in survey if s['decision']=='mapped' and float(s['distance_m'])<=250}
    groups=data['cvc']['overlaps']
    assert groups.keys()==stations.keys() and len(groups)==235
    output=table('Vugg-Spain-overlaps.csv')
    assert len(output)==274 and len({r['bdmin'] for r in output})==257
    assert Counter(g[0]['review'] for g in groups.values())=={
        'concordant labels':88,'location labels':41,'multiple neighbours':37,
        'material labels':34,'state differs':23,'competing station':12}
    assert sum(r['card_name_test']=='same line name' for r in output)==22
    assert len({r['site_id'] for r in output if r['card_url']})==36
    for a,b in zip(output,[r for g in groups.values() for r in g],strict=True):
        assert {k:'' if v is None else str(v) for k,v in b.items()}==a
        s=stations[a['site_id']]
        assert a['action']=='keep separate' and a['annex_url']==s['url']
        assert (a['nearest']=='1')==(a['bdmin'] in s['nearest_working'].split(' | '))
        assert int(a['candidates'])==len(groups[a['site_id']])
        assert (a['bdmin'] in rows or any(r['site_id']==a['bdmin'] for r in data['spain']))
        assert round(math.hypot(int(a['cvc_e'])-int(a['bdmin_inverse_e']),
                                int(a['cvc_n'])-int(a['bdmin_inverse_n'])),1)==float(a['distance_m'])
    assert {p['bdmin_state'] for p in groups['CVC-1453'] if p['card_url']}=={'Activa continua','Abandonada'}
    atlas=data['cvc']['ayala']
    assert 'ES-0086016' not in rows and 'CVC-1115' in rows
    assert [r['distance_to_water_polygon_m'] for r in atlas['points']]==[138.31,35.97]
    for a,b in zip(table('Vugg-Ayala.csv'),atlas['points'],strict=True):
        assert a=={k:str(v) for k,v in b.items()}
    sources={r['file']:r['sha256'] for r in table('Vugg-regional-sources.csv')}
    for name,img in zip(sorted(k for k in sources if k.startswith('ay70-')),atlas['images'],strict=True):
        assert hashlib.sha256(base64.b64decode(img)).hexdigest()==sources[name]
    pt=table('Vugg-Portugal.csv')
    assert len(pt)==1510 and sum(r['situacao']=='Pedreira' for r in pt)==878
    assert len({r['objectid'] for r in pt})==1510
    features=defaultdict(list)
    for row in pt:
        assert bool(row['site_id'])==(row['situacao']=='Pedreira')
        if row['site_id']:features[row['site_id']].append(row)
    assert len(features)==851 and set(features)=={k for k in rows if k.startswith('PTQ-')}
    for k,g in features.items():
        point,=[r for r in g if r['anchor']]
        assert rows[k][:2]==[float(point['longitude']),float(point['latitude'])]
        v=data['regional'][k]
        assert v['country']=='Portugal' and v['status']=='Quarry licence' and v['url']==point['url']
        assert v['ptShape'] and v['ptArea']>0 and v['raw']==point['rocha']
        assert [p[0] for p in v['ptFeatures']]==[int(r['objectid']) for r in g]
        assert all(r['n_cadastro'].strip()==k[4:] and r['nome'].strip()==v['name'] for r in g)
    print('Checked all 274 comparisons, historical tiles, two water offsets and 851 Portuguese registrations.')

def verify_sources(table):
    import numpy as np
    import pyproj
    import pyogrio
    import shapely as sh
    from xml.etree import ElementTree
    def read(name):
        return json.loads((BASE/name).read_bytes())['features']
    native=read('pt-areas.json')
    by_id={g['properties']['objectid']:g for g in read('pt-wgs.geojson')}
    ll=pyproj.Transformer.from_crs(4326,3763,always_xy=True)
    for r,f in zip(table('Vugg-Portugal.csv'),native,strict=True):
        oid=int(r['objectid'])
        same=by_id.pop(oid)
        assert f['attributes']==same['properties']
        assert all(r[k]==('' if v is None else str(v)) for k,v in f['attributes'].items())
        if r['site_id']:
            # Esri rings have opposite winding for shells and holes.
            area=abs(sum(sh.Polygon(ring).area*(1 if sh.LinearRing(ring).is_ccw else -1)
                         for ring in f['geometry']['rings']))/10000
            assert abs(area-float(r['native_area_ha']))<1e-6
        if r['anchor']:
            point=sh.Point(float(r['longitude']),float(r['latitude']))
            assert sh.from_geojson(json.dumps(same['geometry'])).contains(point)
            assert math.dist(ll.transform(point.x,point.y),(float(r['easting']),float(r['northing'])))<.01
    assert not by_id
    # Independently enumerate the full radius with squared integer distances.
    raw=[r for name in ('Vugg-workings.csv','Vugg-workings-review.csv') for r in table(name) if r['source']=='ES']
    ids=np.array([r['site_id'] for r in raw])
    points=np.array([(a['X'],a['Y']) for a in (json.loads(r['source_fields_json']) for r in raw)])
    with tempfile.TemporaryDirectory(dir='.') as temp,zipfile.ZipFile(BASE/'penr2009.zip') as arc:
        path=Path(temp,'PENR2009.gsb').absolute()
        path.write_bytes(arc.read(path.name))
        datum=pyproj.Transformer.from_pipeline('+proj=hgridshift +grids=./'+path.relative_to(Path.cwd()).as_posix())
        grid=pyproj.Transformer.from_crs(4230,23030,always_xy=True)
        xy=np.array(grid.transform(*datum.transform(*points.T,direction='INVERSE'))).T
    inside=np.isfinite(xy).all(axis=1)
    assert len(ids)==16861 and inside.sum()==16305
    # PENR2009 is a mainland grid. Out-of-grid records are geographically remote.
    assert np.all((points[~inside,1]<40)|(points[~inside,0]>0))
    xy,ids=xy[inside],ids[inside]
    metres=np.rint(xy).astype(np.int64)
    candidates=table('Vugg-Spain-overlaps.csv')
    pairs={(r['site_id'],r['bdmin']) for r in candidates}
    eligible={s['site_id']:(int(s['easting']),int(s['northing'])) for s in table('Vugg-CVC-workings.csv')
              if s['decision'] in ('mapped','existing metres')}
    all_ids=np.array(list(eligible))
    survey=np.array(list(eligible.values()))
    for key,pt in eligible.items():
        ds=((metres-pt)**2).sum(axis=1)
        if ds.min()==0:continue
        for code in ids[ds<=250**2]:pairs.remove((key,code))
    assert not pairs
    docs={}
    def page(file,num):
        if file not in docs:
            docs[file]=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(BASE/file),'-']).decode().split('\f')
        return docs[file][int(num)-1]
    cards={r['site_id']:r for r in table('Vugg-Castilla-Leon.csv')}
    for s in candidates:
        d=((survey-metres[ids==s['bdmin']])**2).sum(axis=1)
        back=sorted(all_ids[d==d.min()])
        assert back==s['reverse_nearest'].split(' | ')
        assert s['main_line'] in ' '.join(page('cvc-main.pdf',s['main_page']).split())
        if s['bdmin'] in cards:
            r=cards[s['bdmin']]
            body=page(r['input'],r['page'])
            assert r['url']==s['card_url'] and s['bdmin'][3:] in body and s['card_name'] in body
            for axis in 'en':
                assert s['card_'+axis]==s['bdmin_inverse_'+axis] and s['card_'+axis] in body.replace('.','')
    gml=ElementTree.parse(BASE/'ay-water.gml')
    values=np.fromstring(gml.find('.//{*}posList').text,sep=' ').reshape(-1,2)
    water=sh.Polygon(values)
    meta,_,geom,cols=pyogrio.raw.read(BASE/'ay-rural.gml')
    refs=dict(zip(meta['fields'],cols))['REF_CATASTRAL']
    import rasterio
    with rasterio.open(BASE/'ay-mdt5.tif') as dem:
        elevations=dem.read(1)
    assert '316,25 m' in ' '.join(page('ay-plan.pdf',19).split())
    for r in table('Vugg-Ayala.csv'):
        x,y=float(r['longitude']),float(r['latitude'])
        e,n=pyproj.Transformer.from_crs(4326,25830,always_xy=True).transform(x,y)
        pt=sh.Point(e,n)
        i,j=rasterio.transform.rowcol(dem.transform,e,n)
        assert [i,j]==[int(r['grid_row_0']),int(r['grid_col_0'])]
        assert int(elevations[i,j])==int(r['terrain_m'])=={'A':340,'B':323}[r['label']]
        assert list(elevations[i:i+11,j])==list(map(int,r['south_profile_m'].split()))
        assert round(pt.distance(water),2)==float(r['distance_to_water_polygon_m'])
        ranked=sorted((g.distance(pt),g.boundary.distance(pt),ref) for g,ref in zip(sh.from_wkb(geom),refs))
        dist,gap,ref=ranked[0]
        assert ref==r['nearest_rural'] and (dist==0)==bool(int(r['covered'])) and round(gap,2)==float(r['boundary_m'])
        assert abs(494900+float(r['photo_x'])/2-e)<.003 and abs(4766400-float(r['photo_y'])/2-n)<.003
        col=(x+180)/360*2**17
        tile=(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*2**17
        assert abs((col-64421)*256-float(r['map_x']))<.006 and abs((tile-48137)*256-float(r['map_y']))<.006
    print('Confirmed all 1,510 DGEG features, survey radius, reverse neighbours, original cards and map pixels.')
