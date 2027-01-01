"""Paraguay · orders, map editions and competing coordinate evidence."""
from pathlib import Path
import csv,io,re,sys,math,json,hashlib
from collections import Counter,defaultdict
root=Path('../..')
d=Path('delta31')
def sha(b):return hashlib.sha256(b).hexdigest()
def path(k):return root/f'Vugg-Parana-{k}.csv'
def read(f):return json.loads((d/f).read_bytes())
def records(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rows(k):return records(path(k))
def table(k,a):
 s=io.StringIO(newline='')
 w=csv.DictWriter(s,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 raw=s.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv and '--sources'in sys.argv:
  if not path(k).exists()or path(k).read_bytes()!=raw:path(k).write_bytes(raw)
 else:assert path(k).read_bytes()==raw,k
urls={
 "cad.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=580&id=2019&option=com_content&view=article",
 "dep.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=816&id=2039&option=com_content&view=article",
 "dash.json": "https://www.arcgis.com/sharing/rest/content/items/41261a6ed36643408f61d70f3d998662/data?f=json",
 "dashm.json": "https://www.arcgis.com/sharing/rest/content/items/41261a6ed36643408f61d70f3d998662?f=json",
 "march.kmz": "https://minasyenergia.mopc.gov.py/images/CatastroCanteras/2025/Canteras%20habilitadas/marzo/Canteras%20habilitadas.kmz",
 "march.rar": "https://minasyenergia.mopc.gov.py/images/CatastroCanteras/2025/Canteras%20habilitadas/marzo/Canteras%20habilitadas.rar",
 "serv.json": "https://services5.arcgis.com/LSvRaxOMGSmUKhcq/arcgis/rest/services/Canteras_H27_01/FeatureServer/0?f=json",
 "current.json": "https://services5.arcgis.com/LSvRaxOMGSmUKhcq/arcgis/rest/services/Canteras_H27_01/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=json",
 "ids.json": "https://services5.arcgis.com/LSvRaxOMGSmUKhcq/arcgis/rest/services/Canteras_H27_01/FeatureServer/0/query?where=1%3D1&returnIdsOnly=true&f=json",
 "serviceItem.json": "https://www.arcgis.com/sharing/rest/content/items/b6ec66b50ce743c5b26f2f3017abc4c0?f=json",
 "native.json": "https://services5.arcgis.com/LSvRaxOMGSmUKhcq/arcgis/rest/services/Canteras_H27_01/FeatureServer/0/query?where=1%3D1&outFields=*&f=json",
 "dept.json": "https://services5.arcgis.com/LSvRaxOMGSmUKhcq/arcgis/rest/services/Departamentos_del_Paraguay/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson",
 "deptm.json": "https://services5.arcgis.com/LSvRaxOMGSmUKhcq/arcgis/rest/services/Departamentos_del_Paraguay/FeatureServer/0?f=json",
 "caps.xml": "https://geonode.ine.gov.py/geoserver/ows?service=WFS&version=1.0.0&request=GetCapabilities",
 "ineDept.json": "https://geonode.ine.gov.py/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=geonode%3ADepartamentos_Paraguay_INE_2022&outputFormat=application%2Fjson&srsName=EPSG%3A32721",
 "ineDistrict.json": "https://geonode.ine.gov.py/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=geonode%3ADistritos_Paraguay_INE_2022&outputFormat=application%2Fjson&srsName=EPSG%3A32721",
 "ine.html": "https://www.ine.gov.py/microdatos/cartografia-digital-2022.php",
 "dis.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=1817&option=com_content&view=article",
 "distr.html": "https://geonode.ine.gov.py/catalogue/csw_to_extra_format/fa775300-fe68-472d-9d75-e87594c2b093/distritos.html",
 "map.json": "https://www.arcgis.com/sharing/rest/content/items/58ca4afb4bce401e93264e55521f23bf/data?f=json",
 "mapm.json": "https://www.arcgis.com/sharing/rest/content/items/58ca4afb4bce401e93264e55521f23bf?f=json",
 "dis20.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2021&option=com_content&view=article",
 "dis21.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2060&option=com_content&view=article",
 "dis22.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2102&option=com_content&view=article",
 "dis23.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2147&option=com_content&view=article",
 "dis24.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2219&option=com_content&view=article",
 "dis25.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2317&option=com_content&view=article",
 "dis26.html": "https://minasyenergia.mopc.gov.py/index.php?Itemid=776&id=2371&option=com_content&view=article",
 "gom.pdf": "https://eprints.whiterose.ac.uk/id/eprint/129313/1/Gomes-accepted%20version.pdf"
}
manual="""20-055|447342 7229569|Basalto|Villa Hayes|446819 7229210
20-054|740208 7168338|Basalto|Presidente Franco|740769 7168366
20-053|470176 7239430|Arenisca|Arroyos y Esteros|473579 7226827
20-042|482902 7101951|Riolita|Caapucú|483407 7101801
20-041|566063 6997032|Basalto|Coronel Bogado|567013 6999116
20-036|486197 7157735|Puzolana|Paraguarí|
20-033|707259 7241404|Basalto|San Alberto|
20-031|491550 7005032|Basalto|San Ignacio|
20-024|482879 7183919|Conglomerado|Pirayú|
20-021|633349 7432283|Basalto|Capitán Bado|
20-018|733392 7323792|Basalto|Francisco Caballero Álvarez|
20-017|581059 7179970|Arenisca|Emboscada|
20-016|655654 7047745|Fonolita|Ybytymí|
20-015|581059 7179970|Basalto|Caaguazú|
20-014|494528 7140725|Puzolana|Acahay|
20-013|608652 7232147|Basalto|Yhú|
20-012|447076.98 7230100.01|Basalto|Benjamín Aceval|
20-011|659292 7055101|Basalto|Edelira|
20-010|722079 7183312|Diabasa|Minga Guazú|
20-009|655450 7047280|Material pétreo|Itapúa Poty|
20-008|449243 7166490|Arenisca|Nueva Italia|
20-007|608925 7493351|Basalto|Pedro Juan Caballero|
21-033|662114 7301047|Basalto|Curuguaty|
21-026|600981 7263791|Basalto|Capiibary|
21-024|448441 7225667|Basalto|Villa Hayes|
21-023|729998 7208532|Basalto|Santa Fe del Paraná|
21-018|692322 7263277|Basalto|Itakyry|
21-003|474480 7158056|Puzolana|Carapeguá|473557 7154517
22-050|719232 7176403|Basalto|Minga Guazú|
22-046|632840 7316128|Basalto|Curuguaty|
22-031|401722 7553924|Caliza|San Lázaro|
22-019|726294 7218065|Basalto|Santa Fe del Paraná|
22-010|466128 7173148|Arenisca|Itá|
22-008|454575 7483875|Caliza|San Alfredo|
23-055|571103 7302057|Basalto|Guayaibí|
23-040|591835 7139737|Basalto|Independencia|
23-024|565252 7265249|Basalto|San Estanislao|
23-021|566838 7262817|Basalto|San Estanislao|
23-020|551529 7273923|Basalto|San Estanislao|
23-006|568814 7281885|Diabasa|San Estanislao|
23-003|589960 7130105|Basalto|José Fassardi|
23-002|588722 7147631|Basalto|Colonia Independencia|
23-001|446444 7233473|Basalto|Benjamín Aceval|
24-047|442980 7226968|Basalto|Villa Hayes|
24-046|604205 6979829|Basalto|San Juan del Paraná|
24-005|578397 7292819|Basalto|San Estanislao|
25-038|441647 7162483|Conglomerado|Villeta|
25-010|680410 7092013|Basalto|San Rafael del Paraná|
26-056|404065 7542989|Caliza|San Lázaro|
26-055|403987 7543793|Caliza|San Lázaro|
26-042|403755 7542337|Caliza|San Lázaro|
26-011|441791 7162545|Conglomerado|Villeta|
26-002|661200 7166214|Diabasa|Juan E. O'Leary|
26-001|404203 7543654|Caliza|San Lázaro|"""
special={
 '062/2026':(565561,7264868),'061/2026':(483070,7185191),'026/2023':(496082,7160342),
 '025/2024':(402447.23,7554487.47),'039/2026':(463082,7220336),'043/2022':(734805,758770),
 '056/2020':(671531,7168341),'002/2020':(571103,7302057),'030/2021':(733392,7323792),
 '035/2020':(594226.17,7255321.66),'052/2020':(620835.78,7406124.27)}
hand={'008/2025','030/2023','045/2022','003/2026','044/2026','060/2026','023/2020','032/2025','027/2025','037/2023','046/2023','038/2026','024/2025','014/2026','023/2025','012/2025','058/2026','068/2026','067/2026','070/2026','047/2026','021/2025','005/2025','018/2022','013/2022','008/2023','040/2026'}
access={'044/2020':(720904,7311687),'048/2020':(643313,7013407),'049/2020':(426930,7150985),'051/2020':(458272,7166806),'052/2020':(620425.44,7405928.38),'056/2020':(673033,7068995),'002/2021':(589866,7130714),'005/2021':(660552,7129282),'007/2021':(618214,6984223),'019/2021':(408920,7536719)}
notes={
 '062/2026':'The signed renewal identifies register 86 and transposes the first two grid digits relative to the service. Only the signed point lands in San Estanislao.',
 '061/2026':'The order prints 483070 where the service gives 487030. Only the signed easting places the point in Pirayú.',
 '006/2022':'This order is for register 235, Minga Guazú. Compare the second 006 citation at Pirayú with 007.',
 '007/2022':'Both editions cite 006. Order 007 matches the material, point and date on PDF 1, register 352 on PDF 2 and conditional grant on PDF 3.',
 '028/2021':'The KMZ link opens 038 instead. The printed order field, annual index, material and position support 028.',
 '036/2024':'The KMZ link opens 037 instead. Use the distinct annual entry for 036.',
 '002/2020':'The map gives a 2023 date with the 2020 number. Both signed orders at Santo Domingo give this same northing, 75 m south of the map. The original date is 6 January 2020.',
 '055/2023':'The renewal explicitly names 292 and agrees with the 2023 map date and the 2020 signed point. The two documents give different parcel numbers.',
 '044/2022':'The scan confirms the published pair and register 364, but the point falls in Villeta, far from Villa Hayes. The source itself conflicts.',
 '034/2020':'This is basalt from construction excavation at Aña Cuá. The register says Misiones. The signed location names San Cosme y Damián, which the census places in Itapúa.',
 '039/2023':'The map says basalt. The order identifies diabase, register 297 and the same parcel and pair as 010/2020. Retain both material readings.',
 '023/2020':'The map lists basalt and diabase. The permit specifies basalt. Condition follow-up in 032/2021.',
 '030/2021':'The signed easting and northing repeat 018/2020. The parcel references differ. Do not merge the two grants.',
 '043/2022':'The signed northing appears to contain six digits. No missing digit was inserted.',
 '056/2020':'The signed centre lies about 99 km from the map position. The separate access point is near the map but cannot establish the extraction centre.',
 '019/2021':'The document specifies access to the property. The point is not established as the extraction centre.',
 '005/2023':'The opening recital calls this the centre. A later paragraph on the same page discusses revised access coordinates.',
 '017/2020':'The order repeats the coordinates of 015/2020 in a different district with a different material.',
 '015/2020':'017/2020 repeats this pair. Only this district is consistent with the census.',
 '013/2022':'Original parcel 850. Check 011/2026 and 040/2026 for two subsequent references to register 354.',
 '011/2026':'Names 013/2022 and register 354. The centre changed while parcel 850 persisted.',
 '040/2026':'Names 011/2026 and register 354. The same parcel and point recur. The three grants are separate evidence of a continuing authorization history.',
 '042/2026':'The renewal cites register 376 and 008/2023. The coordinates are close but distinct.'}
follow={'024/2021':'035/2023','006/2023':'069/2023','024/2023':'031/2024','051/2020':'022/2025'}
aliases={'PDTEFRANCO':'PRESIDENTEFRANCO','JUANMFRUTOS':'DRJUANMANUELFRUTOS','TOMASRPEREIRA':'TOMASROMEROPEREIRA',
 'FRANCISCOCABALLEROA':'FRANCISCOCABALLEROALVAREZ','CURUGUATY':'VILLACURUGUATY','CECILIOBAEZ':'DRCECILIOBAEZ','COLONIAINDEPENDENCIA':'INDEPENDENCIA',
 'LAPALOMA':'LAPALOMADELESPIRITUSANTO','CARLOSALOPEZ':'CARLOSANTONIOLOPEZ','MAURICIOJOSETROCHE':'CAPITANMAURICIOJOSETROCHE',
 'DMIRALA':'DOMINGOMARTINEZDEIRALA','MCALFRANCISCOSLOPEZ':'MARISCALFRANCISCOSOLANOLOPEZ'}
def key(k):return 'PYC-'+k[-4:]+'-'+k[:3]
def cd(x):return str(int(x))if float(x).is_integer()else str(float(x))
def digest(p):return sha(p.read_bytes())
def generate():
 import fitz
 from collections import Counter,defaultdict
 import pyogrio.raw as raw,shapely as sh,datetime as dt,zipfile,math,unicodedata as ud,re
 from lxml import html,etree
 day=lambda t:dt.datetime.fromtimestamp(t/1000,dt.timezone.utc).date().isoformat()if t else''
 p=next(d.rglob('*.shp'))
 meta,ids,shapes,w=raw.read(p)
 v=read('native.json')['features']
 a=[dict(zip(meta['fields'],t))for t in zip(*w)]
 b=[r['attributes']for r in v]
 norm=lambda t:''.join(ch for ch in ud.normalize('NFD',t.upper())if 'A'<=ch<='Z')
 import pyproj as pp
 from shapely.geometry import shape
 areas={norm(s['properties']['DPTO_DESC']):shape(s['geometry'])for s in read('dept.json')['features']}
 for g in areas.values():sh.prepare(g)
 xy=pp.Transformer.from_crs(32721,4326,always_xy=True).transform
 oid=lambda r:int(next(iter(r.values())))
 old=lambda r:int(r[next(iter(a[0]))])
 new=lambda r:r['Nro__Regis']
 pt=lambda r:(r['X'],r['Y'])
 def inside(r):return [k for k,v in areas.items()if v.contains(sh.Point(*xy(*pt(r))))]
 def orders():
  import urllib.parse
  out=[]
  for year in range(20,27):
   file=f'dis{year}.html'
   h=html.fromstring((d/file).read_text('utf8',errors='replace'))
   for t in h.xpath('//tr'):
    links=[u.get('href')for u in t.xpath('./td//a[@href]')if '.pdf' in u.get('href').lower()and 'disposici'in u.get('href').lower()]
    if len(links)!=1:continue
    url=urllib.parse.urljoin('https://minasyenergia.mopc.gov.py/',links[0].strip().replace(' ','%20'))
    text=' '.join(t.text_content().split())
    no=re.search(r'([0-9]{1,3})\s*[/–-]\s*(20[12]\d)',text[:50])
    out.append([file,int(no[1])if no else 0, text,url])
  return out
 def orderkey(f,j):return f'{j:03}/20{f[3:5]}'
 needed={v['Disposici']for v in b}|{list(v.values())[7]for v in a}
 def pname(k):return 'd'+k[-2:]+'_'+k[:3]+'.pdf'
 O={orderkey(f,j):(t,url) for f,j,t,url in orders()}
 def orders_list():
  applied={}
  for i,r in enumerate(a):
   k='007/2022'if old(r)==352 else list(r.values())[7]
   applied[k]=(i,r)
  assert len(applied)==141
  result=[]
  for t in b:
   k='007/2022'if new(t)==352 else t['Disposici'];i,r=applied.pop(k,('',None))
   if r:
    assert old(r)==new(t)and pt(r)==pt(t)and all(t[j]==r[j] for j in ('Material','Distrito','Departamen'))and day(t['Fecha_de_D'])==str(r['Fecha__Dis'])and day(t['Vigencia'])==str(r['Vigencia'])
   result.append((new(t),k,i,t['OBJECTID'],t))
  for k,(i,r) in applied.items():result.append((old(r),k,i,'',r))
  return result
 zones=[(r['properties'],shape(r['geometry']))for r in read('ineDistrict.json')['features']]
 for p,g in zones:sh.prepare(g)
 def actual(e,n):return [q for q,g in zones if g.contains(sh.Point(e,n))]
 def tags(m):return [(v['CLAVE'],v['DIST_DESC_'])for v in m]
 assert len(orders())==len(O)==373
 assert '41261a6ed36643408f61d70f3d998662'in (d/'cad.html').read_text('utf8')
 assert read('mapm.json')['id']in json.dumps(read('dash.json'))and read('map.json')['operationalLayers'][1]['itemId']==read('serviceItem.json')['id']
 assert read('native.json')['spatialReference']['wkid']==32721 and read('current.json')['spatialReference']['wkid']==4326
 assert meta['crs']=='EPSG:32721'and next((d/'Canteras Habilitadas').glob('*.kmz')).read_bytes()==(d/'march.kmz').read_bytes()
 assert len(zones)==263 and all(z.is_valid for _,z in zones)
 assert all(read(k+'.json')['crs']['properties']['name'].endswith('::32721') for k in ('ineDistrict','ineDept'))
 dep={r['properties']['DPTO']:shape(r['geometry'])for r in read('ineDept.json')['features']}
 assert len(dep)==len(areas)==18
 for z in dep.values():sh.prepare(z)
 with zipfile.ZipFile(d/'march.kmz')as z:
  ps=etree.fromstring(z.read('doc.kml')).xpath('//*[local-name()="Placemark"]')
 assert len(ps)==len(a)==141
 for i,(pm,t,g)in enumerate(zip(ps,a,shapes,strict=True)):
  tr=html.fromstring(pm.xpath('./*[local-name()="description"]')[0].text).xpath('//tr')
  attr={v0[0]:v0[1]for line in tr if len(v0:=[' '.join(f.text_content().strip().split())for f in line.xpath('./td')])==2}
  assert attr.pop('FID')==str(i)and set(t)==set(attr)
  for k,val in t.items():
   expect=cd(val)if k in ('X','Y',list(t)[0])else '/'.join(str(val).split('-')[::-1])if k in ('Fecha__Dis','Vigencia')else' '.join(val.split())
   assert expect==attr[k],(i,k)
  assert sh.from_wkb(g).distance(sh.Point(*pt(t)))<.01
  kk=pm.xpath('.//*[local-name()="coordinates"]')[0].text
  assert math.dist(xy(*pt(t)),[float(x)for x in kk.split(',')[:2]])<1e-8
 angular={r['attributes']['OBJECTID']:r for r in read('current.json')['features']}
 assert set(angular)==set(read('ids.json')['objectIds'])=={r['OBJECTID']for r in b} and len(b)==len(angular)==128
 for r in v:
  t=r['attributes'];e0=angular[t['OBJECTID']]
  assert t==e0['attributes']
  assert math.dist(pt(t),[r['geometry'][k]for k in ('x','y')])<.00001
  assert math.dist(xy(*pt(t)),[e0['geometry'][k]for k in ('x','y')])<1e-8
 grants={k for k,(s,u)in O.items()if re.match('.*?SE (OTORGA|APRUEBA) ',s[:56])}
 extra={}
 for l in manual.splitlines():
  f,coords,m,place,gate=l.split('|')
  k=f[3:]+'/20'+f[:2]
  extra[k]=(place,m,tuple(map(float,coords.split())))
  if gate:access[k]=tuple(map(float,gate.split()))
 core={k:(n,i,j,t)for n,k,i,j,t in orders_list()}
 assert len(core)==198 and grants==set(core)|set(extra)and not set(core)&set(extra)
 # The 292 row combines two editions of one permit. Show the map beside the dated 2023 renewal.
 n,i,j,t=core.pop('002/2020')
 assert n==292 and str(t['Fecha__Dis'])=='2023-10-27'
 core['055/2023']=(n,i,j,t)
 extra['002/2020']=extra.pop('055/2023')
 trial=[];acts=[];sites=[];ledgers=[];pdfs={}
 for k,(caption,url)in sorted(O.items(),key=lambda z:(z[0][-4:],z[0][:3])):
  verb=re.search(r'SE (\w+)',caption)[1];file=pname(k)if verb!='RECHAZA'else''
  if file:
   pdfs[file]=url
   with fitz.open(d/file)as pdf:
    page=pdf[0].get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False)
    ledgers.append(dict(file=file,page=1,engine=fitz.VersionBind,width=page.width,height=page.height,sha256=sha(page.samples)))
  acts.append(dict(key=key(k),order=k,verb=verb,grant=int(k in grants),caption_sha=sha(caption.encode()),index='dis'+k[-2:]+'.html',file=file,url=url))
  if k not in grants:continue
  register=fid=oid0=asprinted=east=north=issued=end=dept=kmz=reported=rel=''
  note=notes.get(k,'')
  if k in core:
   register,fid,oid0,t=core[k]
   mat=t['Material'];place=t['Distrito'];dept=t['Departamen']
   asprinted=t['Disposici']if oid0 else list(t.values())[7]
   kmz=a[fid]['URL_Disp_']if fid!=''else''
   issued=day(t['Fecha_de_D'])if oid0 else str(t['Fecha__Dis'])
   end=day(t['Vigencia'])if oid0 else str(t['Vigencia'])
   east,north=map(cd,pt(t))
   printed=(571103,7302057)if k=='055/2023'else special.get(k,tuple(map(float,pt(t))))
   reported=actual(*pt(t))[0]['DIST_DESC_']
   rel=round(math.dist(printed,pt(t)),3)if k!='043/2022'else''
   check='Visual'if k in special or k in hand or k in ('055/2023','007/2022','044/2022','019/2021','039/2023','034/2020') or k in access else'OCR screen'
   scan=(d/'ocr'/file).with_suffix('.txt')
   if check=='OCR screen' :
    assert scan.is_file(),f'Missing local OCR for {k}. See --ocr.'
    digits=lambda s:re.sub('[^0-9]','',s)
    assert digits(east+north)in digits(scan.read_text('utf8')),k
  else:
   place,mat,printed=extra[k];check='Visual'
   register={'002/2020':292,'011/2026':354,'042/2026':376,'055/2026':391,'056/2026':395}.get(k,'')
  x,y=printed
  found=actual(x,y);assert len(found)<=1
  code='';district='';province='';distance='';lon=lat='';municipality='No district';minister=''
  if found:
   z=found[0];code=z['CLAVE'];district=z['DIST_DESC_'];province=z['DPTO_DESC']
   point=sh.Point(x,y)
   distshape=next(g for t0,g in zones if t0['CLAVE']==code)
   distance=round(point.distance(distshape.boundary),2)
   assert dep[z['DPTO']].contains(point)
   lon,lat=[round(u,7)for u in xy(x,y)]
   minister=' '.join(g for g,z0 in areas.items()if z0.contains(sh.Point(lon,lat)))
   municipality='Matches'if norm(place)==norm(district)else'Expanded'if aliases.get(norm(place))==norm(district)else'Different label'
  hold=''
  if k in ('026/2023','025/2024','039/2026','056/2020'):hold='Competing coordinates'
  if k=='043/2022':hold='Incomplete northing'
  if k=='044/2022':hold='Department conflict'
  if k in extra and municipality=='Different label':hold='Order-only district unresolved'
  if not found and not hold:hold='No census interior'
  # No unsourced change. A small fractional difference retains the GIS point.
  if k in core and rel!=''and 0<rel<1:lon,lat=[round(u,7)for u in xy(float(east),float(north))]
  if k in ('061/2026','062/2026','055/2023','030/2021'):assert code=={'061/2026':'0909','062/2026':'0208','055/2023':'0216','030/2021':'1407'}[k]
  if k in follow:status='Later cancellation'if k=='051/2020'else'Later revocation'
  else:status='Renewal recorded'if 'RENOV'in caption else'Permit recorded'
  product='Diabasa'if k=='039/2023'else'Basalto'if k=='023/2020'else mat
  gate=access.get(k)
  mode='Access only'if k=='019/2021'else'Printed point'if k not in core or rel else'Register point'
  if k in core and rel!=''and 0<rel<1:mode='Register within 1 m'
  if k=='043/2022':mode='No usable printed point'
  if k=='005/2023':mode='Centre and access wording'
  sites.append(dict(key=key(k),order=k,reg=register,march_fid=fid,service_id=oid0,map_order=asprinted,issued=issued,valid_to=end,place=place,department=dept,
   material=product,listed_material=mat if k in core else'',status=status,follow=follow.get(k,''),hold=hold,mode=mode,reading=check,
   map_e=east,map_n=north,map_in=reported,print_e=cd(x),print_n=cd(y),gap_m=rel,access=' '.join(map(cd,gate))if gate else'',access_gap_m=round(math.dist(gate,printed),2)if gate else'',
   census_code=code,district=district,province=province,edge_m=distance,vmme=minister,comparison=municipality,lon=lon,lat=lat,note=note,
   pdf=file,url=url+'#page=1',map_link=kmz))
 table('orders',acts);table('sites',sites);table('pages',ledgers)
 table('sources',[dict(file=f,sha256=digest(d/f),bytes=(d/f).stat().st_size,url=u)for f,u in {**urls,**pdfs}.items()])
 print(len(grants),Counter(t['hold']for t in sites),Counter(t['reading']for t in sites))
english={'Basalto':'Basalt','Caliza':'Limestone','Arenisca':'Sandstone','Calcareo':'Calcareous material','Arcilla':'Clay','Granito':'Granite','Diabasa':'Diabase','Riolita':'Rhyolite','Puzolana':'Pozzolan','Conglomerado':'Conglomerate','Lutita':'Mudrock','Sienita':'Syenite','Cuarcita':'Quartzite','Marga':'Marl','Senodiorita':'Senodiorita','Arena':'Sand','Serpentinita':'Serpentinite','Terroso':'Earth material','Essexita/Fonolita':'Essexite / phonolite','Ripio':'Gravel','Shonkinita / Sienitoide':'Shonkinite / syenitoid','Riodacita':'Rhyodacite','Arenisca Conglomerádica':'Conglomeratic sandstone','Fonolita':'Phonolite','Material pétreo':'Stone'}
def mapped(r):
 title=r['place']+' · VMME '+r['order']
 status=r['status']+' · '+r['order'][-4:]+' · operation unverified'
 terms=r['material']
 if r['listed_material']and terms!=r['listed_material']:terms+=' · map '+r['listed_material']
 return title,status,english[r['material']],terms
def register(put,links):
 for r in rows('sources'):
  if r['file']!='gom.pdf':links['delta31/'+r['file']]=r['url']
 for r in rows('sites'):
  if r['hold']:continue
  name,status,product,terms=mapped(r)
  loc='VMME '+r['order']+' · PDF 1 · Visto'
  pos=r['mode']+'. Census district '+r['district']+'. '+r['note']
  if r['follow']:pos+=' See '+r['follow']+'.'
  put(r['key'],'PYC',float(r['lon']),float(r['lat']),'Paraguay',r['department']or r['province'],name,status,product,'','Quarry permit',r['url'],terms,
      file='delta31/'+r['pdf'],locator=loc,position=pos.strip(),dated='VMME · '+r['order'])
# Directed only by calendar year and order number. A relation never removes a grant.
cases={
 ('013/2022','011/2026'):('Cited predecessor','011 names 013 and register 354. Finca 850 persists across the shift. Only the earlier recital specifies padrón 7580.'),
 ('011/2026','040/2026'):('Cited predecessor','040 names 011 and register 354. Finca 850 and the point persist.'),
 ('013/2022','040/2026'):('Through 011/2026','Follow the two separate citations via 011. Same parcel and register throughout.'),
 ('008/2023','042/2026'):('Cited predecessor','042 names 008 and register 376. Both points retained.'),
 ('018/2022','005/2025'):('Cited predecessor','005 names 018 and register 313. Finca 2437 and padrón 3036 give way to 2163 and 2646. Both locations coexist in both editions.'),
 ('023/2020','038/2026'):('Through 032/2021','038 calls for diabase and cites 032/2021 for register 306. That order cites 023/2020 on p1 and confirms a five-year term for basalt on p2.'),
 ('032/2020','024/2025'):('Cited predecessor','024 names 032 and register 188. New fractional UTM pair.'),
 ('043/2020','014/2026'):('Cited predecessor','014 names 043 and register 111. Compare the district labels with Itacuá.'),
 ('052/2020','023/2025'):('Cited predecessor','023 names 052 and register 325. The centre changes by hundreds of metres.'),
 ('056/2020','027/2025'):('Cited predecessor','027 names 056 and register 168. Both give finca 3540 and padrón 2908. The new centre is 101.5 m from the old GIS point. The 2020 centre remains disputed.'),
 ('007/2021','012/2025'):('Cited predecessor','012 names 007 and register 185. The 2025 recitals cover several parcels.'),
 ('035/2022','047/2026'):('Cited predecessor','047 names 035 and register 137. Compare the district labels with Independencia.'),
 ('036/2023','021/2025'):('Cited predecessor','021 names 036 and register 390. Census labels both points Independencia.'),
 ('037/2023','055/2026'):('Register and parcel','Register 391 and finca 52 with identical points. Several quarry orders share this finca.'),
 ('046/2023','056/2026'):('Register and parcel','Register 395, finca 52 and padrón 65. The 2023 order mentions two fractions. Sharing a parcel cannot locate a face.'),
 ('002/2020','055/2023'):('Mixed map citation','Register 292. The 2020 number and the 2023 date appear together in the archive. Both orders support the same point but cite different parcels.'),
 ('010/2020','039/2023'):('Shared parcel','Finca 2895 and padrón 2825. Both orders name diabase.'),
 ('018/2020','030/2021'):('Different parcels','Coincident coordinates are insufficient for identity.'),
 ('015/2020','017/2020'):('Material and district conflict','Only 015 agrees with the district. No location transferred.')}
def pairs(a):
 import itertools
 pts={t['order']:(float(t['print_e']),float(t['print_n']))for t in a}
 out=[]
 for x,y in itertools.combinations(a,2):
  i=x['order'];j=y['order'];reg=x['reg']if x['reg']==y['reg']else''
  gap=math.dist(pts[i],pts[j])
  if '043/2022'in (i,j):continue
  if (i,j)not in cases and not reg and gap>250:continue
  why,note=cases.get((i,j),('Register match'if reg else'Same point'if gap==0 else'Within 250 m','Identity unresolved. Compare both orders and the cadastral parcels.'))
  out.append(dict(key=i.replace('/20','-')+'_'+j.replace('/20','-'),a=x['key'],b=y['key'],basis=why,reg=reg,
   separation_m=round(gap,3),same_material=int(x['material']==y['material']),hold=x['hold']or y['hold'],note=note,first=x['url'],second=y['url']))
 assert len([t for t in out if (t['a'],t['b'])in {(key(i),key(j))for i,j in cases}])==len(cases)
 return out

def ocr():
 """Optional local Windows pass. Store only recognized digits. Never ship OCR, owners or scans."""
 import asyncio,fitz
 sys.path.insert(0,str(d/'ocr_runtime'))
 from winrt.windows.media.ocr import OcrEngine
 from winrt.windows.storage import StorageFile,FileAccessMode
 from winrt.windows.graphics.imaging import BitmapDecoder,BitmapPixelFormat,BitmapAlphaMode
 engine=OcrEngine.try_create_from_user_profile_languages()
 async def one(pdf):
  target=d/'ocr'/(pdf.stem+'-review.png')
  with fitz.open(pdf)as doc:
   page=doc[0];w,h=page.rect.width,page.rect.height
   page.get_pixmap(clip=fitz.Rect(w*.12,h*.16,w*.955,h*.71),dpi=214).save(target)
  try:
   f=await StorageFile.get_file_from_path_async(str(target.resolve()))
   stream=await f.open_async(FileAccessMode.READ)
   try:
    decoder=await BitmapDecoder.create_async(stream)
    bmp=await decoder.get_software_bitmap_converted_async(BitmapPixelFormat.BGRA8,BitmapAlphaMode.PREMULTIPLIED)
    try:
     result=await engine.recognize_async(bmp)
     text=''.join(line.text for line in result.lines)
     (d/'ocr'/(pdf.stem+'.txt')).write_text(re.sub('[^0-9]','',text),'utf8')
    finally:bmp.close()
   finally:stream.close()
  finally:target.unlink()
 async def run():
  for row in rows('sites'):
   if row['reading']=='OCR screen':await one(d/row['pdf'])
 (d/'ocr').mkdir(exist_ok=True)
 asyncio.run(run())

def controls():
 # Compare workings, keeping the two stockworks in different pits separate.
 full=records(root/'Vugg-Langdon-pit.csv')
 cells=records(root/'Vugg-Langdon-spectrum.csv')
 source=records(root/'Vugg-Bukuka-trace.csv')[1:15]
 out=[]
 for t,label in zip(full,source,strict=True):
  a=set(t['marked'].split())
  assert a=={r['row']for r in cells if r['column']==t['column']and r['mark']=='1'}
  assert t['sample']==label['item'] and t['group']==label['evidence']
  others=[u for u in full if u!=t]
  gap=lambda u:len(a^set(u['marked'].split()))
  same=[u for u in others if u['group']==t['group']]
  near=min(map(gap,others))
  there=min(gap(u)for u in others if u not in same)
  here=min(map(gap,same),default=None)
  kind='Singleton'if here is None else'Tie'if here==there else'Within working'if here<there else'Other working'
  out.append(dict(key='C'+t['column'],sample=t['sample'],working=t['group'],marks=t['marked'],within=here if same else'',outside=there,
   gap=near,nearest=' '.join('C'+u['column']for u in others if gap(u)==near),result=kind,url=label['page_url'],sha256=label['pdf_sha256']))
 return out

def pack():
 data={k:rows(k)for k in 'sites orders links thermal veins cells tests growth marks axes controls'.split()}
 data['urls']={s['file']:s['url']for s in rows('sources')}
 return data
def audit():
 import parana_studies as study
 data=pack()
 for k,n in dict(sites=252,orders=373,links=56,thermal=34,veins=13,cells=65,tests=6,growth=13,marks=195,axes=6,controls=14).items():
  assert len(data[k])==len({r['key']for r in data[k]})==n,k
 assert len(rows('pages'))==262 and len(rows('study'))==27 and len(data['urls'])==291
 for t in rows('sources'):
  p=d/t['file']
  if '--sources'in sys.argv or p.exists():
   assert sha(p.read_bytes())==t['sha256']and p.stat().st_size==int(t['bytes']),p
 q=data['sites'];a=[t for t in q if not t['hold']]
 assert len(a)==235 and len({(r['lon'],r['lat'])for r in a})==223
 assert {t['key']for t in q}=={t['key']for t in data['orders']if t['grant']=='1'}
 assert {t['pdf']for t in q}=={t['file']for t in data['orders']if t['grant']=='1'}
 assert sum(t['march_fid']!=''for t in q)==141 and sum(t['service_id']!=''for t in q)==128
 assert sum(t['service_id']!=''and t['march_fid']!=''for t in q)==71
 assert sum(t['comparison']=='Different label'for t in a)==21 and sum(bool(t['follow'])for t in q)==4
 assert {t['order']for t in a if float(t['gap_m']or 0)>1}=={'030/2021','055/2023','061/2026','062/2026'}
 assert [{k:str(v)for k,v in w.items()}for w in pairs(q)]==data['links']
 assert [{k:str(v)for k,v in w.items()}for w in controls()]==data['controls']
 assert Counter(u['result']for u in data['controls'])=={'Other working':7,'Tie':1,'Singleton':4,'Within working':2}
 assert [u['key']for u in data['controls']if u['outside']=='0']==['C1','C2','C5','C10']
 assert len(rows('excluded'))==45
 assert sum(int(t['n'])for t in data['thermal'])==146
 assert [{k:str(v)for k,v in w.items()}for w in study.test(data['thermal'])]==data['tests']
 assert [(t['most_CO2'],t['hottest_CO2_group'])for t in data['tests']if t['key']in ('Vp1','Vmi')]==[('FIA-12','FIA-13'),('FIA-20','FIA-21')]
 assert {t['vein']for t in data['cells']if t['mass_ratio_Na']=='<LOD'}=={'Vmi','Vp2'}
 assert {t['vein']for t in data['veins']if t['laser']}=={t['vein']for t in data['cells']}==set(study.context)-{'Vb'}
 assert sum(bool(t['n'])for t in data['cells'])==63
 for m in data['marks']:
  panel,=[v for v in data['axes']if v['key']==m['panel']]
  assert float(m['drift_px'])<=.65
  for k in 'xy':
   vals=['p'+k+'1',k+'1','p'+k+'2',k+'2']
   assert abs(study.val(float(m[k+'_px']),*(float(panel[z])for z in vals))-float(m[k+'_over_Na']))<float(panel[k+'_2px'])*.001+5.01e-7
   assert m[k]==panel[k]and any(t['key']==m['vein']+'-'+m[k] and t['n']for t in data['cells'])
 p=root/'Vugg-Parana.json'
 if '--sources'in sys.argv and '--write'in sys.argv:p.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(p.read_bytes())==data
 print('Paraná · 373 orders, 252 grants, 56 comparisons, 34 assemblages, 65 element summaries, 195 paired plot readings')
def verify(data,records,manifest,original):
 audit()
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Parana*')if p.suffix in ('.csv','.json')}==manifest['parana_audits']
 published=[t for t in rows('sites')if not t['hold']]
 assert {k for k in records if k.startswith('PYC-')}=={t['key']for t in published}
 for t in published:
  k=t['key'];m=records[k];v=data['regional'][k]
  name,status,product,terms=mapped(t)
  assert m[:5]==[float(t['lon']),float(t['lat']),name,'Paraguay',product],(k,m[:5])
  assert v['source']=='PYC'and v['url']==t['url']
 w,=[r for r in data['world']if r['code']=='PY']
 assert (w['public_records'],w['point_records'])==(260,266)
if __name__=='__main__':
 if '--sources'in sys.argv:
  import parana_studies as study
  if '--ocr'in sys.argv:ocr()
  generate();table('links',pairs(rows('sites')))
  study.analysis(d,table,sha,urls);table('controls',controls())
 audit()