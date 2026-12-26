"""Independent archive and C register receipt, no transfer of portal coordinates."""
import tatry as t
from tatry import D,sha,url,digest
from shapely.ops import transform
from shapely.geometry import Point
import zipfile
def rows():
    return compare('SKG-75295',{'959/98':'Ladislav adit · pending in assessment','959/56':'Shaft 3 · main shaft'})+compare('SKG-103017',{'1004/2':'Vojtech portal · pending in assessment'})

def compare(site,targets):
    data=t.tab('Vugg-Tatry-names.csv')
    lad=next(r for r in data if r['site']==site)
    assert lad['ku']=='833291' and lad['cadastre']=='Lubeník'
    ref=Point(t.proj.transform(float(lad['lon']),float(lad['lat'])))
    file='followup/Banskobystricky.zip'
    meta=dict(file=file,sha256=sha(file),url=url(file))
    with zipfile.ZipFile(D/file)as archive:
        member='833291.gml'
        b=archive.read(member)
    meta.update(member=member,member_sha256=digest(b))
    owned=[]
    root=t.E.fromstring(b)
    for q in root.findall('.//{*}CadastralParcel'):
        label=q.findtext('{*}label')
        assert q.findtext('{*}nationalCadastralReference')=='833291_'+label+'.C'
        def ring(z):
            a=list(map(float,z.findtext('.//{*}posList').split()))
            return list(zip(a[1::2],a[::2]))
        assert q.find('.//{*}Surface').get('srsName').endswith('/4258')
        shape=t.sh.MultiPolygon([t.Polygon(ring(p.find('{*}exterior')),[ring(v)for v in p.findall('{*}interior')])for p in q.findall('.//{*}PolygonPatch')])
        inside=shape.contains(Point(float(lad['lon']),float(lad['lat'])))
        if label not in targets:continue
        geom=transform(t.proj.transform,shape)
        assert geom.is_valid and geom.contains(ref)==inside
        owned.append(dict(site=lad['site'],ku=lad['ku'],parcel=label,feature=q.get('{http://www.opengis.net/gml/3.2}id'),
            label=targets[label],
            valid_from=q.findtext('{*}validFrom'),area_m2=q.findtext('{*}areaValue'),computed_m2=round(geom.area,2),
            contains_name=inside,distance_to_parcel_m=round(geom.distance(ref),2),boundary_m=round(geom.boundary.distance(ref),2),
            ministry=url('followup/ladislav.pdf'),ministry_pdf='1,5',names=url('followup/ni52.pdf'),names_pdf=12,
            sheet='37-31-03'if site=='SKG-75295'else'',assessment='4983/2011-3.4/jm',**meta))
    return owned
