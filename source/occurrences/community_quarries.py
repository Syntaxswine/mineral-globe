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
            assert geom.geom_type=='MultiPolygon'
            tags=dict(re.findall(r'"(resource|operator|product|quarry|disused|abandoned|start_date|end_date)"=>"([^"]*)"',d['other_tags'] or ''))
            point=geom.representative_point()
            problem=sh.is_valid_reason(geom) if not geom.is_valid else ''
            if not problem and (point.is_empty or not geom.contains(point)):problem='No interior point'
            area=0 if problem else sum(abs(geod.geometry_area_perimeter(sh.orient_polygons(poly))[0]) for poly in geom.geoms)
            if not problem and round(area)<=0:problem='Sub-square-metre rounding'
            props=dict(id='OSM-'+key,extract=iso,file=file,utc=utc,landuse='quarry',name=d['name'] or '',
                lon=None if problem else point.x,lat=None if problem else point.y,
                square_m=None if problem else round(area),**tags)
            if problem:
                props.update(problem=problem,wkb_sha256=hashlib.sha256(geom.wkb).hexdigest())
            features.append(dict(type='Feature',id=key+'-'+utc[:10]+'-'+iso,properties=props,geometry=None if problem else sh.geometry.mapping(geom)))
    assert len(set(f['id'] for f in features))==len(features)
    return registry,features

def prepare(registry,features):
    import yearbook
    from collections import defaultdict
    joint={'GCC':['AE','BH','KW','OM','QA','SA'],'ILPS':['IL','PS']}
    past={};current={};copies=defaultdict(list)
    for f in features:
        p=f['properties']
        if p['file']=='ws-main.osm.pbf':past[p['id']]=f
        else:copies[p['id']].append(f)
    assert past.keys()<=copies.keys()
    # A boundary object can be delivered by two PBFs. Never merge by name or proximity.
    def signature(f):
        return ({k:v for k,v in f['properties'].items() if k not in ('file','extract')},f['geometry'])
    conflict=set()
    for k,items in copies.items():
        if any(signature(f)!=signature(items[0]) for f in items[1:]):conflict.add(k)
        current[k]=items[0]
    countries={k for r in registry for k in joint.get(r['extract'],[r['extract']])}
    world=[dict(code=k,source_label=k) for k in sorted(countries)]
    pts=[[p['lon'],p['lat'],p['name'],p['extract'],'','','',p['id']] for p in
         (f['properties'] for f in current.values()) if not p.get('problem')]
    _,changes,held=yearbook.spatial(pts,world)
    assert len(changes)==len(held)
    held={r['id']:r for r in held}
    region={}
    for k,items in copies.items():
        p=items[0]['properties']
        if p.get('problem') or k in conflict:
            changes[k]=''
            held[k]=dict(id=k,name=p['name'],source_country=p['extract'],source_code=p['extract'],
                         longitude='',latitude='',point_code='',reason=p.get('problem','Cross-file conflict'),units='')
            continue
        cc=changes.get(k,p['extract'])
        match=next((f for f in items if cc in joint.get(f['properties']['extract'],[f['properties']['extract']])),None)
        if match:
            region[k]=cc
            current[k]=match
            changes.pop(k,None)
            held.pop(k,None)
    held=list(held.values())
    for r in held:
        if r['source_country'] in joint:r['source_code']=r['source_country']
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
        records.append(dict(**p,region=region.get(key,p['extract']),files=[x['properties']['file'] for x in copies[key]],
                            trace=trace,shape=f['geometry']['coordinates']))
    from collections import Counter
    return dict(records=records,extracts=registry,joint=joint,heldBy=dict(Counter(r['source_code'] for r in held)),faroes=fine),held

def render(features):
    return json.dumps(dict(type='FeatureCollection',attribution=CREDIT,licence=LICENCE,
        description='Selected landuse=quarry polygons from Geofabrik. Dated snapshots, including repeated and held objects. Invalid outlines have null geometry and a WKB hash. See Vugg-OSM-extracts.csv and Vugg-OSM-review.csv.',
        features=features),ensure_ascii=False,separators=(',',':'))+'\n'

def build(table):
    registry,features=extract()
    payload,held=prepare(registry,features)
    (OUT/GEO).write_bytes(render(features).encode())
    table('Vugg-OSM-extracts.csv',registry)
    table('Vugg-OSM-review.csv',held)
    table('Vugg-Faroes-OSM.csv',payload['faroes'])
    return payload
