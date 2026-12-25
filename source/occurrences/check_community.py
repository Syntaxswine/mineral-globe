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
    assert len(src)==21 and len(set(x['extract'] for x in src))==20
    files={x['file']:x for x in src}
    raw=json.loads((ROOT/'Vugg-OSM-quarries.geojson').read_bytes())
    assert 'ODbL' in raw['licence'] and 'OpenStreetMap' in raw['attribution']
    seen=Counter();old={};now={}
    for f in raw['features']:
        p=f['properties']
        seen[p['file']]+=1
        assert p['landuse']=='quarry' and p['square_m']>0
        assert p['utc']==files[p['file']]['utc'] and p['extract']==files[p['file']]['extract']
        bucket=old if p['file']=='ws-main.osm.pbf' else now
        assert p['id'] not in bucket
        bucket[p['id']]=f
    assert seen==Counter({x['file']:int(x['polygons']) for x in src})
    held={x['id']:x for x in table('Vugg-OSM-review.csv')}
    mapped={p['id']:p for p in data['osm']['records']}
    assert len(old)==34 and len(now)==245 and len(mapped)==214 and len(held)==31
    assert old.keys()<=now.keys() and now.keys()==held.keys()|mapped.keys()
    assert not (set(rows)|set(data['regional']))&now.keys()
    assert sum(not x['units'] for x in held.values())==26
    assert Counter(x['units'].split(' / ')[0] for x in held.values())=={'':26,'NG':4,'CH':1}
    for key,p in mapped.items():
        assert now[key]['properties']=={k:v for k,v in p.items() if k not in ('trace','shape')}
        assert now[key]['geometry']['coordinates']==p['shape']
        if p['extract']=='WS':
            assert (key not in old)==(p['trace']=='Only in December')
            if key in old:
                assert ('outline' in p['trace'] and p['trace'].startswith('Changed'))==(old[key]['geometry']!=now[key]['geometry'])
    assert Counter(p['trace'] for p in mapped.values())=={'':174,'Only in December':7,'Changed outline':2,'Changed name':1,'Same outline and selected tags':30}
    assert sum('China Harbour' in x['name'] for x in mapped.values())==3
    assert sum(bool(x['name']) for x in mapped.values())==29
    print('Community layer · 279 dated objects, 245 latest, 214 visible, 31 held, no inventory transfers.')

def sources(table):
    import community_quarries as q
    import shapely as sh
    src,features=q.extract()
    assert q.render(features).encode()==(ROOT/q.GEO).read_bytes()
    for f in features:
        p=f['properties']
        assert sh.geometry.shape(f['geometry']).contains(sh.Point(p['lon'],p['lat']))
    _,held=q.prepare(src,features)
    for key,expected in [('review',held),('extracts',src)]:
        assert table('Vugg-OSM-'+key+'.csv')==[{k:str(v) for k,v in r.items()} for r in expected]
    print('Rebuilt all 21 PBF extracts and repeated interior tests.')
