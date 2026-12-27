from pathlib import Path
import re,json,csv,hashlib,zipfile
from collections import Counter,defaultdict
import pyogrio as io,shapely as sh
import numpy as np
from pyproj import Transformer,CRS,Geod
D=Path(__file__).resolve().parent/'sary46'
ROOT=D.parents[2]
def pack(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def read(n):return (D/n).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def url(f):return read(f+'.url').decode().strip()
def tab(name):
    with (ROOT/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='') as fp:return list(csv.DictReader(fp))
def base(k):return '/vsizip/'+(D/(str(k)+'.zip')).resolve().as_posix()+'/'
def archive(k):return zipfile.ZipFile(D/(str(k)+'.zip'))
def gdb():return base('chu')+'sir2010-5090e_gis/KZ_Chu_Sarysu_Basin_ssCu.gdb'


from functools import lru_cache
@lru_cache(None)
def fingerprint(f):
    with (D/f).open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
@lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/f))as p:
        pg=p[n-1];txt=pg.get_textpage()
        t=' '.join(txt.get_text_bounded().split())
        txt.close();pg.close()
    return t
def ref(f,n):
    return dict(file=f,url=url(f),pdf=n,sha256=fingerprint(f),text_sha256=sha(page(f,n).encode()))
def deg(h,m,s):
    return int(h)+int(m)/60+float(str(s or '0').replace(',','.'))/3600
angle=r'(\d{2})[°º](\d{2})[’′\x27](?:(\d+(?:,\d+)?)[″”"])?'
def coords(expr,s):
    return [(deg(*m.groups()[3:]),deg(*m.groups()[:3]))for m in re.finditer(expr,s)]
def polygon(pol):
    crs=Transformer.from_crs(4326,32640,always_xy=True)
    g=sh.transform(pol,crs.transform,interleaved=False)
    if not g.is_valid:return '', '', '',sh.is_valid_reason(g)
    centre=sh.get_point(sh.maximum_inscribed_circle(g,tolerance=1),0)
    x,y=crs.transform(centre.x,centre.y,direction='INVERSE')
    assert pol.contains(sh.Point(x,y))
    return x,y,round(g.area/10000,3),'Valid ring in printed order'
def area_rows():
    a=angle
    for f,n,code,expr in [('325205.pdf',11,'L11',a+r',\s?в\.д\. '+a),('325205.pdf',42,'L42',a+r',\s?в\.д\. '+a),('193420.pdf',17,'O17',a+' сш '+a)]:
        t=page(f,n)+(' '+page(f,18)if n==17 else'')
        pts=coords(expr,t)
        assert len(pts)==(26 if n==17 else 11),(f,n,len(pts))
        g=sh.Polygon(pts)
        x,y,size,note=polygon(g)
        yield dict(id=code,vertices=len(pts),pairs=pack(pts),lon=x,lat=y,ha=size,check=note,**ref(f,n))
def points():
    areas=list(area_rows())
    raw=[('Mill Nos. 1 and 2','',0),('Mill No. 3','',0),('Balkhash mill','',0),('Nurkazgan mill','',0),('Karagaily mill','',0),
      ('Zhilandy group','Copper',94),('Zhezkazgan','Copper',278),('Sarykum','',0),('Khadzhikongan','Copper',77),
      ('Zhomart · Zhaman-Aybat','Copper',95),('Abyz','Copper | Zinc',74),('Shatyrkul','Copper',71),
      ('Sayak','Copper',70),('Konyrat','Copper | Selenium',69),('Akbastau and Kosmuryn','Copper',75),
      ('Severo-Nikolaevskoye','Zinc',266),('Sokurkoy','',0),('Zhetymshoky','',0),('Zhaisan','Copper',91)]
    notes={1:'First coordinate reads 42° N near a city at about 48° N. No latitude repair.',
      6:'One industrial area for four deposits. Separate emissions inventory lists 15 pits. Site is a group reference only.',
      7:'Deposit reference, separate from the East mine group. Compare the basin assessment and older ore outline.',
      10:'Copper. See IMC PDF 18. Manganese KAZ0161 has a different operator.',
      12:'Shatyrkul in IMC PDF 15, Shartykul in USGS. One industrial area.',
      13:'IMC PDF 15 distinguishes multiple Sayak workings. Keep the industrial site at complex level.',
      14:'Selenium is a second USGS listing. Recovery here is unverified.',
      15:'Combined industrial reference. Check name variants Kusmuryn / Kosmuryn and Aktabasu / Akbastau.',
      16:'Coordinates rounded to whole minutes. Keep separate from Nikolayevsky concentrator.',
      19:'USGS marks this inactive and reports suspension of underground work in November 2023.'}
    out=[]
    def put(i,name,material,fid,kind,note,f,n,locator,lon,lat,source_name):
        site='KQS-'+str(i)
        out.append(dict(site=site,name=name,source_name=source_name,commodity=material,
            facility=f'KAZ{fid:04d}' if fid else'',kind=kind,action='map' if material and lon else'hold',
            lon=lon,lat=lat,note=note,locator=locator,**ref(f,n)))
    for i,(name,material,fid) in enumerate(raw,1):
        n=131 if i<=6 else 132;f='283105.pdf'
        a=re.search(r'(?<!\d)'+str(i)+r'\.\s?Объект: (.*?) Расположение объекта: .*?координаты( промплощадки)?: (.*?) – МС',page(f,n))
        assert a,i
        units=re.findall(angle,a[3])
        assert len(units)==2,(i,a[3])
        lat,lon=[deg(*w)for w in units]
        kind='Mill' if i<=5 else 'Industrial site'if a[2]else'Deposit'
        note=notes.get(i,'Processing only.' if i<=5 else'No mine-level corroboration.'if not fid else 'Name, material from yearbook and region reviewed. Exact excavation unknown.')
        put(i,name,material,fid,kind,note,f,n,'Climate attachment · object '+str(i),lon,lat,a[1])
    assert '50°32′47′′с.е. 59°00′50′′' in page('268851.pdf',1)
    put(20,'Priorskoye','Copper | Zinc',73,'Project area','Open pit hearing. Compare the legacy Pulkovo position.','268851.pdf',1,'Item 4',deg(59,0,50),deg(50,32,47),'Приорское')
    assert '47°53\'02.5"N 67°29\'31.1"E' in page('218499.pdf',16)
    put(21,'East Zhezkazgan','Nonferrous ores',0,'Underground mine group','Shafts 55, 57, 73/75 and Annensky in a single reference. Part of the wider field.','218499.pdf',16,'Monitoring plan · row 1',deg(67,29,31.1),deg(47,53,2.5),'Восточно-Жезказганский')
    for i,a,name,fid,note,native in [
        (22,areas[1],'Limannoye',0,'Use PDF 42. PDF 11 repeats vertex 7 at 9. PDF 10 dates work to 2020–21.','Лиманное'),
        (23,areas[2],'50 Let Oktyabrya',72,'Underground plan. USGS reports the pit closed through 2023. See both pages of Table 1.1.','50 лет Октября')]:
        put(i,name,'Copper | Zinc',fid if a['lon']else 0,'Plan boundary',note+' '+a['check'],a['file'],a['pdf'],a['id'],a['lon'],a['lat'],native)
    return out,areas

def regional_layer():
    name=next(v for v in archive(1).namelist() if v.endswith('/KZ_prospectsCu.shp'))
    a,_,g,vs=io.raw.read(base(1)+name,encoding='CP1251')
    return name,a,sh.from_wkb(g),[dict(zip(a['fields'],row))for row in zip(*vs)]
def sites():
    out,areas=points()
    name,a,g,rows=regional_layer()
    i=224
    assert a['crs']=='EPSG:28412' and rows[i]['NAME']=='50 let Oktyabrya' and rows[i]['NUMBER0']=='M40-1812'
    x,y=Transformer.from_crs(28412,4326,always_xy=True).transform(*g[i].coords[0])
    out.append(dict(site='KQS-24',name='50 Let Oktyabrya',source_name=rows[i]['NAME'],commodity='Copper | Zinc',
        facility='KAZ0072',kind='Deposit',action='map',lon=x,lat=y,
        note='Legacy deposit point. Table 1.1 plan ring crosses itself. USGS copper inactive, zinc assumed active. Pit closed through 2023.',
        locator=name+' · row 225 · M40-1812',file='1.zip',url=url('1.zip'),pdf='',sha256=fingerprint('1.zip'),text_sha256=''))
    country=sh.union_all(sh.from_wkb(io.raw.read(D/'adm.geojson')[2]))
    for v in out:
        if v['action']=='map':assert country.contains(sh.Point(v['lon'],v['lat']))
    return dict(sites=out,boundaries=areas)
PLACEMENTS={f'KAZ{k:04d}':'KQS-'+str(v) for k,v in {
    94:6,278:7,77:9,95:10,74:11,71:12,70:13,69:14,75:15,266:16,91:19,73:20,72:24}.items()}
def register(put,links,table):
    data=sites()
    for k,v in data.items():table('Vugg-Sary-'+k+'.csv',v)
    assert PLACEMENTS=={r['facility']:r['site']for r in data['sites']if r['facility']}
    for r in data['sites']:
        if r['action']!='map':continue
        f='sary46/'+r['file'];links[f]=r['url']
        ref=r['url']+'#page='+str(r['pdf'])if r['pdf']else 'https://doi.org/10.3133/ofr20101124'
        put(r['site'],'KQS',r['lon'],r['lat'],'Kazakhstan','',r['name'],r['kind'],r['commodity'],'',
            'Kazakhstan · project and archive references',ref,r['source_name'],file=f,locator=r['locator'],
            position='Approximate reference only. '+r['note'])
