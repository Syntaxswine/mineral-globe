"""Luxembourg Geoportail CC0 and the three explicitly located exploration
entrances in Ferrantia 49. The GML coordinate order follows each CRS.
"""
from pathlib import Path
from lxml import etree as E
from pyproj import Transformer
from shapely.geometry import Polygon,Point
import json,hashlib,subprocess

D=Path('portal74')
def url(f):
    return (D/(f+'.url')).read_text(encoding='utf8')

def xml(key):
    meta=json.loads((D/(key+'.json')).read_bytes())
    source=key+'.gml'
    chunk=(D/source).read_bytes()
    assert meta['license']=='cc-zero'
    assert any(x['url']==url(source) and x['filesize']==len(chunk) for x in meta['resources'])
    if not chunk.startswith(b'<?xml'):raise ValueError(source)
    root=E.fromstring(chunk,parser=E.XMLParser(resolve_entities=False,no_network=True))
    for element in root.iter():
        if element.get('srsName'):assert element.get('srsName').endswith('/3035')
    return [f[0] for f in root.findall('{*}featureMember')]

def txt(r,k):
    return r.findtext('.//{*}'+k)
def link(r,k):
    return r.find('.//{*}'+k).get('{http://www.w3.org/1999/xlink}href')
def code(r,k):
    return link(r,k).split('/')[-1]

def collect():
    locations={}
    surfaces=[]
    geo=Transformer.from_crs(3035,4326,always_xy=True)
    gauss=Transformer.from_crs(2169,4326,always_xy=True)
    for f in ('p','m'):
        items=xml(f)
        index={txt(r,'localId'):r for r in items}
        assert len(items)==len(index)
        for key,site in index.items():
            if not key.startswith('mi.'):continue
            mineral=index['mo.'+key]
            assert E.QName(site).localname=='Mine' and E.QName(mineral).localname=='MineralOccurrence'
            assert txt(site,'pos')==txt(mineral,'pos')
            north,east=map(float,txt(site,'pos').split())
            lon,lat=geo.transform(east,north)
            assert 5.72<lon<6.54 and 49.43<lat<50.19
            number=int(key.split('.')[1])
            status=code(site,'status')
            assert status==('operating' if f=='p' else 'notOperating')
            material=code(mineral,'commodityDescription')
            label='Sand and gravel' if material=='sandAndGravel' else material.capitalize()
            comment={
             616:'Border district. Historical lead mine. Keep mine, concession and cross-border workings distinct.',
             630:'An exploration gallery. No extraction inferred. Compare the second antimony point separately.',
             631:'Antimony mine. No production quantity attached.',
             648:'Copper mine reference. No specific gallery or laboratory specimen assigned.',
             806:'Former open pit. The occurrence lists iron. No output assigned.',
             996:'Stuppicht is coded sandstone even though the dataset title says metallic minerals.'
            }.get(number,'Operating in this release. The survey gives no start date, quantity or current permit decision.')
            row=dict(site='LUX-'+str(number),name=txt(site,'MineName/{*}mineName'),material=label,
                geologic_code=material,method=code(site,'relatedActivity'),status=status,scope=comment,
                epsg=3035,easting=east,northing=north,longitude=round(lon,6),latitude=round(lat,6),
                file=f+'.gml',locator=key+' + mo.'+key,point=txt(site,'identifier'),occurrence=txt(mineral,'identifier'),
                polygon='',area_ha=None,parts=0,source=url(f+'.gml'),reference=json.loads((D/(f+'.json')).read_bytes())['page'])
            assert row['name'] and key not in locations
            locations[key]=row
    assert len(locations)==17
    for r in xml('q'):
        key=code(r,'relatedMine')
        row=locations[key]
        shape=txt(r,'localId')
        assert link(r,'relatedMine')==row['point'] and not row['polygon']
        assert txt(r,'MineName/{*}mineName')==key.split('.')[1]
        assert row['status']==code(r,'status')=='operating'
        point=Point(row['easting'],row['northing'])
        contains=0
        total=0
        assert not r.findall('.//{*}interior')
        for n,t in enumerate(r.findall('.//{*}posList'),1):
            raw=t.text.split()
            path=list(zip(map(float,raw[1::2]),map(float,raw[::2]),strict=True))
            assert path[-1]==path[0]
            g=Polygon(path)
            assert g.is_valid and g.area>0
            contains+=g.contains(point)
            total+=g.area
            surfaces.append(dict(site=row['site'],shape=shape,part=n,vertices=len(path),
                contains_point=g.contains(point),area_m2=round(g.area,5),distance_m=round(g.distance(point),3),
                east_north_m=json.dumps(path,separators=(',',':')),identifier=txt(r,'identifier'),
                related_mine=link(r,'relatedMine'),source=url('q.gml')))
        assert contains==1
        row.update(polygon=shape,parts=n,area_ha=round(total/1e4,6))
    assert len(surfaces)==12 and sum(r['parts']>0 for r in locations.values())==11
    rows=list(locations.values())
    assert hashlib.sha256((D/'n49.pdf').read_bytes()).hexdigest()=='b9881473059bd59aef508476098526679c99a9658967e03ea75e4f69f7973d2e'
    for n,chapter,page,name,x,y,goods,note in [
        (2,1,57,'Fléssen',79037,114240,'Copper, Barite','Vein minerals on PDF p. 59. The reported Cu assay describes a sample.'),
        (3,2,59,'Riedgerbësch',78478,113194,'Copper','Older descriptions use Rettigerbuch and Retticherbusch. Historical assays cannot establish production.'),
        (4,3,62,'Mont-Saint-Nicolas',79964,113003,'Barite, Quartz','The authors describe traces with clay in a 15 m gallery. No commodity output implied.')]:
        text=subprocess.check_output(['pdftotext','-layout','-f',str(page),'-l',str(page),str(D/'n49.pdf'),'-']).decode()
        assert all(str(v) in text for v in (x,y,'Gauss'))
        lon,lat=gauss.transform(x,y)
        assert 6.14<lon<6.18 and 49.95<lat<49.97
        assert '(4)' in gauss.get_last_used_operation().description
        ref=url('n49.pdf')+'#page='+str(page)
        rows.append(dict(site='LUX-'+str(n),name='Galerie du '+name,material=goods,geologic_code='',
            method='underground',status='Exploration gallery',scope=note,epsg=2169,easting=x,northing=y,
            longitude=round(lon,6),latitude=round(lat,6),file='n49.pdf',locator=f'Ferrantia 49 §6.{chapter}.1 · Fig. 4.2 site {n} · PDF p. {page}',
            point='',occurrence='',polygon='',area_ha=None,parts=0,source=ref,reference=ref))
    return rows,surfaces

def register(put,links):
    for f in ('p.gml','m.gml','q.gml','n49.pdf'):
        links[(D/f).as_posix()]=url(f)
    for r in collect()[0]:
        field=r['status']=='Exploration gallery'
        status={'operating':'Operating at publication','notOperating':'Not operating at publication'}.get(r['status'],r['status'])
        if r['site']=='LUX-630':status='Exploration gallery · not operating at publication'
        put(r['site'],'LUX',r['longitude'],r['latitude'],'Luxembourg','',r['name'],status,r['material'],'',
            {'openPit':'Open pit','underground':'Underground'}[r['method']],r['reference'],r['geologic_code'] or r['material'],
            file=(D/r['file']).as_posix(),locator=r['locator'],
            position=('Published entrance · interpreted Gauss Luxembourg, EPSG:2169. ' if field else 'INSPIRE location, EPSG:3035. ')+r['scope'])
