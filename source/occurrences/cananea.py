"""INEGI national topographic marks, SGM mine entries and independent Mexican studies."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from lxml.html import fromstring
from pyogrio.raw import read
import maus
import hashlib,json,math,pyproj,re,shapely as sh,unicodedata
from plata import state,tab,sha,LAND

D=Path("portal69")
UPC='794551163047'
CREDIT='INEGI · Conjunto nacional de información topográfica a escala 1:50 000, 2025'
SGM='Servicio Geológico Mexicano · Directorio de la Minería Mexicana'
DIRECTORY='https://www.sgm.gob.mx/DirectorioMinConsulta/Graficas.jsp'
def b(f):return (D/f).read_bytes()
def j(k):return json.loads(b(k+'.json'))
def url(f):return b(f+'.url').decode().strip()
def link(f,p):return url(f+'.pdf')+'#page='+str(p)
def canon(name):
 return ''.join(c for c in unicodedata.normalize('NFKD',name.lower())if c.isalnum())

import io,zlib,struct
def members():
 raw=b('tail.bin')
 end=raw.rfind(b'PK\x06\x06')
 n,size,at=struct.unpack_from('<QQQ',raw,end+32)
 pos=end-size
 rows={}
 for _ in range(n):
  h=struct.unpack_from('<4s6H3I5H2I',raw,pos)
  assert h[0]==b'PK\x01\x02'
  pos+=46
  key=raw[pos:pos+h[10]].decode()
  ext=raw[pos+h[10]:pos+h[10]+h[11]]
  pos+=sum(h[10:13])
  start=h[-1];csize=h[8];usize=h[9]
  while ext:
   k,m=struct.unpack_from('<HH',ext)
   if k==1:
    it=iter(struct.unpack_from('<'+'Q'*(m//8),ext,4))
    usize,csize,start=(next(it) if v==0xffffffff else v for v in (usize,csize,start))
   ext=ext[4+m:]
  if not key.endswith('/'):
   f=key.split('/')[-1]
   assert f not in rows
   rows[f]=dict(path=key,start=start,size=csize,raw=usize,method=h[4],crc=h[7])
 assert pos==end
 return rows
def decode(m,raw):
 h=struct.unpack_from('<4s5H3I2H',raw)
 length=30+h[-2]+h[-1]
 assert h[0]==b'PK\x03\x04' and raw[30:30+h[-2]].decode()==m["path"]and h[3]==m['method']
 stream=raw[length:length+m['size']]
 assert m['method']in (0,8)
 out=zlib.decompress(stream,-15)if m['method']==8 else stream
 assert len(out)==m['raw'] and zlib.crc32(out)==m['crc']
 return out

@lru_cache(None)
def municipalities():
 labels=[];areas=[]
 for n in range(1,33):
  f='municipal%02d'%n
  raw=j(f)
  fields=[(r['properties']['cvegeo'],r['properties']['nomgeo'])for r in raw['features']]
  assert all(k.startswith('%02d'%n)for k,s in fields)
  labels+=fields
  shapes=sh.get_parts(sh.from_geojson(json.dumps(raw,ensure_ascii=False)))
  assert len(fields)==len(shapes)
  areas.extend(shapes)
 assert len(labels)==len(set(k for k,s in labels))
 return labels,sh.STRtree(areas)

def locate(lon,lat):
 p=sh.Point(lon,lat)
 labels,tree=municipalities()
 idx=tree.query(p,predicate='within')
 code,entity=state(lon,lat)
 if len(idx)==1:
  mun,name=labels[idx[0]]
  return code,entity,mun,name,'Interior'if code==mun[:2]else 'Boundary conflict'
 return code,entity,'','','Multiple municipalities'if len(idx)else 'No municipal interior'

LAYERS={'M':'mina_p','B':'banco_mater_p','S':'salina_a','T':'deposito_des_p'}
KINDS={'M':'Mine','B':'Material bank','S':'Salt area','T':'Waste deposit'}
PFX={'M':'XMI','B':'XBA','S':'XSA','D':'XDR'}
GEOD=pyproj.Geod(ellps='WGS84')
def shapefile(key):
 f=LAYERS[key]
 h,ids,wkb,cols=read(D/(f+'.shp'),return_fids=True)
 assert list(ids)==list(range(len(ids)))
 assert b(f+'.prj')==b('mina_p.prj') and b'Mexico_ITRF2008'in b(f+'.prj')
 geom=sh.from_wkb(wkb)
 assert sh.is_valid(geom).all() and not sh.is_empty(geom).any()
 assert len(cols[0])==len(set(cols[0]))
 return [dict(zip(h['fields'].tolist(),row))for row in zip(*cols)],geom

@lru_cache(None)
def survey():
 rows=[]
 for key,file in LAYERS.items():
  records,geom=shapefile(key)
  for n,(r,g)in enumerate(zip(records,geom,strict=True),1):
   if key=='T' and r['codigo']!=305:continue
   spot=g.representative_point()if key=='S'else g
   lon,lat=round(spot.x,8),round(spot.y,8)
   if key=='S':assert g.contains(sh.Point(lon,lat))
   code,entity,mun,town,result=locate(lon,lat)
   kind=KINDS[key]
   label=r['nom_geo']
   alt=r['nom_cono']
   spec=r.get('tipo','')
   ident=key+str(r['id'])
   review='Mapped'
   if key=='T':review='Waste only'
   elif spec=='Natural':review='Natural salt occurrence'
   elif not code:review='Check state boundary'
   name=label if label!='N/D'else alt if alt!='N/D'else kind+' · '+str(r['id'])
   rows.append(dict(id=ident,site=PFX[key]+'-'+ident if review=='Mapped'else '',decision=review,kind=kind,
      feature=r['nom_obj'],sheet_id=int(r['id']),code=int(r['codigo']),label=label,alias=alt,name=name,spec=spec,position=r['calif_pos'],
      material='Salt'if spec=='Artificial'else '',lon=lon,lat=lat,state=entity,entity=code,mun=mun,municipality=town,admin=result,
      area_m2=round(abs(GEOD.geometry_area_perimeter(g)[0]),2)if key=='S'else '',
      parts=len(sh.get_parts(g))if key=='S'else '',file=file+'.shp',row=n,locator=file+' · '+str(n),source=LAND+UPC))
 return rows

PRODUCTS={'Agregados pétreos':'Rock aggregates','Arena':'Sand','Arena sílica':'Silica sand','Arena y grava':'Sand and gravel',
'Barita':'Barite','Bentonita':'Bentonite','Cal':'Lime','Caliza':'Limestone','Caliza arcillosa':'Argillaceous limestone',
'Caliza recristalizada':'Recrystallized limestone','Caolín':'Kaolin','Carbón antracítico':'Anthracite','Cemento':'Cement',
'Cobre':'Copper','Cobre catódico':'Copper cathode','Conc. en plata':'Silver concentrate','Fierro':'Iron','Fluorita':'Fluorite',
'Fosforita':'Phosphorite','Grafito':'Graphite','Grafito amorfo':'Amorphous graphite','Hierro':'Iron','Manganeso':'Manganese',
'Mármol':'Marble','Oro':'Gold','Oro y plata (barra doree)':'Gold and silver doré','Plomo':'Lead','Sal':'Salt',
'Wollastonita':'Wollastonite','Yeso':'Gypsum','basalto':'Basalt','caliza':'Limestone','carbonato de calcio':'Calcium carbonate',
'cobre en concentrados':'Copper in concentrate','cuarzo':'Quartz','dolomita':'Dolomite','grava':'Gravel','molibdeno':'Molybdenum',
'molibdeno en concentrados':'Molybdenum in concentrate','nódulos de manganeso':'Manganese nodules','oro':'Gold','plata':'Silver',
'plata en concentrados':'Silver in concentrate','plomo':'Lead','plomo en concentrados':'Lead in concentrate','plomo y zinc':'Lead and zinc',
'riolita':'Rhyolite','tepetate':'Tepetate','zinc':'Zinc','zinc en concentrados':'Zinc in concentrate','óxido de manganeso':'Manganese oxide'}

def parsed(f):
 return fromstring(b(f).decode('utf8'if f.endswith('xls')else 'cp1252')).xpath('//tr')
def table_row(t):
 return [v.text_content().strip()for v in t.xpath('./td')]

@lru_cache(None)
def directory():
 rows=[]
 for n,(rec,report) in enumerate(zip(parsed('mines.html'),parsed('graph.xls')[1:],strict=True),1):
  label,name,area,town,items,_=table_row(rec)
  assert label=='Mina'and [label,name,area,town,items]==table_row(report)
  code=re.search(r'detOrgaM\("(\d+)"\)',rec.xpath('.//a/@onclick')[0])[1]
  f='mine'+code+'.txt'
  if not (D/f).exists():continue
  data,raw=b(f).decode('cp1252').strip().rsplit('~',1)
  fields={v.text_content().strip().rstrip(':'):(v.tail or '').strip()for v in fromstring(data).xpath('//b')}
  first=next(iter(fields))
  x,y=raw.strip().split('_')
  assert first=='MINA: '+name,(first,name)
  assert fields['Longitud X']==x and fields['Latitud Y']==y
  lon,lat=map(float,(x,y))
  ent,entity,mun,observed,admin=locate(lon,lat)
  match=canon('México'if area=='Estado de México'else area)==canon(entity) and canon(town)==canon(observed)
  review='Mapped' if match and admin=='Interior'else 'Check municipality'
  source=fields.get('Mineral(es)','')
  if items!=source:review='Check commodities'
  material=', '.join(PRODUCTS[v.strip()]for v in items.split(','))
  rows.append(dict(id='D'+code,site='XDR-D'+code if review=='Mapped'else '',decision=review,name=name,state=area,municipality=town,
   declared=items,detail=source,material=material,activity=fields.get('Actividad(es)',''),updated=fields.get('Fecha de actualización',''),
   lon=x,lat=y,entity=ent,point_state=entity,mun=mun,point_municipality=observed,admin=admin,file=f,row=n,
   locator='Minas · '+str(n)+' · idM '+code,source=DIRECTORY))
 return rows

@lru_cache(None)
def polygons():
 tw=[r for r in tab('footprints')if r['map_unit']=='MX'and r['decision']=='mapped']
 fids=[int(r['objectid'])-1 for r in tw]
 _,ids,wkb,attrs=read('tmp/footprints.shp',fids=fids,return_fids=True)
 assert list(ids)==fids and list(attrs[0])==[n+1 for n in fids]
 return tw,sh.STRtree(sh.from_wkb(wkb))
def land(x,y):
 tw,tree=polygons()
 idx=sorted(tree.query(sh.Point(x,y),predicate='within'))
 return ' '.join(tw[i]['id']for i in idx)
GRID=pyproj.Transformer.from_crs(4326,6933,always_xy=True)
def separation(r,q):
 return GEOD.inv(float(r['lon']),float(r['lat']),float(q['lon']),float(q['lat']))[2]

@lru_cache(None)
def review():
 pts=[dict(r)for r in survey()]
 records=[dict(r) for r in directory()]
 assert len(records)==133
 for r in pts+records:
  r['footprint']=land(*GRID.transform(float(r['lon']),float(r['lat'])))
 counts=Counter((r['lon'],r['lat'])for r in records)
 for r in records:
  same=[p for p in pts if p['id'][0]in 'MBS' and p['label']!='N/D'and canon(p['label'])==canon(r['name'])]
  nearby=min(pts,key=lambda t:separation(r,t)if t['site']else math.inf)
  nearest=min(same,key=lambda t:separation(r,t))if same else None
  gap=round(separation(r,nearest),2)if same else ''
  r.update(closest=nearby['id'],distance_m=round(separation(r,nearby),2),same_name=nearest['id']if same else '',same_m=gap)
  r['maus']=maus.land(float(r['lon']),float(r['lat']))
  if r['site']:
   if counts[r['lon'],r['lat']]>1:r['decision']='Shared directory point'
   elif not re.search('extracción|explotación',r['activity'],re.I):r['decision']='No extraction activity listed'
   elif not r['footprint'] and not r['maus'] and not(same and gap<=1000 and nearest['mun']==r['mun']and nearest['site']):r['decision']='No independent spatial support'
   if r['decision']!='Mapped':r['site']=''
 return pts,records

def register(put,links,table):
 points,entries=review()
 for key in LAYERS.values():
  for f in sorted(D.glob(key+'.*.block')):
   links[str(f.with_suffix('')).replace('\\','/')]=url(f.name)
 for name in ['mines.html','graph.xls',*['municipal%02d.json'%n for n in range(1,33)]]:
  links['portal69/'+name]=url(name)
 for r in points+entries:
  if not r['site']:continue
  direct=r['id'][0]=='D'
  if direct:
   method='SGM · mine directory · '+r['updated']
   status='Extraction listed · current status unknown'
   basis='Directory position screened against municipality and independent map. Feature identity unconfirmed.'
   raw=r['declared']
   f='mines.html'
  else:
   method='INEGI · CNIT 1:50,000 · 2025'
   status=('Artificial saltworks'if r['id'][0]=='S'else r['kind'])+' · activity unknown'
   basis='Interior point of mapped artificial salt area.'if r['id'][0]=='S'else 'Position · '+r['position']+'. Material unknown.'
   raw=r['spec']
   f=r['file']
  material=r['material'].partition(', ')
  put(r['site'],r['site'][:3],float(r['lon']),float(r['lat']),'Mexico',r['state'],r['name'],status,
      material[0],material[2],method,r['source'],raw,file='portal69/'+f,locator=r['locator'],
      locality=r['municipality'],position=basis)

def deposits(pts):
 raw=j("reservas")
 assert not raw['exceededTransferLimit'] and raw['spatialReference']['wkid']==4326
 assert len(raw['features'])==j('dcount')['count']==568
 repeated=Counter(f['attributes']['id']for f in raw['features'])
 idx=[p for p in pts if p['id'][0]=='T']
 for f in sorted(raw['features'],key=lambda f:f['attributes']['objectid']):
  d=f['attributes']
  x,y=d['x'],d['y']
  assert max(abs(v-f['geometry'][k])for v,k in [(x,'x'),(y,'y')])<1e-7
  ent,entity,mun,observed,admin=locate(x,y)
  oid=d['objectid']
  row=dict(id='J'+str(oid),key=d['id'],uses=repeated[d['id']],name=d['mina___planta'],detail=d['detalle'],
    status=d['estatus'].strip(),elements=d['elementos'],state=d['entidad_federativa'],municipality=d['municipio'],
    declared=str(d['clave_ent_mun']).zfill(5),mun=mun,observed=observed,lon=x,lat=y,
    footprint=land(*GRID.transform(x,y)),locator='SEMARNAT · layer 103 · OBJECTID '+str(oid),
    source=url('inventory.json').split('?')[0]+'/query?objectIds='+str(oid)+'&outFields=*&outSR=4326&f=pjson')
  near=min(idx,key=lambda t:separation(row,t))
  row.update(waste=near['id'],metres=round(separation(row,near),2),admin='Same code'if admin=='Interior'and row['declared']==mun else 'Check municipality')
  yield row

@lru_cache(None)
def pdf(f):
 import pypdfium2 as p
 with p.PdfDocument(D/(f+'.pdf'))as doc:
  return [' '.join(pg.get_textpage().get_text_bounded().split())for pg in doc]
def page(k,n):return pdf(k)[n-1]

def edition(d):
 # The published directory is organised by group. Do not import staff or contact details.
 out=[]
 locations=defaultdict(list)
 for i,t in enumerate(pdf('reg'),1):
  for m in re.finditer(r'\bMina:\s*(.{1,115}?)\s+Domicilio:',t):
   name=m[1]
   locations[canon(name)].append((i,name))
 for r in d:
  matches=locations[canon(r['name'])]
  ref=' '.join(str(n)for n,t in matches)
  out.append(dict(r,pages=ref,print_name=' | '.join(t for n,t in matches),
    print_source=link('reg',matches[0][0])if matches else ''))
 return out
PINS={'PA01':(95,405),'PB01':(139,486),'PC01':(172,577),'PA02':(454,238),
      'PB02':(501,359),'PC02':(527,435),'PD02':(559,513),'PE01':(253,711)}

def field():
 # Number each printed row, including the duplicated PE01 sample and sequence number.
 s=page('can',58)
 rows=re.findall(r'(\d{6}) (\d{7}) (?:P[A-E]|SN) [–-] \d+ (20-SONCHN-((?:P[A-E]|SN)0[12])-M\d+) (\d+) - (\d+) (\d+)',s)
 assert len(rows)==29
 tests=[]
 xy={}
 tr=pyproj.Transformer.from_crs(32612,4326,always_xy=True)
 for i,(x,y,sample,k,lo,hi,seq) in enumerate(rows,1):
  pt=complex(int(x),int(y))
  assert xy.setdefault(k,pt)==pt
  lon,lat=tr.transform(float(x),float(y))
  tests.append(dict(id='H'+str(i),seq=seq,sample=sample,profile=k,top_cm=lo,base_cm=hi,east=x,north=y,
    interpretation='Natural soil'if k.startswith('SN')else 'Island'if k=='PE01'else 'Dam 3',
    lon_test=round(lon,7),lat_test=round(lat,7),footprint=land(*GRID.transform(lon,lat)),duplicate='yes'if i==20 else '',
    locator='Table 4.1 · printed p. 41 · line '+str(i),source=link('can',58)))
 assert tests[19]['sample']==tests[18]['sample']
 return tests,xy

def fit(xy):
 import itertools,cmath
 # Screen the point pattern for a common scale and angle. Never use it to replace coordinates.
 pix={k:complex(x,-y)for k,(x,y)in PINS.items()}
 def solve(keys):
  a=sum(pix[k]for k in keys)/len(keys)
  b=sum(xy[k]for k in keys)/len(keys)
  m=sum((pix[k]-a).conjugate()*(xy[k]-b)for k in keys)/sum(abs(pix[k]-a)**2 for k in keys)
  return {k:b+m*(p-a)for k,p in pix.items()},m
 fits=[solve(pair)[0]for pair in itertools.combinations(pix,2)]
 for tol in (15,25,50):
  groups={tuple(k for k in pix if abs(v[k]-xy[k])<=tol)for v in fits}
  best,=[s for s in groups if len(s)==max(map(len,groups))]
  assert best==('PA01','PB01','PA02','PE01')
 implied,m=solve(best)
 for k,(a,b) in PINS.items():
  gaps=[abs(solve([key for key in best if key!=held])[0][k]-xy[k])for held in best]
  yield dict(id=k,px=a,py=b,east=int(xy[k].real),north=int(xy[k].imag),role='Fit'if k in best else 'Conflict',
    offset_m=round(abs(implied[k]-xy[k]),2),min_drop_m=round(min(gaps),2),max_drop_m=round(max(gaps),2),
    scale=round(abs(m),6),angle_deg=round(math.degrees(cmath.phase(m)),5),
    locator='Figure 4.1 · printed p. 40 · '+k,source=link('can',57))

def footprints(pts,entries,jales,tests):
 existing=defaultdict(list)
 own={r['site']for r in pts+entries if r['site']}
 for q in tab('footprint-points'):
  if q['record']not in own:existing[q['footprint']].append(q['record'])
 links=defaultdict(list)
 for r in pts+entries+jales:
  for tag in r['footprint'].split():links[tag].append(r)
 tw,tree=polygons()
 for i,g in enumerate(tree.geometries):
  r=tw[i];tag=r['id']
  before=' '.join(existing[tag])
  current=links[tag]
  added=' '.join(v['id']for v in current if v.get('site'))
  tail=' '.join(v['id']for v in current if v['id'][0]=='J')
  waste=' '.join(v['id']for v in current if v['id'][0]=='T')
  other=' '.join(v['id']for v in current if not v.get('site')and v['id'][0]not in 'JT')
  key='Had position'if before else 'First position'if added else 'Tailings reference'if tail else 'Waste reference'if waste else 'Other lead'if other else 'Open'
  lon,lat=float(r['longitude']),float(r['latitude'])
  code,state_name,mun,town,admin=locate(lon,lat)
  # Local projection only for the drawing. All containment tests use the raw EPSG:6933 polygon.
  utm=32600+int((lon+180)//6)+1
  proj=pyproj.Transformer.from_crs(6933,utm,always_xy=True)
  shape=sh.transform(g,proj.transform,interleaved=False)
  x,y,u,v=shape.bounds
  pitch=max(u-x,v-y)/460
  def scene(x0,y0):return [round(250+(x0-(u+x)/2)/pitch,1),round(250-(y0-(v+y)/2)/pitch,1)]
  paths=[]
  for part in sh.get_parts(shape.simplify(pitch*.8,preserve_topology=True)):
   for ring in [part.exterior,*part.interiors]:
    paths.append('M'+' '.join('%g,%g'%tuple(scene(*p))for p in ring.coords)+'Z')
  marks={z['id']:scene(*proj.transform(*GRID.transform(float(z['lon']),float(z['lat']))))for z in current}
  if tag=='TW-3516':
   assert utm==32612
   for z in tests:marks[z['profile']]=scene(int(z['east']),int(z['north']))
  yield dict(id=tag,state=state_name,municipality=town,screen=key,area_m2=r['area_m2'],before=before,added=added,
   deposits=tail,waste=waste,other=other,epsg=utm,m_per_unit=round(pitch,6),paths=''.join(paths),
   points=json.dumps(marks,separators=(',',':')),locator='Tang & Werner · OBJECTID '+r['objectid'],source='https://doi.org/10.5281/zenodo.7894216')

# Positions of the two N2 headers are separate. Species attribution needs a second source.
TABLE="""Lucy Qz Magma /L-1|250-260|257|550-481|505|55-63||||||20
Lucy Qz Magma /L-2|260-565|350|525-540|530|58-61||||||25
Lucy Qz Magma /L-3|240-565|400|-22 a -25|-23|23-26||||||30
Lucy Qz Mena /L-4|337-500|420|300-550|525|37-63||||||23
Lucy Qz Mena /L-5|330-389|340|-15 a -17|-16|19-20||||||40
Lucy Qz Mena /L-6|326-331|330|-15 a -16|-15.7|19-19.5||||||50
Maria Qz Magma/M-1|299-408|380|180-380|340|30-42|81|0.5||1|17.5|18
Maria Qz Magma/M-2|310-405|390|316-352|345|38-41|100|||||26
Maria Qz Magma/M-3|390-510|450|-11 a -17|-15|15-20||||||35
Maria Qz Mena/M-4|260-361|345|250-350|300|33-40||||||25
Maria Qz Mena/M-5|180-290|200|-11 a -12|-11.8|15-16||||||20
Maria Qz Mena/M-6|172-181|175|-11 a -11.5|-11.2|15-15.5|92|8||||34
CARIDAD Qz Mena/C-5||||||96|0.4||2.6|1|Ccp, He, Ru
CANANEA Qz Mena/4A||||||100|||||He
CANANEA Qz Mena/5A||||||80||20|||Ccp, He
CANANEA Qz Mena/6A||||||81||19|||Ccp"""
def fluids():
 for f in ('lucy','lucy2'):
  s=page(f,6).split('Distrito/mina')[1].split('Tabla 1. Resultados')[0]
  assert 'CO2 CH4 N2 H2S N2'in s
  assert ''.join(TABLE.replace('|','').split())==''.join(s.rsplit('% Mol',1)[1].split())
 rows=[];cells=[]
 for i,line in enumerate(TABLE.splitlines(),1):
  head,th,mt,phase,mp,sal,*gases,notes=line.split('|')
  assert len(gases)==5
  sample=head.split('/')[1]
  location={'Lucy':'Lucy','Maria':'María','CARIDAD':'La Caridad','CANANEA':'Cananea'}[head.split()[0]]
  ref='Table 1 · printed p. 203 · '+sample
  issues={'L-1':'Descending halite interval retained as printed.',
     'M-1':'Last heading says N₂. Results and conclusions identify 17.5 as H₂. Check spectrum before reuse.',
     'M-2':'100 is relative to gases measured. No pure bulk fluid implied.',
     'C-5':'Last heading repeats N₂. No assignment to H₂ from another mine.',
     '4A':'He denotes hematite. The gas column reports CO₂.'}
  rows.append(dict(id=sample,place=location,host='Quartz',setting='Magmatic'if 'Magma'in head else 'Ore',
   n=notes if th else '',Th_C=th,mean_Th_C=mt,method=('Ice melting'if phase.startswith('-')else 'Halite dissolution')if phase else '',
   transition_C=phase,mean_transition_C=mp,salinity_wt_NaCl_eq=sal,observations=notes if not th else '',
   gas_total=sum(float(x)for x in gases if x)if any(gases)else '',
   issue=issues.get(sample,''),locator=ref,source=link('lucy',6),discussion=link('lucy',7),other=link('lucy2',6)))
  for n,(gas,val)in enumerate(zip(['CO2','CH4','N2','H2S','N2'],gases,strict=True),1):
   if not val:continue
   cells.append(dict(id=sample+'-'+str(n),sample=sample,place=location,gas_column=n,printed=gas,relative_mol_pct=val,
     reading='H2 in text'if n==5 and sample=='M-1'else 'Unresolved'if n==5 else gas,
     locator=ref+' · gas '+str(n),method='Raman · LabRam Dilor · 514.5 nm',source=link('lucy',6)))
 return rows,cells

def growth():
 facts=[
 (1,'Potassic and propylitic alteration','Phyllic and argillic alteration','Authors’ sequence','Order within either pair unspecified.'),
 (1,'Hypogene alteration','Supergene silica, clay and alunite','Replacement','Abstract describes replacement of earlier assemblages.'),
 (10,'Pyrite rim','Chalcocite','SEM · Fig. 6a','Less than 10% replacement in the image description.'),
 (10,'Pyrite crystal','Chalcocite','SEM · Fig. 6b','More than 60% replacement with pyrite remnants. Separate grain. Galena is also present.'),
 (8,'Chalcocite','Brochantite-rich mixture','Replacement','Malachite, tenorite and cuprite occur in the mixture. Internal order uncertain.'),
 (8,'Chalcocite','Copper sulfates','Authors’ sequence','Acidic conditions inferred in the first step.'),
 (8,'Sulfate stage','Carbonate stage','Authors’ sequence','Neutralization inferred. No inclusion tied to either step.'),
 (8,'Carbonate stage','Renewed oxidation','Authors’ sequence','Partial destruction of earlier chalcocite and sulfates.'),
 (11,'Cuprite','Secondary copper minerals','Replacement','Occasional. Do not assign all listed minerals to each grain.'),
 (11,'Hypogene pyrite and other sulfides','Chalcocite','Nested remnants','Older sulfide cores inside surviving chalcocite.'),
 (11,'Chalcocite','Oxidized copper minerals','Nested remnants','Chalcocite remnants inside oxidation products.')]
 for n,(p,early,late,mode,limit)in enumerate(facts,1):
  yield dict(id='G'+str(n),place='Milpillas',earlier=early,later=late,basis=mode,limit=limit,locator='Printed p. '+str(367+p)+' · '+mode,
   page_text_sha256=sha(page('son',p).encode()),source=link('son',p))

def originals():
 names={'794551163047.json':CREDIT,'inventory.json':'SEMARNAT · Depósitos de jales 103','reservas.json':'SEMARNAT · geometry and attributes',
        'dcount.json':'SEMARNAT · control count','smeta.pdf':SGM+' · metadata and conditions','reg.pdf':SGM+' · 2026 edition',
        'mines.html':SGM+' · Minas','graph.xls':SGM+' · results export','gg.js':SGM+' · request and coordinate keys',
        'can.pdf':'López Mendoza (2023) · UNAM · Table 4.1 and Figure 4.1',
        'lucy.pdf':'González-Partida et al. (2013) · SciELO','lucy2.pdf':'González-Partida et al. (2013) · UNAM',
        'son.pdf':'Noguez-Alcántara et al. (2007) · Milpillas','tail.bin':CREDIT+' · ZIP64 directory'}
 for i in range(1,33):names['municipal%02d.json'%i]='INEGI · Marco Geoestadístico · municipalities'
 for r in directory():names[r['file']]=SGM+' · '+r['locator']
 archive=members()
 for file in archive:
  if file.partition('.')[0]in LAYERS.values()or file.startswith(('metadato','ddtopografico')):
   names[file+'.block']=CREDIT+' · '+file
 for name,credit in names.items():
  key=name.removesuffix('.block')
  info=archive.get(key,{})
  post=b(name+'.post').decode()if (D/(name+'.post')).exists()else ''
  span=b(name+'.range').decode()if (D/(name+'.range')).exists()else ''
  if info:
   assert decode(info,b(name))==b(key)
   assert int(span.split()[1].split('-')[0])==info['start']
  yield dict(file=name,bytes=len(b(name)),sha256=sha(b(name)),source=url(name),accessed=b(name+'.time').decode().strip(),
   credit=credit,post=post,content_range=span,member=info.get('path',''),crc32=info.get('crc',''),member_bytes=info.get('raw',''),
   member_sha256=sha(b(key))if info else '')
NAMES='survey entries deposits land samples fit fluids gas growth sources'.split()
def datasets():
 from kalba import stringify
 p,d=review()
 changes={v['id']:v['point_code']or 'unassigned'for v in tab('point-review')}
 pts=[dict(r,world=changes.get(r['site'],''))for r in p]
 records=[dict(r,world=changes.get(r['site'],''))for r in edition(d)]
 tail=list(deposits(p))
 samples,xy=field()
 tables=(pts,records,tail,footprints(p,d,tail,samples),samples,fit(xy),*fluids(),growth(),originals())
 return {k:stringify(rows)for k,rows in zip(NAMES,tables,strict=True)}

FIELDS='id site decision kind label alias name spec position lon lat state mun municipality area_m2 row footprint world'.split()
def compact(d):
 reduced={k:[{a:v for a,v in t.items()if v and not a.endswith('sha256')}for t in rows]for k,rows in d.items()
          if k not in ('survey','sources')}
 reduced['fields']=FIELDS
 reduced['survey']=[[v[k]for k in FIELDS]for v in d['survey']]
 return reduced

def build(table):
 d=datasets()
 for k,v in d.items():table('Vugg-Cananea-'+k+'.csv',v)
 return compact(d)
