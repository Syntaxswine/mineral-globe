"""Romanian mining perimeters. Keep related layers and annual reports distinct."""
import csv,json,re,hashlib,unicodedata
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import pyogrio
import shapely as sh
from shapely.geometry import shape,Polygon,Point
from pyproj import Transformer
from functools import lru_cache
D=Path(__file__).resolve().parent/'carpath45'
ROOT=D.parents[2]
def read(f):return (D/f).read_bytes()
def url(f):return read(f+'.url').decode()
def j(f):return json.loads(read(f+'.json'))
def pack(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def digest(x):return hashlib.sha256(x).hexdigest()
@lru_cache(None)
def sha(f):
    with (D/f).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def tab(k):
    with (ROOT/k).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def fold(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()))
def date(n):return datetime.fromtimestamp(n/1000,timezone.utc).isoformat()if n is not None else''
def crs(a,b):return Transformer.from_crs(a,b,always_xy=True).transform
toLL=crs(3857,4326);project=crs(4326,3035);unproject=crs(3035,4326)
def transform(g,t):return sh.transform(g,t,interleaved=False)
def ledger(file):return dict(file=file,url=url(file),sha256=sha(file))

def layer(k):
    ids=j(k+'ids')['objectIds']
    raw=j(k+'rows')
    alt=json.loads(read(k+'rows.geojson'))
    assert len(set(ids))==len(ids)==len(alt['features'])==len(raw['features'])==j(k+'count')['count']
    assert raw['spatialReference']['latestWkid']==3857
    assert not raw.get('exceededTransferLimit')
    byid={v['properties']['OBJECTID']:v for v in alt['features']}
    assert set(ids)==set(byid)=={v['attributes']['OBJECTID']for v in raw['features']}
    out={}
    for entry in raw['features']:
        r=entry['attributes'];oid=r['OBJECTID'];code=r['featureId']
        assert str(code)==r['inspireId_localId'] and code not in out
        assert r==byid[oid]['properties']
        rings=entry['geometry']['rings']
        g=Polygon(rings[0],rings[1:])
        ll=transform(g,toLL)
        altg=shape(byid[oid]['geometry'])
        diff=g.area-r.get('SHAPE__Area',r.get('Shape__Area'))
        error=altg.hausdorff_distance(ll)
        assert ll.is_valid and g.is_valid and altg.is_valid and error<1e-8,(k,code,error)
        out[code]=(r,entry['geometry'],ll,error,digest(pack(entry).encode()),diff)
    return out
def admin(k,pts):
    meta,_,raw,cols=pyogrio.raw.read(D/(k+'.geojson'),columns=['shapeName','shapeID'])
    assert len(raw)==int(j(k)['admUnitCount'])
    polygons=sh.from_wkb(raw)
    names=[dict(zip(meta['fields'],row))for row in zip(*cols)]
    tree=sh.STRtree(polygons)
    return [[' / '.join(str(names[i][key]) for i in sorted(tree.query(p,predicate='within'))) for key in ['shapeName','shapeID']]for p in pts]
def translation(c):
    return {'naturalSecondaryAggregate':'Natural secondary aggregate','miscellaneousDimensionStones':'Miscellaneous dimension stones',
        'industrialMaterial':'Industrial material','industrialRock':'Industrial rock','gaseousHydrocarbons':'Gaseous hydrocarbons'}.get(c,c.capitalize())
def scan():
    energy=layer('coal0')
    rows=[];areas=[];points=[];polys=[]
    for book in ('min','explore'):
        a=layer(book+'0');b=layer(book+'1')
        assert a.keys()==b.keys()
        if book=='min':assert energy.keys()<=a.keys()
        for n in sorted(a):
            r,geom,ll,err,first,diff=a[n]
            m,mg,_,err2,second,_=b[n]
            assert geom==mg and m['mineName']==r['name']
            assert all(m[z]==r[z] for z in ['inspireId_versionId','inspireId_namespace','beginLifespanVersion'])
            e={};third=''
            if n in energy and book=='min':
                e,eg,_,_,third,_=energy[n]
                assert eg==geom
            site=('ROM-'if book=='min'else'ROX-')+str(n)
            g=transform(ll,project)
            p=sh.get_point(sh.maximum_inscribed_circle(g,tolerance=.5),0)
            point=transform(p,unproject)
            assert ll.contains(point)and g.contains(p)
            products=[r['commodity'+str(i)]for i in range(1,5)if r.get('commodity'+str(i))]
            start=date(r['expHis_actDur_beginPosition'])
            end=date(r['expHis_actDur_endPosition'])
            exclude='Exploration'if book!='min'else'Gas'if 'gaseousHydrocarbons'in products else''
            review='End field precedes snapshot'if end and end[:10]<'2026-12-26'else'No date conflict detected'
            f=book+'0rows.json'
            rows.append(dict(site=site,feature=n,name=r['name'],book=book,status=m['status'],mine_object=m['OBJECTID'],mineral_object=r['OBJECTID'],
                energy_object=e.get('OBJECTID',''),energy_name=e.get('resName',''),resource=e.get('res_typeOfResource1',''),
                resource_start=date(e.get('expPeriod_beginTime')),resource_end=date(e.get('expPeriod_endTime')),
                version=r['inspireId_versionId'],begin_lifespan=date(r['beginLifespanVersion']),period_start=start,period_end=end,
                start_field=date(m['startDate']),end_field=date(m['endDate']),review=review,raw=' | '.join(products),
                product=' | '.join(map(translation,products)),primary=translation(products[0]),
                uses=' | '.join(r['endusePotential'+str(i)]for i in range(1,6)if r.get('endusePotential'+str(i))),
                lat=point.y,lon=point.x,area_ha=round(g.area/1e4,5),clearance_m=round(g.boundary.distance(p),2),
                action='hold'if exclude else'map',reason=exclude,**ledger(f)))
            areas.append(dict(site=site,source_area_3857=r.get('SHAPE__Area',r.get('Shape__Area')),area_delta_3857=round(diff,6),epsg4326_max_deg=max(err,err2),
                source_rings=len(geom['rings']),mineral_sha256=first,mine_sha256=second,energy_sha256=third,
                geometry=sh.to_geojson(ll)))
            points.append(point);polys.append(g)
    return rows,areas,points,polys
def localities(points):
    return list(zip(admin('gbro1',points),admin('gbro',points)))
def assemble(refresh=False):
    rows,areas,points,g=scan()
    path=D/'admin-cache.json'
    if refresh or not path.exists():path.write_bytes(pack(localities(points)).encode())
    for r,((county,cid),(place,pid))in zip(rows,json.loads(path.read_bytes()),strict=True):
        r.update(county=county,county_id=cid,municipality=place,municipality_id=pid)
        if not county or ' / 'in county:
            r.update(action='hold',reason='County requires review')
    return dict(sites=rows,areas=areas)


# Record-to-perimeter references. Neither the label nor the inside point locates a portal.
DECISIONS={
40:364,41:8558,44:840,45:32252,48:12675,50:200,51:281,53:34136,55:1055,56:15802,58:13456,59:6681,60:33364,
88:17169,89:31576,91:632,93:14392,94:910,95:31468,123:18329,128:2210,129:10385,130:189,135:2441}
PLACEMENTS={f'ROU{i:04d}':f'ROM-{k}'for i,k in DECISIONS.items()}
def register(put,links,table):
    data=assemble()
    for k,v in data.items():table('Vugg-Carpath-'+k+'.csv',v)
    for r in data['sites']:
        if r['action']!='map':continue
        file='carpath45/'+r['file']
        links[file]=r['url']
        put(r['site'],'ROM',r['lon'],r['lat'],'Romania',r['county'],r['name'],
            'Flood documented 2025'if r['feature']==910 else'Extraction perimeter',
            r['product'],'','INSPIRE extraction area','https://www.arcgis.com/home/item.html?id=56277be844c04953a2bffff8d4358d60',
            r['raw'],file=file,locator='ANRMPSG · MineralOccurrenceS '+str(r['mineral_object'])+' · featureId '+str(r['feature']),
            position='Inside a registered area. Extent of excavation and current output unknown.')
    print('Romania ·',Counter(r['action']for r in data['sites']))
