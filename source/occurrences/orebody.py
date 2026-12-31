"""Colombia · source-level comparisons. Run in source/occurrences. See Vugg-Orebody.md."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,io,json,math,sys,unicodedata,re,hashlib,subprocess
from yukon import blob,sha,table
from rift import spatial
from functools import lru_cache
from decimal import Decimal
root=Path('../..')
d=Path('lode117')
def read(k):return table('Orebody-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Orebody-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return json.loads((d/'urls.json').read_bytes())if (d/'urls.json').exists()else {Path(t['file']).name:t['url']for t in read('sources')}
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def raw(file):
 with (d/file).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def clean(s):return ' '.join(str(s).split())if s is not None else ''
def fingerprint(a):return sha(json.dumps(a,separators=(',',':'),ensure_ascii=False,default=str).encode())
@lru_cache(None)
def norm(t):
 return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFD',clean(t).upper()))
fas=['fir']+['co'+str(i)for i in range(500,6797,500)]
prior=['newold']+['old'+str(i)for i in range(2000,10758,2000)]
def split(s):return [v.strip()for v in re.split(r',\s*(?![^()]*\))',s)]
def terms():
 a={}
 metals='Aluminium|Antimony|Zirconium|Copper|Chromium|Tin|Iron|Manganese|Mercury|Molybdenum|Gold|Silver|Platinum|Lead|Titanium|Thorium|Uranium|Vanadium|Tungsten|Zinc|Niobium|Nickel|Tantalum'.split('|')
 names='ALUMINIO|ANTIMONIO|CIRCONIO|COBRE|CROMO|ESTAÑO|HIERRO|MANGANESO|MERCURIO|MOLIBDENO|ORO|PLATA|PLATINO|PLOMO|TITANIO|TORIO|URANIO|VANADIO|WOLFRAMIO (TUNGSTENO)|ZINC|NIOBIO|NIQUEL|TANTALIO'.split('|')
 for name,metal in zip(names,metals,strict=True):
  a['MINERAL DE '+name]=a['MINERALES DE '+name]=metal+' ore'
  a['MINERALES DE '+name+' Y SUS CONCENTRADOS']=metal+' ore and concentrates'
 a['MINERALES DE PLATINO (INCLUYE PLATINO, PALADIO, RUTENIO, RODIO, OSMIO) Y SUS CONCENTRADOS']='Platinum-group ore and concentrates'
 x='ANHIDRITA|ANTRACITA|ARCILLA COMUN (ARCILLA CERAMICA)|ARCILLA FERRUGINOSA|ARCILLA MISCELANEA|ARCILLAS|ARCILLAS CAOLINITICAS|ARCILLAS REFRACTARIAS|ARENAS|ARENAS (DE RIO)|ARENAS ARCILLOSAS|ARENAS FELDESPÁTICAS|ARENAS INDUSTRIALES|ARENAS SILICEAS|ARENISCAS|ASBESTO|ASFALTO NATURAL|BASALTO|BAUXITA|BENTONITA|CALCITA|CAOLIN|CARBÓN|CARBÓN METALÚRGICO|CARBÓN TÉRMICO|CUARZO|DEMAS_CONCESIBLES|DIABASA|DOLOMITA|ESMERALDA|FELDESPATOS|FLUORITA|GRAFITO|GRANITO|GRAVAS|GRAVAS (DE RIO)|GRAVAS SILICEAS|MAGNESITA|MARMOL Y TRAVERTINO|MICA|NIQUEL|OTRAS PIEDRAS PRECIOSAS|OTRAS PIEDRAS SEMIPRECIOSAS|OTRAS ROCAS METAMÓRFICAS|OTRAS ROCAS Y MINERALES DE ORIGEN VOLCANICO|OTROS MINERALES DE METALES NO FERROSOS Y SUS CONCENTRADOS (EXCEPTO MINERALES DE URANIO O TORIO Y SUS CONCENTRADOS)|PIZARRA|PUZOLANA|RECEBO|ROCA FOSFORICA|ROCA O PIEDRA CALIZA|ROCA O PIEDRA CORALINA|ROCAS DE CUARCITA|ROCAS DE ORIGEN VOLCÁNICO|SAL GEMA|SAL MARINA|SERPENTINA|SERPENTINITA|SULFATO DE BARIO NATURAL-BARITINA|TALCO|YESO'.split('|')
 y='Anhydrite|Anthracite|Common ceramic clay|Ferruginous clay|Miscellaneous clay|Clay|Kaolinitic clay|Refractory clay|Sand|River sand|Clayey sand|Feldspathic sand|Industrial sand|Silica sand|Sandstone|Asbestos|Natural asphalt|Basalt|Bauxite|Bentonite|Calcite|Kaolin|Coal|Metallurgical coal|Thermal coal|Quartz|Other concession materials|Diabase|Dolomite|Emerald|Feldspar|Fluorite|Graphite|Granite|Gravel|River gravel|Siliceous gravel|Magnesite|Marble and travertine|Mica|Nickel|Other precious stones|Other semiprecious stones|Other metamorphic rocks|Other volcanic rocks and minerals|Other nonferrous ores and concentrates (U and Th excluded)|Slate|Pozzolan|Road base (recebo)|Phosphate rock|Limestone|Coral stone|Quartzite|Volcanic rock|Rock salt|Sea salt|Serpentine|Serpentinite|Barite|Talc|Gypsum'.split('|')
 a.update(zip(x,y,strict=True))
 more='MINERAL DE COBALTO|PIRITA|AZUFRE|CORINDON|GRANATE|MINERAL DE IRIDIO|MINERALES DE BARIO|MINERALES DE BORO|MINERALES DE LITIO|MINERALES DE POTASIO|MINERALES DE SODIO|MINERALES DE TIERRAS RARAS|OTROS MINERALES DE ALUMINIO Y SUS CONCENTRADOS|PIEDRA POMEZ|TANTALIO Y SUS CONCENTRADOS|MARMOL EN RAJON'
 a.update(zip(more.split('|'),'Cobalt ore|Pyrite|Sulfur|Corundum|Garnet|Iridium ore|Barium minerals|Boron minerals|Lithium minerals|Potassium minerals|Sodium minerals|Rare earth minerals|Other aluminium ores and concentrates|Pumice|Tantalum and concentrates|Rough marble'.split('|'),strict=True))
 return a
def crosswalk():
 lookup=defaultdict(list)
 for n,t in enumerate(raw('allmun.csv'),2):lookup[norm(t['dpto']),norm(t['nom_mpio'])].append((n,t['cod_mpio']))
 return lookup
aliases={
 '05674':'San Vicente','05697':'Santuario','05647':'San Andrès','05664':'San Pedro','25843':'Ubate','23586':'Purísima','52699':'Santa Cruz (Guachavés)','76111':'Buga',
 '76001':'Cali','70823':'Tolú Viejo','27810':'Unión Panamericana ( Animas)','05893':'Yondó (Casabe)','54001':'Cúcuta','86757':'San Miguel (La Dorada)','52435':'Mallama (Piedrancha)',
 '52835':'Tumaco','27580':'Rio Iró (Santa Rita)','52427':'Magüí (Payán)','52696':'Santa Bárbara (Iscuandé)','20045':'Becerrill','27050':'Atrato (Yuto)',
 '94887':'Paná-paná (Campo Alegre)','13810':'Tiquiso','27245':'El Carmen','19548':'Piendamó','52224':'Cuaspud','15332':'Güicán','08001':'Distrito Especial, Industrial Y Portuario De Barr*'}
def title_match(s,town,code,official):
 names={norm(town),norm(official)}-{''}
 if code=='15407':names.add('VILLADELEIVA')
 if code=='05148':names.add('CARMENDEVIBORAL')
 if code=='18410':names.add('MONTANITA')
 for tag in s.replace('BOGOTÁ, D.C.','BOGOTÁ D.C.').split(','):
  if {norm(tag),norm(tag.split('(')[0])}&names:return True
 return False
active=['active'+str(i)for i in range(13)]
def editions():
 seen={};index=defaultdict(list)
 for k in prior:
  for i,f in enumerate(get(k)['features'],1):
   v=f['attributes'];index[v['codigo_exp']].append((k,i,v))
 assert sorted(v['fid'] for vs in index.values()for k,i,v in vs)==sorted(get('coids')['objectIds'])
 for k in fas:
  src=get(k)
  assert src['spatialReference']['wkid']==4686
  for i,t in enumerate(src['features'],1):
   v=t['attributes'];code=v['codigo_exp']
   assert code==v['tenure_id']and code not in seen
   seen[code]=(k,i,t)
 assert sorted(t['attributes']['fid']for k,i,t in seen.values())==sorted(get('co2ids')['objectIds'])
 latest={}
 for k in active:
  src=get(k)
  assert src['spatialReference']['wkid']==4686
  for i,t in enumerate(src['features'],1):
   v=t['attributes'];code=v['CODIGO_EXPEDIENTE']
   assert code not in latest
   latest[code]=(k,i,t)
 assert sorted(t['attributes']['OBJECTID']for k,i,t in latest.values())==sorted(get('regids')['objectIds'])
 history=[]
 for code in sorted(set(seen)|set(latest)):
  old=seen.get(code);live=latest.get(code)
  base=old[2]['attributes']if old else {}
  v=live[2]['attributes']if live else {}
  pp=index.get(code,[])
  history.append(dict(key='COT-'+code,process=code,
    first_count=len(pp),first_refs='|'.join(f'{s}.json/{i}'for s,i,t in pp),first_id='|'.join(str(t['fid'])for s,i,t in pp),
    first_stage='|'.join(clean(t['etapa'])for s,i,t in pp),first_material='|'.join(clean(t['minerales'])for s,i,t in pp),
    hosted_fid=base.get('fid',''),hosted_id=base.get('objectid',''),hosted_stage=base.get('etapa',''),hosted_state=base.get('titulo_est',''),
    hosted_ha=base.get('area_ha',''),hosted_material=base.get('minerales',''),hosted_sha256=fingerprint(old[2])if old else '',
    web_id=v.get('OBJECTID',''),web_stage=v.get('ETAPA',''),web_state=v.get('ESTADO',''),web_ha=v.get('AREA_HA',''),web_material=v.get('MINERALES',''),
    plan=v.get('PTO_PTI',''),environment=v.get('INSTRUMENTO_AMBIENTAL',''),registered_ms=v.get('FECHA_DE_INSCRIPCION',''),end_ms=v.get('FECHA_TERMINACION',''),
    web_sha256=fingerprint(live[2])if live else ''))
  if not live:
   yield *old,base,'Hosted only'
   continue
  attrs=dict(codigo_exp=code,tenure_id=code,etapa=v['ETAPA'],tenure_s01='EXPT' if v['ETAPA']=='Explotación'else '',titulo_est=v['ESTADO'],
    active_ten='Y' if v['ESTADO']=='Activo' else 'N',tenure_sta='A' if v['ESTADO']=='Activo'else '',area_ha=v['AREA_HA'],minerales=v['MINERALES'],
    municipios=v['MUNICIPIOS'],departamen=v['DEPARTAMENTOS'],modalidad=v['MODALIDAD'],fid='',objectid=v['OBJECTID'],publicado_='',clasificac='',minerales_='',centroid_c=base.get('centroid_c',''))
  yield *live,attrs,'WebGIS + hosted'if old else 'WebGIS only'
 save('history',history)
def polygons():
 import pyogrio.raw as og,shapely as sh
 from pyproj import Geod
 g=Geod(ellps='GRS80')
 meta,ids,geos,cols=og.read(d/'mtg.geojson',columns=['shapeID','shapeName','ADM1_NAME'],return_fids=True)
 assert len(geos)==1122 and meta['crs']=='EPSG:4326'
 base=sh.from_wkb(geos);tree=sh.STRtree(base);sh.prepare(base)
 regions=[dict(zip(meta['fields'],row))for row in zip(*cols)]
 lookup=crosswalk();geocodes=defaultdict(list);refs={}
 def depkey(t):
  k=norm(t)
  return 'BOGOTADC' if k=='DISTRITOCAPITALDEBOGOTA' else k
 for n,u in enumerate(raw('allmun.csv'),2):
  p=sh.Point(*(float(u[k].replace(',','.'))for k in ('longitud','latitud')))
  hits=[regions[j] for j in tree.query(p)if sh.contains(base[j],p)]
  if len(hits)==1 and depkey(hits[0]['ADM1_NAME'])==depkey(u['dpto']):geocodes[hits[0]['shapeID']].append(n)
  refs[n]=u
 checked=[];linked={}
 for r in regions:
  key=r['shapeID'];pt=geocodes[key];names=lookup[depkey(r['ADM1_NAME']),norm(r['shapeName'])]
  byname=names[0][0]if len(names)==1 else None
  n=pt[0]if len(pt)==1 else None
  proof='Exact name' if byname else 'Unmatched'
  if n and byname:proof='Name and point' if n==byname else 'Conflict'
  if n and not byname:proof='Check alias'
  if proof=='Conflict':byname=None
  u=refs.get(n,{})
  if n and not byname and proof=='Check alias' and aliases.get(u['cod_mpio'])==r['shapeName']:
   byname=n;proof='Alias and point'
  checked.append(dict(shape=key,dept=r['ADM1_NAME'],town=r['shapeName'],name_row=names[0][0]if names else '',point_count=len(pt),point_row=n or '',point_name=u.get('nom_mpio',''),point_code=u.get('cod_mpio',''),proof=proof))
  if byname:linked[key]=byname
 save('places',checked)
 print('Places',Counter(t['proof']for t in checked))
 gl=terms();used=set();a=[]
 for k,i,t,v,edition in editions():
   code=v['codigo_exp']
   rawm=clean(v['minerales']);listed=split(rawm)
   label='';why=''
   if (v['etapa'],v['tenure_s01'])!=('Explotación','EXPT'):why='Other or unspecified stage'
   elif (v['active_ten'],v['titulo_est'],v['tenure_sta'])!=('Y','Activo','A'):why='Check title status'
   elif edition=='Hosted only' and len(rawm)>=250:why='Possible field truncation'
   elif not all(listed):why='Missing material'
   else:
    label=', '.join(gl[x]for x in listed)
    used.update(listed)
   if v['centroid_c']:cx,cy=map(float,v['centroid_c'].split(','))
   rings=t['geometry']['rings']
   parts=[];holes=[]
   for coords in rings:
    ring=sh.LinearRing(coords)
    (holes if ring.is_ccw else parts).append(sh.Polygon(ring))
   shape=sh.MultiPolygon([sh.Polygon(p.exterior,[q.exterior for q in holes if p.contains(q)])for p in parts])
   valid=bool(parts)and shape.is_valid and sum(len(p.interiors)for p in shape.geoms)==len(holes)
   area=lat=lon=town=dep=munkey=munrow=dane=shift=mark=geo=''
   if not valid:geo='Check rings'
   else:
    area=round(abs(g.geometry_area_perimeter(shape)[0])/10000,5)
    if v['centroid_c'] and shape.contains(sh.Point(cx,cy)):
     pt=sh.Point(cx,cy);mark='Hosted centroid'
    else:
     pt=shape.representative_point();mark='Interior alternative'if v['centroid_c']else'Interior point'
    lon,lat=round(pt.x,7),round(pt.y,7)
    if v['centroid_c']:shift=round(g.inv(cx,cy,lon,lat)[2],1)
    p=sh.Point(lon,lat)
    m=[regions[j]for j in tree.query(p)if sh.contains(base[j],p)]
    if not shape.contains(p):geo='Precision limit'
    elif abs(area-v['area_ha'])>max(.02,.02*v['area_ha']):geo='Area mismatch'
    elif len(m)!=1:geo='Boundary unresolved'
    else:
     town=m[0]['shapeName'];dep=m[0]['ADM1_NAME'];munkey=m[0]['shapeID']
     if munkey in linked:
      munrow=linked[munkey];dane=refs[munrow]['cod_mpio']
     if depkey(dep)not in set(map(depkey,v['departamen'].split(','))):geo='Department mismatch'
     elif not title_match(v['municipios'],town,dane,refs.get(munrow,{}).get('nom_mpio','')):geo='Municipality mismatch'
     elif not dane:geo='Check DANE code'
   a.append(dict(key='COT-'+code,process=code,edition=edition,file=k+'.json',feature=i,fid=v['fid'],objectid=v['objectid'],published=v['publicado_'],
    stage=v['etapa'],state=v['titulo_est'],active=v['active_ten'],mode=v['modalidad'],scale=v['clasificac'],material=rawm,translated=label,alternate=v['minerales_'],
    municipalities=v['municipios'],departments=v['departamen'],centroid=v['centroid_c'],parts=len(parts),holes=len(holes),ha=v['area_ha'],measured_ha=area,
    lon=lon,lat=lat,point=mark,offset_m=shift,municipality=town,department=dep,shape_id=munkey,divipola_row=munrow,dane=dane,
    title_issue=why,position_issue=geo,hold=why or geo,country='Colombia',name=town+' · '+code,feature_sha256=fingerprint(t)))
 assert len(a)==len({r['process']for r in a})==len(read('history'))
 spatial(a)
 print('COT',Counter(t['hold']for t in a),Counter(t['point']for t in a if t['site']))
 save('titles',a)
 save('gloss',(dict(term=m,english=gl[m])for m in sorted(used)))

def mouths():
 import pdfplumber
 from pyproj import Transformer,Geod
 import shapely as sh
 g=Geod(ellps='GRS80')
 tr=Transformer.from_crs(9377,4686,always_xy=True)
 polygons={};permits={t['process']:t for t in read('titles')}
 for k in active:
  for f in get(k)['features']:
   t=f['attributes']['CODIGO_EXPEDIENTE']
   rings=f['geometry']['rings']
   parts=[];holes=[]
   for coords in rings:
    ring=sh.LinearRing(coords)
    (holes if ring.is_ccw else parts).append(sh.Polygon(ring))
   shape=sh.MultiPolygon([sh.Polygon(p.exterior,[q.exterior for q in holes if p.contains(q)])for p in parts])
   if shape.is_valid:polygons[t]=shape
 tree=sh.STRtree(list(polygons.values()));codes=list(polygons)
 rec=[]
 with pdfplumber.open(d/'notice.pdf')as pdf:
  for j in range(87,94):
   rows=pdf.pages[j-1].extract_tables()[0]
   for r in rows:
    if not (r[0]or'').isdigit():
     if rec and not r[0]:rec[-1]['observation']+=' '+clean(r[-1])
     continue
    a,b,n,e,z,obs=[clean(r[i])for i in (0,1,3,4,5,6)]
    name=re.split('[-–]',b,1)[-1].strip().replace('Sufrimient o','Sufrimiento').replace('Aventurero s','Aventureros')
    def value(s):
     x,y=re.sub(r'\s+','',s).replace('”','').split('OrigenNacional=')
     deg,minute,sec=re.split('[°´]',x.replace(',','.'))
     return float(y.replace(',','.')),int(deg)+int(minute)/60+float(sec)/3600
    north,lat=value(n);east,wl=value(e);lon=-wl
    x,y=tr.transform(east,north)
    diff=g.inv(lon,lat,x,y)[2]
    def parcel(pt):return [codes[i]for i in tree.query(pt,predicate='within')]
    r1=parcel(sh.Point(lon,lat));r2=parcel(sh.Point(x,y))
    actual='|'.join(sorted(r1))
    rec.append(dict(key='CEB-'+a.zfill(2),name=name,page=j,index=a,printed_N=n,printed_W=e,north=north,east=east,elevation=z,lon=round(lon,8),lat=round(lat,8),grid_lon=round(x,8),grid_lat=round(y,8),residual_m=round(diff,3),dms_title=actual,grid_title='|'.join(sorted(r2)),observation=obs))
 assert len(rec)==13
 return rec

from tarn import textpages
def shafts():
 import shapely as sh
 from pyproj import Transformer
 tr=Transformer.from_crs(4686,9377,always_xy=True)
 pgs=textpages(d/'notice.pdf')
 focus={}
 for k in active:
  for f in get(k)['features']:
   code=f['attributes']['CODIGO_EXPEDIENTE']
   if code not in ('EDL-112','122-95M','GIF-121','HFN-151'):continue
   rings=f['geometry']['rings']
   parts=[];holes=[]
   for coords in rings:
    ring=sh.LinearRing([tr.transform(*xy)for xy in coords])
    (holes if ring.is_ccw else parts).append(sh.Polygon(ring))
   focus[code]=sh.MultiPolygon([sh.Polygon(p.exterior,[q.exterior for q in holes if p.contains(q)])for p in parts])
 assert len(focus)==4
 obs=mouths();out=[]
 desc={
  1:'The first observation repeats the coordinates of El Encuentro. Two tabulations agree with one another. The reported crossing at 14 m needs the survey traverse.',
  2:'No workers, machinery or evidence of recent extraction recorded.',
  3:'Work seen at specific faces. A locked internal branch could not be measured. Its reported direction toward the adjacent title is not a surveyed intersection.',
  4:'The inspection describes a flooded, inactive entrance. No present water level follows.',
  5:'The entrance was inactive at the visit. The report also notes a nearby drainage concern.',
  6:'The report describes work reached through this inclined entrance and mentions the neighbouring title. The distance to a working is not a boundary measurement.',
  7:'The report describes an entrance outside EDL-112, starting in GIF-112. The two printed positions plot in GIF-121. The transposition is a lead only.',
  8:'The opening was reported inactive and closed at inspection.',
  9:'The two coordinate pairs differ by over two metres. Inspectors describe entry into 122-95M at about 50 m.',
  10:'Inspectors describe entry into 122-95M at 10 m. They report recent evidence but no personnel on the day.',
  11:'The text places this opening in EDL-112. Both coordinate pairs lie inside 122-95M in the WebGIS edition.',
  12:'The report describes an entrance completely covered by debris.',
  13:'The opening is described as inactive and abandoned. The same coordinates also appear in another narrative entry.'}
 for t in obs:
  n=int(t['index']);pg=97 if n in (1,6,9,10)else 98
  compact=re.sub(r'\s+','',pgs[pg-1])
  for k in ('north','east'):assert f"{t[k]:.5f}".replace('.',',')in compact
  for k in ('printed_N','printed_W'):assert re.sub(r'\s+','',t[k].split('Origen')[0])in compact
  a=t['observation']
  if n==1:assert '52,7' in a
  t.pop('observation')
  angle=[10,10,25,115,35,300,270,270,150,139,35,None,65][n-1]
  if angle:assert re.search(r'azimut(?: de)? '+str(angle)+'°',a,re.I)
  mode='Active at inspection'if n in (1,3,6,9,10)else 'Closed'if n==12 else 'Inactive at inspection'
  note={1:'Conflicting narrative coordinate',7:'Different title number',9:'Coordinate disagreement',11:'Different polygon'}.get(n,'')
  assert t['dms_title']==t['grid_title']
  p=sh.Point(t['east'],t['north'])
  border=focus[t['grid_title']].boundary
  calc=''
  if angle:
   az=math.radians(angle)
   line=sh.LineString([p,(p.x+1300*math.sin(az),p.y+1300*math.cos(az))])
   edge=line.intersection(focus['122-95M'])
   if not edge.is_empty and not focus['122-95M'].contains(p):calc=round(p.distance(edge),2)
  r=dict(**t,repeat=pg,verdict=mode,azimuth=angle or '',nearest_m=round(p.distance(border),2),entry_m={1:14,9:50,10:10}.get(n,''),straight_m=calc,
   scope=desc[n],hold=note,country='Colombia',sha256=sha(a.encode()))
  out.append(r)
 spatial(out)
 save('portals',out)
 print('Entrances',[(t['index'],t['nearest_m'],t['straight_m'],t['hold'])for t in out])
 return focus

PLACE={'COL0034':'COT-122-95M'}
surveyfiles=[k+'.json'for k in fas+prior+active+['reg','regids','co','coids','cometa','co2','co2ids','co2meta','mtg','admin']]+['mtg.geojson','allmun.csv','notice.pdf','notice2.pdf','puerto.pdf']
def register(put,links):
 u=urls()
 for k in surveyfiles:links['lode117/'+k]=u[k]
 for t in read('titles'):
  if not t['site']:continue
  historical=t['edition']=='Hosted only'
  period='Hosted 2025 · absent from comparison' if historical else 'ANM WebGIS · 2026 snapshot'
  status='Exploitation stage at filing · extraction unverified'
  if historical:status='Earlier exploitation title · later status unresolved'
  if t['process']=='122-95M':status='Coscuez · see March 2026 agency review'
  if t['process']=='121-95M':status='Puerto Arturo · exploitation title'
  mark=t['point']+' inside title · no pit assignment'
  name=('Coscuez · 'if t['process']=='122-95M' else 'Puerto Arturo · 'if t['process']=='121-95M'else '')+t['name']
  put(t['key'],'COT',float(t['lon']),float(t['lat']),'Colombia',t['department'],name,status,t['translated'],'',t['mode'],
    u['co2.json'].split('?')[0]+'/'+t['fid'] if historical else u['reg.json'].split('?')[0]+'/'+t['objectid'],t['material'],
    file='lode117/'+t['file'],locator=t['edition']+' · '+t['process']+' · feature '+t['feature'],position=mark,dated=period)
 for t in read('portals'):
  if not t['site']:continue
  put(t['key'],'CEB',float(t['lon']),float(t['lat']),'Colombia','Boyacá',t['name']+' · San Pablo de Borbur',t['verdict'],
    'Emerald','','Inspected entrance',u['notice.pdf']+'#page='+t['page'],'Emerald · title context only',
    file='lode117/notice.pdf',locator='PARN 1206 · BM '+t['index']+' · PDF '+t['page']+' and '+t['repeat'],position='Portal · DMS and Origen Nacional',dated='22–25 Oct 2024')

def accounts():
 rows=[];permits={t['process']:t for t in read('titles')}
 for i,t in enumerate(raw('rucom.csv'),2):
  title=t['codigo_expediente'];ref=permits.get(title)
  status='No title'if not ref else 'Held title'if not ref['site']else 'Different town'if t['codigo_dane']!=ref['dane']else 'Check material'if norm(t['mineral'])not in {norm(v)for v in split(ref['material'])}else 'Three fields'
  rows.append(dict(row=i,process=title,key=ref['key']if ref else '',material=t['mineral'],plant=t['planta_beneficio'],town=t['municipio'],department=t['departamento'],dane=t['codigo_dane'],decision=status,sha256=fingerprint(t)))
 assert len(rows)==int(get('rucnt')[0]['count'])
 print('RUCOM',Counter(t['decision']for t in rows),len({t['process']for t in rows if t['decision']=='Three fields'}))
 save('rucom',rows)
 fees=[];time=defaultdict(list);counts=Counter();slices=defaultdict(list)
 for k in ['prod1.csv','prod2.csv']:
  for i,t in enumerate(raw(k),2):
   title=t['id_nombre_del_proyecto2'];ref=permits.get(title)
   material=t['recurso_natural'];em=material.startswith('ESMERALDAS')
   dane=t['codigo_dane'];year=t['a_o_liquidado'];q=t['trimestre'][-1:]
   period=year+' Q'+q
   amount=t['volumenes_de_explotacion'];vol=Decimal(amount.replace(',','').replace(' ',''))
   status='Pooled' if norm(title)=='VARIOS' else 'No title'if not ref else 'Held title'if not ref['site']else 'Same code and town'if ref['dane']==dane else 'Same code'
   counts[status]+=1
   row=dict(key='P'+k[4]+'-'+str(i),file=k,row=i,period=period,month=t['periodo_liquidado2'],cycle=t['periodicidad2'],town=t['nombre_municipio'],dept=t['nombre_departamento'],dane=dane,process=title,title=ref['key']if ref else '',decision=status,material=material,kind=t['contraprestacion'],unit=t['unidad_medida'],printed=amount,positive=int(vol>0),payment=t['regalias_pagadas'],sha256=fingerprint(t))
   if em or status!='Pooled':fees.append(row)
   slices[k,status].append(row)
   if em:
    assert q in '1234' and q and t['unidad_medida']=='QUILATES'
    time[period].append(row)
 assert sum(counts.values())==int(get('prodcount')[0]['count'])
 detail=[]
 for period,s in sorted(time.items()):
  detail.append(dict(key=period.replace(' ',''),period=period,era='Commercial origin'if period<'2016 Q4'else 'Origin available',
   rows=len(s),bogota=sum(t['dane']=='11001'for t in s),towns=len(set(t['dane'] for t in s)),pooled=sum(t['decision']=='Pooled'for t in s),
   codes='|'.join(sorted(set(t['dane']for t in s))),positive=sum(t['positive']for t in s),links='|'.join(t['key']for t in s)))
 save('fees',fees);save('quarters',detail)
 save('funnel',(dict(file=k,decision=dec,rows=len(s),positive=sum(t['positive']for t in s),unique_ids=len(set(t['process']for t in s)),sha256=fingerprint([t['sha256']for t in s]))for (k,dec),s in sorted(slices.items())))
 print('Fees',counts,len(fees),len(detail))
 for era in ['Commercial origin','Origin available']:
  print(era,{h:sum(t[h]for t in detail if t['era']==era)for h in ['rows','bogota','pooled','positive']})

def inset(shapes):
 import shapely as sh
 # Local map only. Preserve source vertices separately in the file register.
 rows=[]
 for code,area in shapes.items():
  region=sh.intersection(area,sh.box(4871800,2179800,4873020,2181300))
  parts=region.geoms if hasattr(region,'geoms')else [region]
  for i,shape in enumerate(parts,1):
   if shape.is_empty:continue
   assert shape.geom_type=='Polygon'and not shape.interiors
   points=[[round(x-4871800,3),round(y-2179800,3)]for x,y in shape.exterior.coords]
   rows.append(dict(key=code+'-'+str(i),process=code,east=4871800,north=2179800,offsets=json.dumps(points,separators=(',',':'))))
 save('shapes',rows)

def lab():
 import pdfplumber
 path=d/'rj.pdf'
 assert path.read_bytes()==(d/'fe6.pdf').read_bytes()
 pdf=textpages(path)
 assert 'THMS 600'in pdf[2]and '-17.3'in pdf[6]and '580°C'in pdf[6]and '270-320°C'in pdf[7]
 with pdfplumber.open(path)as f:
  pg=f.pages[8]
  # Only sample boundaries have a horizontal segment across the merged sample column.
  lines=sorted({round(w['top'],1)for w in pg.rects if w['x0']<80 and w['width']>10 and 105<w['top']<420})
  print('Rules',lines)
  assert len(lines)==5
  words=pg.extract_words()
  cells=[w for w in words if lines[0]<w['top']<lines[-1]and 91<w['x0']<445]
  by_y=defaultdict(list)
  for w in cells:by_y[round(w['top'],1)].append(w)
  out=[];seen=Counter()
  for j,(y,g)in enumerate(sorted(by_y.items()),1):
   sample=sum(y>v for v in lines)
   seen[sample]+=1
   values=[w['text'] for w in sorted(g,key=lambda t:t['x0'])]
   te,ice,th,den,salt,kind,host=values
   assert ' '.join(values)in clean(pdf[8])
   def val(x):return Decimal(x.replace(',','.').lstrip('>'))
   x=-val(ice);calc=delta=''
   if 0<=x<=Decimal('21.2'):
    calc=Decimal('1.78')*x-Decimal('.0442')*x*x+Decimal('.000557')*x**3
    delta=val(salt)-calc
   flags=[]
   if host=='gt':flags.append('Ice conflicts with §6.1 and is beyond the binary ice calibration')
   if host=='gt'and not th.startswith('>'):flags.append('589 in Table 2 versus 580 in §6.1')
   if host=='qz'and kind=='P'and not 270<=val(th)<=320:flags.append('Primary label outside §6.2 range')
   if val(den)<Decimal('1.10'):flags.append('Low printed density retained')
   minerals=['hm, cp, bn, cc, cv','cp, cc, bn','cub, cp, bn, cc, hm, py','+/- mt'][sample-1]
   out.append(dict(key='IF'+str(sample)+'-'+str(seen[sample]),file=path.name,page=9,row=j,sample='IF '+str(sample),line=seen[sample],y_pt=y,
    te=te,ice=ice,th=th,density=den,salt=salt,kind=kind,host=host,association=minerals,
    te_C=val(te),ice_C=val(ice),th_C=val(th),qualifier='>'if th.startswith('>')else '=',g_cm3=val(den),pct_NaCl=val(salt),
    binary=round(calc,5)if calc!=''else'',delta=round(delta,5)if delta!=''else'',note=' · '.join(flags),sha256=fingerprint(values)))
  assert seen=={1:6,2:6,3:10,4:2}
 print('Río Frío',Counter((r['host'],r['kind'])for r in out),max(abs(t['delta'])for t in out if t['delta']!=''))
 save('inclusions',out)
 path=d/'cunas.pdf'
 assert path.read_bytes()==(d/'cunas2.pdf').read_bytes()==(d/'cunas3.pdf').read_bytes()
 pages=textpages(path)
 src=clean(pages[11]).split('Table 4. Microthermometric')[-1].split('wt% NaCl eq.)')[-1].split()
 assert len(src)==50 and src[::10]==['n','Mean','σ','MIN','MAX']
 fields=['Eutectic','CO₂ melting','Final ice melting','Hydrohalite melting','CO₂ homogenization','Bubble homogenization','Decrepitation','Halite dissolution','Salinity']
 a=[]
 for i,(label,term)in enumerate(zip(fields,'T-eut Tf-CO2 Tff-ice T-ffhy Th-CO2 Th T-decrep Tm-NaCl Salinity'.split(),strict=True),1):
  n,mean,sd,lo,hi=src[i::10]
  assert Decimal(lo)<Decimal(mean)<Decimal(hi)and Decimal(sd)>0
  a.append(dict(key='CU'+str(i),file=path.name,page=12,column=i,term=term,label=label,n=n,mean=mean,sd=sd,low=lo,high=hi,unit='wt% NaCl eq.'if i==9 else'°C',sha256=fingerprint(src[i::10])))
 save('cunas',a)
 # Preserve printed spaces within 5- and 6-digit quantities in Table 1.
 p=textpages(d/'buk.pdf');line=clean(p[4])
 block=line.split('Проба ')[1].split('0.94')[0]+'0.94'
 field='Bi Sb Ta Sn Ni Cu As Mo Co Fe Mn Zn Cd Nb Pb W S SiO2'
 values=['454 7.3 2.7 585 35 590 90 23 12.1 81400 2960 6180 56 10 2890 9040 67900 652000',
  '619 9.3 3.5 676 34 480 70 18 8.5 54200 1900 3820 35 6 1580 2480 46400 695000',
  '0.7 0.8 0.8 0.9 1.1 1,2 1.3 1.3 1.4 1.5 1.6 1.6 1.6 1.7 1.8 3.6 1.5 0.94']
 def spaced(s):return re.sub(r'\b(\d{2,3})(\d{3})\b',r'\1 \2',s)
 assert block==field+' 1 '+spaced(values[0])+' 2 '+spaced(values[1])+' 1/2 '+values[2],block
 a=[]
 for i,(term,x,y,r)in enumerate(zip(field.split(),*(s.split() for s in values),strict=True),1):
  ratio=Decimal(x)/Decimal(y)
  a.append(dict(key=term,file='buk.pdf',page=5,column=i,first=spaced(x),second=spaced(y),ppm_1=x,ppm_2=y,printed=r,ratio=round(ratio,5),matches=int(round(ratio,len(r.split('.')[-1])if '.'in r else 1)==val(r))))
 save('bukuka',a)
 print('Bukuka',[(t['key'],t['ratio'])for t in a if not t['matches']])

events=[
 ('cut','Cunas · Colombia','cunas.pdf',5,'Fig. 4D–E','Albite','Calcite','Calcite both cuts veinlets and partly replaces twinned albite.','Find a truncation and a replacement front in the same section.'),
 ('corrode','Cunas · Colombia','cunas.pdf',5,'Fig. 4G','Albite','Dolomite','Dolomite corrodes albite along a contact with the younger carbonates.','Look for remnants of the same albite grain across the carbonate front.'),
 ('rim','Río Frío · Colombia','rj.pdf',6,'§5 · Fig. 3d–e','Bornite','Covellite','The authors interpret covellite on copper sulfides as supergene replacement and describe it along fractures.','Check the direction of rim advance. Separate weathering from a second hydrothermal pulse.'),
 ('oxide','Río Frío · Colombia','rj.pdf',6,'§5 · Fig. 3a','Magnetite','Hematite','The figure describes residual magnetite surrounded by specular hematite. The authors identify martitization.','Look for magnetite cores with hematite penetrating or replacing them. Separate intergrown or unrelated hematite.'),
 ('intergrow','Cunas · Colombia','cunas.pdf',6,'Fig. 5B','Parisite-(Ce)','Quartz','Intergrowth. No direction assigned.','Map growth contacts before assigning a sequence.'),
 ('repeat','Bukuka · Russia','buk.pdf',7,'Fig. 6a–b · БК-22 and БК-16','Monazite-(Ce)','Quartz','The paper describes monazite in both an early wolframite association and a later fluorite and mica association. Quartz occurs in both.','Determine species and image contacts. Generic monazite in the caption is not an identification of the Ce end member.')]
def comparisons(original):
 defs=[]
 for i,(k,place,file,page,locator,a,b,note,test)in enumerate(events):
  defs.append(dict(key=k,place=place,file=file,page=page,locator=locator,a=a,b=b,order='Earlier → later' if i<4 else 'No order',observation=note,test=test))
 save('events',defs)
 base=[r for r in table('Overprint-records')if r['source']=='MED'and r['evidence']!='held']
 if original:
  path=Path('MED_export.csv')
  assert sha(path.read_bytes())==next(t['sha256']for t in table('Overprint-inputs')if t['path'].endswith('/MED_export.csv'))
  hits={};want={t['code']for t in base}
  with path.open(encoding='utf-8-sig',newline='')as f:
   for n,t in enumerate(csv.DictReader(f,delimiter='\t'),2):
    c=t['mindat_id']
    if c in want:
     assert c not in hits
     hits[c]=(n,set(t['MED_minerals_at_loc'].split(',')))
  names=sorted(set(r[k]for r in defs for k in ('a','b')))
  details=[]
  for t in base:
   row,s=hits[t['code']]
   assert row==int(t['original_row'])
   assert (t['mineral']in s)==(t['evidence']=='listed')
   details.append(dict(key=t['candidate']+'-'+t['code'],window=t['candidate'],site=t['code'],row=row,focus=t['mineral'],report=t['evidence'],length=len(s),matches='|'.join(sorted(set(names)&s)),sha256=fingerprint(sorted(s))))
  save('hits',details)
 detail=read('hits')
 assert [(t['window'],t['site'],t['row'],t['report'])for t in detail]==[(t['candidate'],t['code'],t['original_row'],t['evidence'])for t in base]
 pairs=table('Lavra-pairs')
 tests=[];windows=[];leads=[]
 for w in table('Lavra-windows'):
  key=w['key'];data={t['site']:t for t in detail if t['window']==key}
  ps=[p for p in pairs if p['area']==key and p['within']=='1']
  for r in defs:
   event=r['key']
   earlier,later=r['a'],r['b']
   def found(name):return {c for c,t in data.items()if name in t['matches'].split('|')}
   a,b=found(earlier),found(later)
   same=switched=balanced=0;refs=[]
   for t in ps:
    _,x,y=t['key'].split('-')
    if x not in a or y not in a:continue
    same+=1
    if (x in b)==(y in b):continue
    switched+=1
    if y in b:x,y=y,x
    match=int(data[x]['length']==data[y]['length']and float(t['metres'])>0)
    balanced+=match
    ref=t['key']+'-'+event;refs.append(ref)
    leads.append(dict(key=ref,area=key,event=event,pair=t['key'],focus=t['focus'],distance=t['metres'],a=earlier,b=later,
     both=x,both_row=data[x]['row'],both_n=data[x]['length'],both_focus=data[x]['report'],other=y,other_row=data[y]['row'],other_n=data[y]['length'],other_focus=data[y]['report'],balanced=match))
   tests.append(dict(key=key+'-'+event,area=key,event=event,focus=w['focus'],uses_focus=int(w['focus']in (earlier,later)),sites=len(data),a=len(a),b=len(b),both=len(a&b),same=same,switched=switched,balanced=balanced,leads='|'.join(refs)))
  t=tests[-6:]
  windows.append(dict(key=key,place=w['place'],focus=w['focus'],sites=len(data),pairs=len(ps),
   cases=sum(v['both']>0 for v in t[:3]),switches=sum(v['switched']for v in t[:3]),balanced=sum(v['balanced']for v in t[:3]),oxide=t[3]['switched'],oxide_balanced=t[3]['balanced'],controls=sum(v['switched']for v in t[4:])))
 save('windows',windows);save('tests',tests);save('leads',leads)
 print('Event leads',len(leads),Counter(t['event']for t in leads),sum(t['balanced']for t in leads))
 for k in defs:
  rows=[v for v in tests if v['event']==k['key']]
  print(k['key'],sum(v['both']>0 for v in rows),sum(v['both']for v in rows),sum(v['same']for v in rows),sum(v['balanced']for v in rows))

def pairs():
 rows=[];seen=set()
 lookup={t['key']:t for t in table('Lavra-pairs')}
 for t in read('leads'):
  code=t['both'];event=t['event'];pair=lookup[t['pair']]
  if code in seen:continue
  seen.add(code)
  joined=[r for r in read('leads')if r['both']==code]
  assert all(r['other']==t['other'] and r['event']==event for r in joined)
  note,test={
   '298643':('Both Li lists contain beryl and bertrandite. Only the longer list records calcite. The zircon and monazite differences come from these same two lists.','Look for calcite cutting or replacing the same generation of albite at Li 04. Compare the equivalent zone at Li 06.'),
   '299409':('Table 18 in the 1935 survey stops at Mølland 11. Entries 63 and 64 are Ljosland. There is no calcite cell to check for Mølland 12 or 13.','First locate the two later workings on a plan. Compare the same facies at the feldspar quarry and quartz prospect. Look for calcite on a cut albite grain.'),
   '9659':('Both Bratthagen lists contain magnetite. The first locality has more than twice as many names. Wohlerite and britholite comparisons reuse this pair.','Look for hematite rims directly on magnetite in comparable zones at both workings.'),
   '192814':('The two Swamp quarries share magnetite. Only the longer list records hematite. The quarries are 54.7 m apart on the globe.','Check whether specimens came from cuts or dumps. Compare polished sections of magnetite with similar weathering.'),
   '5950':('The Yedlin list has just one extra name by count. The two lists share only part of their mineral inventories.','Check whether the locality and the group of Standpipe Hill workings sample comparable material before testing for replacement.'),
   '270325':('Both Groix lists include calcite and albite. The shorter list adds only glaucophane. Different rock types remain a possible explanation for the dolomite contrast.','Match lithology and structural position before checking dolomite against corroded albite in thin section.')}[code]
  rows.append(dict(key=code,event=event,pair=t['pair'],windows='|'.join(v['area']for v in joined),both=pair['left']if t['pair'].split('-')[1]==code else pair['right'],other=pair['right']if t['pair'].split('-')[1]==code else pair['left'],
   row=t['both_row'],other_row=t['other_row'],n=t['both_n'],m=t['other_n'],distance=t['distance'],shared=pair['full_shared'],note=note,test=test))
 save('pairs',rows)

def sources():
 u=urls()
 records=[];pages=[]
 def put(file,scope,ns=(),prior=''):
  path=Path(prior)if prior else d/file
  b=path.read_bytes()
  url=next(r['url']for r in table(('Karoo' if file=='ivel.pdf' else 'Lavra')+'-sources')if r['file']==prior)if prior else u[file]
  records.append(dict(file=path.as_posix(),url=url,bytes=len(b),sha256=sha(b),scope=scope))
  if ns:
   text=textpages(path)
   for n in ns:
    s=text[n-1];pages.append(dict(file=file,page=n,chars=len(s),sha256=sha(s.encode())))
 for k in surveyfiles:
  if k.endswith('.pdf'):continue
  label='DANE · geoBoundaries ADM2'if k.startswith('mtg')else 'DIVIPOLA'if k in ('allmun.csv','admin.json')else 'ANM · WebGIS'if k.startswith(('reg','active'))else 'Hosted · title comparison'
  put(k,label)
 for k in ['rucom.csv','ru.json','rucnt.json','roy.json','prod1.csv','prod2.csv','prodcount.json']:put(k,'ANM · '+('RUCOM'if k.startswith('ru')else 'production and royalties'))
 put('notice.pdf','ANM · PARN 1206 · EDL-112',range(78,100))
 put('notice2.pdf','ANM · Auto VSC 051 · 122-95M',range(1,17))
 put('puerto.pdf','ANM · Puerto Arturo · 121-95M',[1])
 put('rj.pdf','Alvarán et al. 2011 · Río Frío · journal',range(1,15))
 put('fe6.pdf','Río Frío · duplicate PDF')
 put('rhtml.html','Río Frío · journal HTML')
 put('cunas.pdf','Romero Ordóñez et al. 2021 · 10.15446/esrj.v25n2.90210',range(1,19))
 for k in ['cunas2.pdf','cunas3.pdf']:put(k,'Cunas · duplicate PDF')
 put('buk.pdf','Yurgenson 2021 · 10.24930/1681-9004-2021-21-1-90-102',range(1,14))
 put('bkdoi.json','Crossref · Yurgenson 2021')
 put('ivel.pdf','Bjørlykke 1935 · Mølland',[21,22,69,92],'lode111/ivel.pdf')
 put('uf3.pdf','São Jorge · ice equation',[70],'lode116/uf3.pdf')
 save('sources',records);save('pages',pages)
def build(original=False):
 if original:
  polygons();inset(shafts());accounts();lab();sources()
 comparisons(original);pairs()
 files={Path(t['file']).name:t for t in read('sources')}
 assert set(surveyfiles)<=set(files)
 payload=dict(urls={name:t['url'] for name,t in files.items()})
 def attach(k,rows,fields=None):
  fields=fields.split()if fields else list(rows[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 for k,n in dict(windows=54,pairs=6,tests=324,leads=14,events=6,inclusions=24,cunas=9,bukuka=18,portals=13,shapes=6,quarters=60,gloss=110).items():
  rows=read(k)
  assert len(rows)==n and (k=='gloss'or len({t['key']for t in rows})==n),(k,len(rows),n)
  attach(k,rows)
 titles=read('titles');history={r['key']:r for r in read('history')}
 assert len(titles)==len(history)==7081 and sum(bool(r['site'])for r in titles)==5317
 assert sum(bool(t['site'])for t in read('portals'))==9
 assert sum(int(t['rows'])for t in read('funnel'))==79929
 assert all(t['site']==(''if t['hold']else t['key'])for t in titles+read('portals'))
 assert sum(t['matches']=='0'for t in read('bukuka'))==1
 assert sum(int(t['balanced'])+int(t['oxide_balanced'])for t in read('windows'))==0
 assert Counter(t['event']for t in read('leads'))=={'cut':6,'corrode':2,'oxide':6}
 assert all(int(t['n'])>int(t['m'])for t in read('pairs'))
 for t in titles:
  h=history[t['key']]
  t.update({k:h[k]for k in ('first_count','first_stage','hosted_stage','web_stage','plan','environment')})
  if t['process']in ['122-95M','121-95M']:t['name']=('Coscuez'if t['process']=='122-95M'else'Puerto Arturo')+' · '+t['name']
 attach('titles',titles,'key name edition file feature stage state material translated municipalities ha measured_ha lon lat point offset_m department dane hold site first_count first_stage hosted_stage web_stage plan environment')
 ru=read('rucom');fees=read('fees')
 assert len(ru)==12914 and len(fees)==4677
 assert sum(t['decision']=='Three fields'for t in ru)==582 and all(t['key'] for t in ru)
 assert sum(int(t['rows'])for t in read('quarters'))==1347
 attach('rucom',ru,'key row material town dane decision')
 attach('fees',fees,'key file row period town dane process title decision material kind unit printed positive payment')
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Orebody.json',b)
 print('Orebody',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Orebody*')if p.suffix in ('.csv','.json')}==manifest['orebody_audits']
 from study_pack import verify_register
 verify_register(root,'Orebody')
 for code,k in [('COT','titles'),('CEB','portals')]:
  a=read(k)
  assert {x for x in rows if x.startswith(code+'-')}=={r['site']for r in a if r['site']}
  for t in a:
   if not t['site']:continue
   key=t['site'];r=rows[key]
   assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
   assert r[3]==t['country']and r[4]
   v=data['regional'][key]
   assert v['source']==code and v['primary']==t.get('translated','Emerald'),key
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
