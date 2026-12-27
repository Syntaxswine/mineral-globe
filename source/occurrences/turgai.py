"""Primary working references and survey comparisons in Kazakhstan."""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict, Counter
import re, csv, json, hashlib, math
from lxml.html import fromstring
from pyproj import Geod, Transformer
import shapely as sh
import sary
D=Path(__file__).resolve().parent/'turgai47'
ROOT=sary.ROOT
GEOD=Geod(ellps='WGS84')
def sha(data):return hashlib.sha256(data).hexdigest()
def path(f):return D/f if (D/f).exists()else D/'details'/f
def read(f):return path(f).read_bytes()
def url(f):return read(f+'.url').decode().strip()
def pack(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def norm(x):return ' '.join(x.split())
def raw(k):return norm(' '.join(fromstring(read(str(k)+'.html')).xpath('//textarea/text()')))
def number(x):return float(x.strip().replace(',','.'))
def dms(d,m,s):
 if not(0<=number(m)<60 and 0<=number(s)<60):raise ValueError('noncanonical minutes or seconds')
 return int(d)+number(m)/60+number(s)/3600
def geod(x,y):return round(GEOD.inv(*x,*y)[-1],1)
ANGLE=r"""(?<!\d)(\d\d)\s*(?:[°º⁰˚оoО]|0(?=\s))\s*(\d{1,2})\s*['’‘ʼ′‵ˊʹ\x60/´]\s*(\d{1,2}(?:[.,]\d+)?)\s*(?:["”″“ʺ]|['’′/´\x60]{2})"""
def parse(k):
 t=raw(k); idx=t.lower().rfind('оординат')
 if idx<0:return [],'',-1
 sub=t[idx-1:idx+5000].split('Географические кординаты территории')[0]
 if k in (32888,36511,25210):
  sub=t[:idx-1].rstrip(' Географические')
  idx=sub.lower().rfind('оординат')
  sub=sub[idx-1:]
 if k==33023: # printed integer triples, including 60 seconds at vertex 11
  rows=list(re.finditer(r'\b(\d{1,2}) (52) (\d+) (\d+) (61) (\d+) (\d+)\b',sub))
  assert [int(r[1]) for r in rows]==list(range(1,17))
  pairs=[(r.groups()[1:4],r.groups()[4:])for r in rows]
  return pairs,sub[:rows[-1].end()],idx-1
 m=list(re.finditer(ANGLE,sub))
 if not m or len(m)%2:return [],'',idx-1
 return [(a.groups(),b.groups()) for a,b in zip(m[::2],m[1::2])],sub[:m[-1].end()],idx-1
def degrees(pairs,swap=False):
 return [(dms(*a),dms(*b)) if swap else (dms(*b),dms(*a)) for a,b in pairs]
def test(v):
 if len(v)<3:return None
 poly=sh.Polygon(v)
 if not poly.is_valid:return None
 return round(abs(GEOD.geometry_area_perimeter(poly)[0])/1e6,5)

PLACEMENTS={f'KAZ{n:04d}':f'KTG-{i}' for i,n in enumerate([137,136,135,138,79,115,90],1)}
# Reviewed scopes. No automatic publication from the DMS detector.
PLANS=[
 (33520,'Kentobe · main pit','Кентобе · Основной','Iron',18),
 (33520,'Kentobe · east pit','Кентобе · Восточный','Iron',9),
 (29095,'Taunsor 18 · body 8','Таунсор 18/8','Bauxite',4),
 (29096,'Taunsor 19','Таунсор 19','Bauxite',4),
 (29097,'Taunsor 20 · body 1','Таунсор 20/1','Bauxite',4),
 (29099,'Taunsor 25 · body 2','Таунсор 25/2','Bauxite',4),
 (29525,'Taunsor 18 · body 1','Таунсор 18/1','Bauxite',4),
 (29589,'Ayat','Аятское','Iron',18),
 (38401,'East Ayat','Восточно-Аятское','Bauxite',15),
 (29631,'Krasnooktyabrskoye · pit 15','Краснооктябрьское №15','Bauxite',27),
 (24027,'Aleshinskoye','Алешинское','Iron',12),
 (32331,'Severo-Leonidovskoye','Северо-Леонидовское','Gold',4),
 (33363,'Drozhilovskoye','Дрожиловское','Gold',5),
 (34781,'Smirnovskoye','Смирновское','Rare metals',4),
 (34931,'East Tarutinskoye','Восточно-Тарутинское','Copper',4),
 (30303,'Chernaya Mazarka','Черная Мазарка','Building stone',8),
 (31573,'Pervomayskoye','Первомайское','Building stone',8),
 (16825,'Maikol','Майкольское','Loam',5),
 (21873,'Sadchikovskoye','Садчиковское','Sand',8),
 (18354,'Ryspay-1','Рыспай-1','Sand',1),
 (19948,'Zatobolskoye · block 3','Затобольское · Блок-3','Construction sand',1),
 (23790,'Drakon','Дракон','Sand',1),
 (25206,'Kzyl-Zhar','Кзыл-Жар','Limestone',1),
 (27007,'Dzhety-Karinskoye','Джеты-Каринское','Granite',1),
 (33175,'Mariinskoye','Мариинское','Construction sand',7),
 (33809,'Karatas','Каратас','Granite',1)]
@lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/f)) as p:
        pg=p[n-1];txt=pg.get_textpage()
        t=norm(txt.get_text_bounded())
        txt.close();pg.close()
    return t
@lru_cache(None)
def fingerprint(f):
    with path(f).open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def interior(v):
    poly=sh.Polygon(v)
    zone=32601+math.floor((poly.centroid.x+180)/6)
    fwd=Transformer.from_crs(4326,zone,always_xy=True)
    projected=sh.transform(poly,fwd.transform,interleaved=False)
    centre=sh.maximum_inscribed_circle(projected,tolerance=.25).coords[0]
    xy=fwd.transform(*centre,direction='INVERSE')
    assert poly.contains(sh.Point(xy))
    return xy
def dms_text(t):
    a=re.findall(ANGLE,t)
    assert len(a)%2==0
    return list(zip(a[::2],a[1::2]))
def sites():
    out=[];geometry=[]
    def add(i,name,local,commodity,kind,xy,f,locator,note,shown,pg='',hearing='',offset=''):
        site='KTG-'+str(i)
        out.append(dict(site=site,name=name,source_name=local,commodity=commodity,kind=kind,
            facility=next((a for a,b in PLACEMENTS.items() if b==site),''),
            lon=xy[0],lat=xy[1],basis=note,datum='WGS84' if i==16825 else 'undocumented here · displayed as WGS84',
            dms=pack(shown),hearing=hearing,file=f,pdf=pg,locator=locator,offset=offset,
            url=url(f)+(('#page='+str(pg)) if pg else ''),sha256=fingerprint(f),
            text_sha256=sha((page(f,pg) if pg else raw(hearing)).encode())))
    def save(i,k,x,v,scope):
        assert test(v)
        geometry.append(dict(site='KTG-'+str(i),hearing=k,scope=scope,points=len(v),
            printed=pack(x),km2=test(v),geometry=sh.to_geojson(sh.Polygon(v))))
    smith=page('smith.pdf',6)
    for i,(name,lat,lon,anchor) in enumerate([
        ('Kachar','53°22’33.4”','62°55’53.1”','228771'),
        ('Sarbai','53°02’22.8”','63°03’53.1”','327702'),
        ('Sokolov','52°59’43.3”','63°10’39.2”','327702')],1):
        assert lat+' '+lon in smith
        x=dms_text(lat+' '+lon)
        add(i,name+' · pit area',name,'Iron','Pit reference',degrees(x)[0],'smith.pdf','Table 2 · p.302',
            'Shared magnetite sample locality. Pit context from Hawkins and operator plan '+anchor+' p.2. No bench, borehole or underground position.',x,6)
    for k in (26797,27165):
        x,s,idx=parse(k)
        assert 'Куржункульской промышленной площадки' in s and degrees(x)==degrees(parse(27165)[0])
    add(4,'Kurzhunkul · pit area','Куржункуль','Iron','Industrial site',degrees(x)[0],'27165.html',
        'Industrial site coordinates · also 26797','Industrial reference for Korzhinkolsky. Pit on 234318 p.2. Conflicting point in 234319 p.13 withheld.',x,'',27165,idx)
    t="51о50'49'' с. ш., 74о16'44''"
    assert t in page('327708.pdf',13)
    x=dms_text(t)
    add(5,'Bozshakol','Бозшаколь','Copper','Deposit centre',degrees(x)[0],'327708.pdf','Deposit centre · p.13',
        'KAZ Minerals plan. Deposit reference, independent of the crossing ring in notice 37586.',x,13,37586)
    x,s,idx=parse(32888);v=degrees(x)
    assert len(v)==23 and v==degrees(parse(36511)[0])==degrees(parse(25210)[0])
    save(6,32888,x,v,'Enterprise')
    add(6,'Vasilkovskoye · Altyntau Kokshetau','Васильковское','Gold','Enterprise area',interior(v),
        '32888.html','Enterprise objects 1–23 · compare 285517 p.11',
        'Interior label for the operating complex. Includes ancillary land. No location assigned to individual drill holes.',x,'',32888,idx)
    x,s,idx=parse(33023)
    assert x[10][0]==('52','6','60') and '1 52 10 58 61 18 51' in page('285057.pdf',29)
    add(7,'Komar · Komarovskoye','Комаровское','Gold','Allotment corner',degrees(x[:1])[0],
        '285057.pdf','§1.2 p.29 · mining allotment corner 1 of 16',
        'First corner only. Vertex 11 prints 60″ and the separate general coordinate disagrees. See notice 33023 and Solidcore 2025 pp.30–31.',x[:1],29,33023)
    for k,name,local,metal,count in PLANS:
        x,s,idx=parse(k);i=k;extra=''
        if k==33520:
            assert '1 по № 18' in s and '19 по № 27' in s
            if count==9:i=8;x=x[18:];extra=' · 19–27'
            else:x=x[:18];extra=' · 1–18'
        assert len(x)==count,(k,len(x))
        v=degrees(x,k==30303)
        if count>1:save(i,k,x,v,'Project')
        add(i,name,local,metal,'Project area' if count>1 else 'Project point',interior(v) if count>1 else v[0],
            str(k)+'.html','Notice '+str(k)+' · '+str(count)+' pairs'+extra,
            ('Interior project label.' if count>1 else 'Reported site reference.')+
            (' Longitude printed first.' if k==30303 else '')+' Hearing evidence does not establish extraction or current activity.',
            x,'',k,idx)
    country=sh.union_all(sh.from_wkb(sary.io.raw.read(sary.D/'adm.geojson')[2]))
    for r in out:assert country.contains(sh.Point(r['lon'],r['lat'])),r['site']
    for r in geometry:assert country.contains(sh.from_geojson(r['geometry'])),r['site']
    assert PLACEMENTS=={r['facility']:r['site'] for r in out if r['facility']}
    return dict(sites=out,boundaries=geometry)
def register(put,links,table):
    data=sites()
    for k,v in data.items():table('Vugg-Turgai-'+k+'.csv',v)
    for r in data['sites']:
        f=path(r['file']).relative_to(D.parent).as_posix()
        links[f]=url(r['file'])
        put(r['site'],'KTG',r['lon'],r['lat'],'Kazakhstan','',r['name'],r['kind'],r['commodity'],'',
            'Kazakhstan · mining plans and sample localities',r['url'],r['source_name'],file=f,locator=r['locator'],
            position='Approximate reference only. '+r['basis'])
