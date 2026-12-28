"""Verify both quarry editions, held objects and the separation from inventories."""
from pathlib import Path
from collections import Counter
import json, hashlib
ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    for file in ['Vugg-OSM-extracts.csv','Vugg-OSM-review.csv','Vugg-OSM-quarries.geojson']:
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==manifest['audits'][file]
    src=table('Vugg-OSM-extracts.csv')
    assert src==[{k:str(v) for k,v in r.items()} for r in data['osm']['extracts']]
    assert len(src)==64 and len(set(x['extract'] for x in src))==63
    files={x['file']:x for x in src}
    raw=json.loads((ROOT/'Vugg-OSM-quarries.geojson').read_bytes())
    assert 'ODbL' in raw['licence'] and 'OpenStreetMap' in raw['attribution']
    seen=Counter();old={};now={};delivered={}
    for f in raw['features']:
        p=f['properties']
        seen[p['file']]+=1
        assert p['landuse']=='quarry' and ((p['square_m'] or 0)>0 or (not f['geometry'] and p['problem']))
        assert p['utc']==files[p['file']]['utc'] and p['extract']==files[p['file']]['extract']
        bucket=old if p['file']=='ws-main.osm.pbf' else now
        if bucket is now:
            delivered.setdefault(p['id'],[]).append(p['file'])
        if p['id'] in bucket:
            first=bucket[p['id']]
            assert bucket is now and first['geometry']==f['geometry']
            def values(r):return {k:v for k,v in r['properties'].items() if k not in ('file','extract')}
            assert values(first)==values(f)
        bucket[p['id']]=f
    assert seen==Counter({x['file']:int(x['polygons']) for x in src})
    held={x['id']:x for x in table('Vugg-OSM-review.csv')}
    mapped={p['id']:p for p in data['osm']['records']}
    assert len(old)==34 and len(now)==9705 and len(mapped)==9504 and len(held)==201
    assert Counter(map(len,delivered.values()))=={1:9632,2:73}
    assert Counter(r['source_code'] for r in held.values())==data['osm']['heldBy']
    assert old.keys()<=now.keys() and now.keys()==held.keys()|mapped.keys()
    assert not (set(rows)|set(data['regional']))&now.keys()
    assert sum(not x['units'] for x in held.values())==46
    assert {k for k,f in now.items() if not f['geometry']}=={'OSM-R17431978','OSM-R13185851'}
    assert 'OSM-R17431978' in held
    counts=Counter(p['region'] for p in mapped.values())
    assert len(counts)==58 and [counts[k] for k in ('SA','PS','IL','KM','NF','KW')]==[831,88,121,11,1,7]
    assert sum(bool(p.get('resource') or p.get('product')) for p in mapped.values())==860
    versions={(f['properties']['id'],f['properties']['file']):f['properties'] for f in raw['features']}
    for key,p in mapped.items():
        assert p['files']==delivered[key] and p['region'] in data['osm']['joint'].get(p['extract'],[p['extract']])
        assert versions[key,p['file']]=={k:v for k,v in p.items() if k not in ('trace','shape','region','files')}
        assert now[key]['geometry']['coordinates']==p['shape']
        if p['extract']=='WS':
            assert (key not in old)==(p['trace']=='Only in December')
            if key in old:
                assert ('outline' in p['trace'] and p['trace'].startswith('Changed'))==(old[key]['geometry']!=now[key]['geometry'])
    assert Counter(p['trace'] for p in mapped.values())=={'':9464,'Only in December':7,'Changed outline':2,'Changed name':1,'Same outline and selected tags':30}
    assert sum('China Harbour' in x['name'] for x in mapped.values())==3
    assert sum(bool(x['name']) for x in mapped.values())==908
    print('Community layer · 9812 dated objects, 9705 latest, 9504 visible, 201 held, no inventory transfers.')

def sources(table):
    import community_quarries as q
    import shapely as sh
    src,features=q.extract()
    assert q.render(features).encode()==(ROOT/q.GEO).read_bytes()
    for f in features:
        p=f['properties']
        if not f['geometry']:
            assert p['problem'] and p['lon']==p['lat']==p['square_m']==None and len(p['wkb_sha256'])==64
            continue
        assert sh.geometry.shape(f['geometry']).contains(sh.Point(p['lon'],p['lat']))
    d,held=q.prepare(src,features)
    for ext,fn in [('GCC','gccmap'),('ILPS','ilm')]:
        boundary=sh.from_geojson(Path('gaps26/'+fn+'.json').read_bytes())
        assert all(boundary.contains(sh.Point(r['lon'],r['lat'])) for r in d['records'] if r['extract']==ext)
    for key,expected in [('review',held),('extracts',src)]:
        assert table('Vugg-OSM-'+key+'.csv')==[{k:str(v) for k,v in r.items()} for r in expected]
    print('Rebuilt all 64 PBF extracts and repeated interior tests.')
