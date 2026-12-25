"""Independent ODbL quarry layer. Do not add its features to the mine census."""
import datetime, hashlib, json, re, zlib
from pathlib import Path
import pyogrio
import shapely as sh
from pyproj import Geod
from inventory_inputs import INPUTS

CREDIT='© OpenStreetMap contributors · https://www.openstreetmap.org/copyright'
LICENCE='ODbL 1.0 · https://opendatacommons.org/licenses/odbl/1-0/'
OUT=Path('../..')
GEO='Vugg-OSM-quarries.geojson'
# Dated Geofabrik releases. Both Samoa editions retained. Show the latest only.
EDITION={'main':'WS','WS2':'WS'}
def timestamp(p):
    with p.open('rb') as f:
        header=f.read(512)
    assert header[6:15]==b'OSMHeader' and header[24]==120
    # File-specific BlobHeader / Blob prefix. Field 32, replication timestamp in HeaderBlock.
    raw=zlib.decompress(header[24:])
    stamp=raw.split(b'\x80\x02')[-1]
    assert stamp[5:7]==b'\x88\x02' and all(v&128 for v in stamp[:4]) and stamp[4]<128
    return datetime.datetime.fromtimestamp(sum((v&127)<<(7*i) for i,v in enumerate(stamp[:5])),
            datetime.timezone.utc).isoformat()
def extract():
    registry=[]
    features=[]
    geod=Geod(ellps='WGS84')
    for file,url in sorted(INPUTS.items()):
        if not file.startswith('ws-') or not file.endswith('.osm.pbf'):continue
        part=file[3:-8]
        iso=EDITION.get(part,part)
        path=Path(file)
        utc=timestamp(path)
        assert utc[:10].replace('-','')[2:]==url[-14:-8]
        meta,_,g,cols=pyogrio.raw.read(file,layer='multipolygons',where="landuse='quarry'")
        assert meta['crs']=='EPSG:4326'
        registry.append(dict(file=file,extract=iso,utc=utc,polygons=len(g),url=url,
            bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),credit=CREDIT,licence=LICENCE))
        for geom,attributes in zip(sh.from_wkb(g),zip(*cols)):
            d=dict(zip(meta['fields'],attributes))
            assert d['landuse']=='quarry' and bool(d['osm_id'])!=bool(d['osm_way_id'])
            key=('R'+d['osm_id']) if d['osm_id'] else ('W'+d['osm_way_id'])
            assert geom.is_valid and geom.geom_type=='MultiPolygon'
            tags=dict(re.findall(r'"(resource|operator|product|quarry|disused|abandoned|start_date|end_date)"=>"([^"]*)"',d['other_tags'] or ''))
            point=geom.representative_point()
            assert geom.contains(point)
            area=sum(abs(geod.geometry_area_perimeter(sh.orient_polygons(poly))[0]) for poly in geom.geoms)
            props=dict(id='OSM-'+key,extract=iso,file=file,utc=utc,landuse='quarry',name=d['name'] or '',
                lon=point.x,lat=point.y,square_m=round(area),**tags)
            features.append(dict(type='Feature',id=key+'-'+utc[:10],properties=props,geometry=sh.geometry.mapping(geom)))
    assert len(set(f['id'] for f in features))==len(features)
    return registry,features

def prepare(registry,features):
    import yearbook
    past={};current={}
    for f in features:
        p=f['properties']
        (past if p['file']=='ws-main.osm.pbf' else current)[p['id']]=f
    assert past.keys()<=current.keys()
    pts=[[p['lon'],p['lat'],p['name'],p['extract'],'','','',p['id']] for p in (f['properties'] for f in current.values())]
    world=[dict(code=k,source_label=k) for k in {r['extract'] for r in registry}]
    _,changes,held=yearbook.spatial(pts,world)
    assert len(changes)==len(held)
    import faroes
    fine=faroes.community_review(current,changes)
    assert {x['osm'] for x in fine if x['coarse']=='miss'}=={r['id'] for r in held if r['source_code']=='FO'}
    for item in fine:
        if item['coarse']=='miss':del changes[item['osm']]
    held=[r for r in held if r['id'] in changes]
    records=[]
    for key,f in current.items():
        p=f['properties']
        if key in changes:continue
        trace=''
        if p['extract']=='WS':
            if key not in past:trace='Only in December'
            else:
                before=past[key]
                fields=['name','operator','resource','product','quarry','disused','abandoned','start_date','end_date']
                changed=[k for k in fields if before['properties'].get(k)!=p.get(k)]
                if not sh.geometry.shape(before['geometry']).equals(sh.geometry.shape(f['geometry'])):changed.append('outline')
                trace='Changed '+', '.join(changed) if changed else 'Same outline and selected tags'
        records.append(dict(**p,trace=trace,shape=f['geometry']['coordinates']))
    return dict(records=records,extracts=registry,faroes=fine),held

def render(features):
    return json.dumps(dict(type='FeatureCollection',attribution=CREDIT,licence=LICENCE,
        description='Selected landuse=quarry polygons from Geofabrik. Dated snapshots, including repeated and held objects. See Vugg-OSM-extracts.csv and Vugg-OSM-review.csv.',
        features=features),ensure_ascii=False,separators=(',',':'))+'\n'

def build(table):
    registry,features=extract()
    payload,held=prepare(registry,features)
    (OUT/GEO).write_bytes(render(features).encode())
    table('Vugg-OSM-extracts.csv',registry)
    table('Vugg-OSM-review.csv',held)
    table('Vugg-Faroes-OSM.csv',payload['faroes'])
    return payload
