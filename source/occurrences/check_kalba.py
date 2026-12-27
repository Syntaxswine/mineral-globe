"""Check both map coverage and the boundaries of the published inferences."""
import hashlib,json,re
from collections import Counter
def verify(data,rows,table,manifest,original):
    import kalba as k
    from shapely.geometry import shape,Point
    d={}
    for key in k.NAMES:
        name='Vugg-Kalba-'+key+'.csv'
        assert hashlib.sha256((k.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        d[key]=table(name)
    assert [len(v)for v in d.values()]==[40,120,68,68,20,63,7,17,38,52,16,15,142]
    assert data['kalba']==k.compact(d)
    sources={r['file']:r for r in d['sources']}
    for name,values in d.items():
        ids=set()
        for r in values:
            if name=='sources':continue
            assert r['id']not in ids
            ids.add(r['id'])
            if 'source'in r:
                assert r['source'].split('#')[0]==sources[r['file']]['source']
                assert re.fullmatch('[a-f0-9]{64}',r['passage_sha256'])
    o={r['id']:r for r in d['outlines']}
    geom={i:shape(json.loads(r['geometry']))for i,r in o.items()}
    for i,r in o.items():
        a=geom[i]
        assert a.is_valid and len(a.exterior.coords)==int(r['vertices'])+1
        assert list(a.exterior.coords)[:-1]==k.degrees(json.loads(r['dms']))
        assert bool(r['site'])==(r['decision']=='Mapped')
    site={r['id']:r for r in d['sites']}
    assert set(site)=={i for i in rows if i.startswith('KBA-')}=={r['site']for r in o.values()if r['site']}
    for i,r in site.items():
        x,y=float(r['lon']),float(r['lat'])
        assert rows[i][:2]==[x,y] and rows[i][3]=='Kazakhstan'and geom[r['outline']].contains(Point(x,y))
        assert r['commodity']==o[r['outline']]['material']
    assert {r['facility']:r['id']for r in site.values()if r['facility']}==k.PLACEMENTS
    assert not geom['B23651'].intersects(geom['B24373'])
    assert {r['id']for r in d['notices']if r['decision']=='Name conflict'}=={'25569','25571','28024','28029'}
    for r in d['notices']:
        assert geom[r['outline']].equals(k.sh.Polygon(k.degrees(json.loads(r['dms']))))
    ix={r['id']:r for r in d['intersections']}
    assert [(ix[i]['same_corners'],ix[i]['old_percent'])for i in ('O1','O2','O3')]==[('5','100.0'),('4','99.8982'),('2','91.7861')]
    active=[r for i,r in ix.items()if o[i]['site']]
    assert sum(int(r['count'])for r in active)==54 and sum(int(r['count'])>0 for r in active)==13
    foot={'TW-'+str(r[0]):r[5]for r in data['foot']}
    for r in ix.values():
        hits=json.loads(r['footprints'])
        assert set(hits)<=foot.keys()and len(set(hits))==int(r['count'])==len(json.loads(r['areas_m2']))
    pts=[(t,i)for t,v in foot.items() for i,n in v if i in site]
    assert len(pts)==4 and all(t in json.loads(ix[site[i]['outline']]['footprints'])for t,i in pts)
    assert sum(bool(z['numeric'])for z in d['development'])==45
    assert sum(not z['printed']for z in d['development'])==16
    counts=Counter()
    for z in d['histograms']:
        assert int(z['estimated_count'])==round(float(z['height_pt'])/float(z['pt_per_count']))
        counts[z['place'],z['stage']]+=int(z['estimated_count'])
    assert counts=={('Suzdal','Stibnite'):100,('Suzdal','Gold and multiple sulfides'):90,
                    ('Zherek','Stibnite'):10,('Zhanan','Stibnite'):10,('Dalny I','Stibnite'):20}
    cells=d['inclusions']
    assert len(set(x['depth_m']for x in cells))==7
    for i in range(13):
        group=cells[4*i:4*i+4]
        assert len({(x['line'],x['depth_m'],x['method'])for x in group})==1
        assert sum(x['printed']=='–'and not x['low']and not x['high']for x in group)==1
    for j,lo,hi in [(0,146,338),(1,-4.4,-.1),(2,4.1,10),(3,.2,10.5)]:
        v=[x for x in cells[j::4]if x['low']]
        assert min(float(x['low'])for x in v)==lo and max(float(x['high'])for x in v)==hi
    if original:
        assert k.datasets()==d
    print('Checked 40 Kazakhstan references, 68 outline tests, 17 growth relations and 52 inclusion fields.')
