"""INEGI mine symbols, material sources and independent laboratory evidence.
Run inside source/occurrences with the original downloads in olav68/.
"""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from zipfile import ZipFile
import csv, hashlib, io, json, math, re, struct, pyproj
from lxml import etree
from lxml.html import fromstring
import shapely as sh

D=Path('olav68')
def b(name):return (D/name).read_bytes()
def j(name):return json.loads(b(name+'.json'))
def url(name):return b(name+'.url').decode().strip()
def sha(data):return hashlib.sha256(data).hexdigest()
def digest(name):return sha(b(name))
def page_url(f,i):return url(f)+'#page='+str(i)
def tab(key):
 with Path('../../Vugg-'+key+'.csv').open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))

def products():
 results={}
 for f in sorted(D.glob('book*.json')):
  d=json.loads(f.read_bytes())
  if not d.get('success'):continue
  t=d['info']['generales']
  if t.get('desc_escala')=='1:250 000' and 'vectoriales geológicos' in t['titulo'].lower()and any(v['extension']=='SHP'for v in t['formatos']):results[f.stem[4:]]=t
 return results
def db(v):
 length,head,width=struct.unpack_from('<IHH',v,4)
 fields=[]
 for k in range(32,head-1,32):
  name=v[k:k+11].strip(b'\0').decode()
  fields.append((name,v[k+16]))
 assert sum(w for _,w in fields)==width-1
 for i in range(length):
  offset=head+i*width
  assert v[offset]==32
  line={}
  n=offset+1
  for k,w in fields:
   line[k]=v[n:n+w].decode('cp1252').strip();n+=w
  yield line
def unpack(f):
 z=ZipFile(D/f)
 for k in z.namelist():
  if k.lower().endswith('.zip'):z=ZipFile(io.BytesIO(z.read(k)));break
 paths=[p for p in z.namelist()if p.lower().endswith('ptg.dbf')or (f=='national.zip' and p.endswith('.dbf'))]
 if not paths:return '',{}
 assert len(paths)==1,(f,paths)
 key=paths[0][:-4]
 files={p[-3:].lower():p for p in z.namelist()if p[:-4]==key}
 return key,{ext:z.read(p)for ext,p in files.items()}

ROCK='''Aluminio Aluminum
Anhidrita Anhydrite
Antimonio Antimony
Arsénico Arsenic
Asbesto Asbestos
Azufre Sulfur
Barita Barite
Bauxita Bauxite
Bentonita Bentonite
Berilio Beryllium
Bismuto Bismuth
Bitumen Bitumen
Bórax Borax
Calcita Calcite
Calcita_óptica Optical calcite
Caolín Kaolin
Carbón Coal
Circonio Zirconium
Cobalto Cobalt
Cobre Copper
Corindón Corundum
Cromita Chromite
Cromo Chromium
Cuarzo Quartz
Dolomita Dolomite
Estaño Tin
Estroncio Strontium
Fluorita Fluorite
Fosforita Phosphorite
Grafito Graphite
Halita Halite
Hierro Iron
Magnesio Magnesium
Magnesita Magnesite
Manganeso Manganese
Mercurio Mercury
Molibdeno Molybdenum
Montmorillonita Montmorillonite
Mármol Marble
Níquel Nickel
Oro Gold
Plata Silver
Plomo Lead
Potasa Potash
Selenio Selenium
Silicio Silicon
Silvita Sylvite
Sulfatos Sulfates
Talco Talc
Titanio Titanium
Topacio Topaz
Torio Thorium
Tungsteno Tungsten
Turquesa Turquoise
Uranio Uranium
Vanadio Vanadium
Vermiculita Vermiculite
Wollanstonita Wollastonite
Wollastonita Wollastonite
Yeso Gypsum
Zinc Zinc
Ópalo Opal'''
EN={k.replace('_',' '):v for k,v in (line.split(' ',1)for line in ROCK.splitlines())}
EN.update(dict.fromkeys(('N/A','Ninguno','N/D','Otro'),''))
USES={'Relleno':'Fill','Agregados':'Aggregates','Industrial':'Industrial use','Mampostería':'Masonry',
      'Acabados':'Finishes','Desconocido':'Unknown','Otro':'Other','Arena':'Sand','Ladrillera':'Brickmaking',
      'Grava':'Gravel','Trituración':'Crushing','Balasto':'Ballast','N/A':''}
LAND='https://www.inegi.org.mx/app/biblioteca/ficha.html?upc='
COUNTRY='702825267612'
@lru_cache(None)
def projection(zone):
 if zone==0:
  src=pyproj.CRS.from_wkt(unpack('national.zip')[1]['prj'].decode())
  assert src.datum.name=='International Terrestrial Reference Frame 1992'
  return pyproj.Transformer.from_crs(src,4326,always_xy=True)
 # NAD27 to WGS84 (18), Mexico onshore three translations. Avoid machine-specific grid shifts.
 return pyproj.Transformer.from_pipeline(
   f'+proj=pipeline +step +inv +proj=utm +zone={zone} +ellps=clrk66 +step +proj=push +v_3 '
   '+step +proj=cart +ellps=clrk66 +step +proj=helmert +x=-12 +y=130 +z=190 '
   '+step +inv +proj=cart +ellps=WGS84 +step +proj=pop +v_3 +step +proj=unitconvert +xy_in=rad +xy_out=deg')

def readpoints(files):
 p,s=files['shp'],files['shx']
 assert all(struct.unpack_from('<I',v,32)[0]==1 for v in (p,s))
 assert len(s)==100+8*struct.unpack_from('<I',files['dbf'],4)[0]
 for n,line in enumerate(db(files['dbf']),1):
  at,size=struct.unpack_from('>II',s,92+8*n)
  assert size==10 and struct.unpack_from('>II',p,2*at)==(n,size)
  code,x,y=struct.unpack_from('<Idd',p,2*at+8)
  assert code==1
  yield n,line,x,y

@lru_cache(None)
def boundary():
 t=j('states')
 assert len(t['features'])==32
 names=[(e['properties']['cvegeo'],e['properties']['nomgeo'])for e in t['features']]
 shapes=sh.from_geojson(json.dumps(t,ensure_ascii=False))
 geoms=sh.get_parts(shapes)
 return names,sh.STRtree(geoms)

def state(x,y):
 names,index=boundary()
 candidates=index.query(sh.Point(x,y),predicate='within')
 return names[candidates[0]]if len(candidates)==1 else ('','')

@lru_cache(None)
def geology():
 pts=[];sheets=[]
 books=products()
 assert len(books)==143
 for k,meta in [(COUNTRY,j('mxmeta2')['info']['generales']),*books.items()]:
  nat=k==COUNTRY
  f='national.zip'if nat else 'carta'+k+'.zip'
  key,files=unpack(f)
  prefix='N'if nat else 'D'+k[6:]+'-'
  sheet='National'if nat else meta['clave_carta']
  zone=0 if nat else int(sheet[1:3])
  label='Mexico'if nat else meta['titulo'].split('serie I.')[-1].strip()
  src=LAND+k
  assert url(f)=='https://www.inegi.org.mx'+next(a for a in meta['formatos']if a['extension']=='SHP')['url']['valor']
  archive=ZipFile(D/f)
  mfile,=[n for n in archive.namelist() if n.lower().endswith('geologia.html'if nat else 'dconj250ge.rtf')]
  raw=archive.read(mfile)
  assert (b'International Terrestrial Reference Frame of 1992'if nat else b'NAD27')in raw
  tally=Counter()
  for n,t,x,y in (readpoints(files) if files else []):
   what=t['ENTIDAD'];tally[what]+=1
   if what not in ('MINA','BANCO DE MATERIAL','ZONA GEOTÉRMICA','APARATO VOLCÁNICO'):continue
   if not nat and what=='APARATO VOLCÁNICO':continue
   assert nat or not files.get('prj')
   if nat:assert n==int(t['OBJECTID'])
   a,c=map(float,[t['X_COORD'],t['Y_COORD']])
   lon,lat=map(lambda v:round(v,7),projection(zone).transform(x,y))
   code,area=state(lon,lat)
   minerals=[t[m+'_MINERAL']for m in ('P','S','T')]
   use=t.get('USO','N/A')
   en=[EN[u]for u in minerals if EN[u]]
   if use in ('Arena','Grava')and not en:en.append(USES[use])
   kind={'MINA':'Mine','BANCO DE MATERIAL':'Material bank','ZONA GEOTÉRMICA':'Geothermal zone','APARATO VOLCÁNICO':'Volcanic centre'}[what]
   pts.append(dict(id=prefix+str(n),site='',kind=kind,state=code,area=area,upc=k,sheet=sheet,edition=meta['edicion'],row=n,
     fc=t['FC'],entity=what,type=t['TIPO'],primary=minerals[0],secondary=minerals[1],third=minerals[2],use=use,
     material=', '.join(en),purpose=USES[use],x=x,y=y,dbf_x=a,dbf_y=c,grid_offset_m=round(math.hypot(x-a,y-c),3),
     zone=zone or '',lon=lon,lat=lat,decision='',group='',coincident='',file=f,locator=key+' · '+str(n),source=src))
  sheets.append(dict(id=k,sheet=sheet,title=label,edition=meta['edicion'],scale=meta['desc_escala'],
    reference='ITRF92 · Lambert'if nat else 'ITRF92 in PRJ · NAD27 in RTF'if 'prj'in files else 'NAD27 · UTM '+str(zone)+'N',
    layer=key,points=sum(tally.values()),mines=tally['MINA'],banks=tally['BANCO DE MATERIAL'],thermal=tally['ZONA GEOTÉRMICA'],
    volcanoes=tally['APARATO VOLCÁNICO'],shp_sha256=sha(files['shp'])if files else '',dbf_sha256=sha(files['dbf'])if files else '',
    file=f,locator=mfile,source=src))
 return pts,sheets
def mapped():
 pts,sheets=geology()
 positions=defaultdict(list);symbols=defaultdict(list)
 for r in pts:
  r['decision']='Context only'
  if r['kind']not in ('Mine','Material bank'):continue
  assert r['state']
  key=r['zone'],r['x'],r['y']
  positions[key].append(r)
  symbols[(*key,r['fc'])].append(r)
 assert len(symbols)==6226 and len(positions)==6159
 for key,lines in symbols.items():
  # Fold only the identical symbol at the exact native point. Keep all row addresses.
  assert len({(r['kind'],r['primary'],r['secondary'],r['third'],r['use'],r['lon'],r['lat'])for r in lines})==1
  main=min(lines,key=lambda r:(r['edition'],r['row']))
  src='MXB' if main['kind']=='Material bank' else 'MXD' if main['zone'] else 'MXN'
  site=src+'-'+main['id']
  group=' '.join(r['id']for r in lines)
  others=' '.join(r['id']for r in positions[key[:3]]if r['fc']!=main['fc'])
  for r in lines:r.update(site=site,group=group,coincident=others,decision='Mapped' if r is main else 'Repeated symbol')
 return pts,sheets

def register(put,links,table):
 pts,sheets=mapped()
 for name in ['states.json','national.zip']+['carta'+s['id']+'.zip' for s in sheets[1:]]:
  links['olav68/'+name]=url(name)
 for r in pts:
  if r['decision']!='Mapped':continue
  tag=r['site'].split('-')[0]
  ref=r['sheet']if r['zone']else r['area']
  label=r['kind']+' · '+ref+' · '+str(r['row'])
  loc=r['locator']+' · FC '+r['fc']
  fields=[r[k]for k in ('primary','secondary','third','use') if r[k]!='N/A']
  status='Mapped '+('material source' if tag=='MXB'else 'mine symbol')+' · activity unknown'
  method='INEGI · '+('1:250,000'if r['zone']else '1:1,000,000')+' · '+str(r['edition'])
  names=r['material'].split(', ')
  put(r['site'],tag,r['lon'],r['lat'],'Mexico',r['area'],label,status,names[0],', '.join(names[1:]),
      method,r['source'],' / '.join(fields),file='olav68/'+r['file'],locator=loc,locality=r['sheet'],
      position='Cartographic reference. No mine name, operation dates or production inferred.')

@lru_cache(None)
def page(f,n):
 import pypdfium2 as pdf
 with pdf.PdfDocument(D/f)as book:
  p=book[n-1]
  return ' '.join(p.get_textpage().get_text_bounded().split())

# Ordered labels and Ag annotations read on Fig. 1 E,G. Ranges are a reconstruction.
IDS='A1–8 A9–12 A13–15 A16 A17–18 A19 A20–23 A24–25 A26–28 A29–31 B1–3 B4–5 B6–10 B11 B12–14 B15 B16–17 B18–19'.split()
AG='27 15 23 1.0 6.6 1.7 1.5 3.2 3.0 0.5 1.8 <1.2 10 <1.1 9.1 3.6 <0.5 <0.7'.split()
def silver():
 doc=etree.fromstring(b('ag.xml'))
 head,*lines=[[''.join(c.itertext())for c in row]for row in doc.xpath('//tr')]
 assert head[4:]=='Li Mg Cl K Ca Mn Cu Zn Sr Ag Sb Ba Pb Bi'.split()
 matrix=page('article.pdf',4).split(' Ag Sb Ba Pb Bi ')[1].split(' Note:')[0].replace(',','<')
 assert matrix.split()==sum(lines,[])
 assert hashlib.md5(b('article.pdf')).hexdigest()==j('openlinks')['pdf_url'].split('md5=')[1]
 copy,=j('fgmeta')['files']
 assert copy['computed_md5']==hashlib.md5(b('article.pdf')).hexdigest()
 groups=[];cells=[]
 for i,(a,label,ag) in enumerate(zip(lines,IDS,AG,strict=True),1):
  assert int(a[0])==i and a[13]==ag
  count,s,th=a[1:4]
  lo,hi=label[1:].split('–')[0],label[1:].split('–')[-1]
  assert int(hi)-int(lo)+1==int(count)
  pop,=[n for n,l,h in [(1,13.5,17.1),(2,6.9,10.6),(3,.6,6.2)]if l<=float(s)<=h]
  key='F'+str(i)
  k,ca,cl=map(float,(a[7],a[8],a[6]))
  def ratio(c,m):return round((2*c/40.078+m/39.0983)/(cl/35.45),5)
  loc=f'Table 1 · assemblage {i}'
  origin=page_url('article.pdf',4)
  groups.append(dict(id=key,host='Quartz',locality='Cerro Proaño · Fresnillo',figure_ids=label,
    panel='1E'if i<11 else '1G',n=count,NaCl_eq_wt_pct=s,band=pop,Th_C=th,Ag_ppm=ag,
    partial_charge=ratio(ca,k),reduced_charge=ratio(.7*ca,.5*k),
    issue={3:'Text assigns later Type 1 to A13–15. Figure labels and chemistry suggest Type 2. Timing unresolved.',
           9:'A26–28 falls in the high range. No substitution for A13–15.',
           10:'No Th. Do not read a temperature from the baseline in Fig. 2.'}.get(i,''),
    locator=loc,source=origin,figure=page_url('article.pdf',3),discussion=page_url('article.pdf',2)))
  for element,raw in zip(head[4:],a[4:],strict=True):
   cells.append(dict(id=key+'-'+element,group=key,element=element,ppm=raw,
     basis='Derived chloride standard'if element=='Cl'else 'Lowest detection limit'if raw.startswith('<')else 'LA-ICP-MS mean',
     locator=loc+' · '+element,source=origin))
 return groups,cells

def average(groups):
 for method in ('Assemblages','N weighted'):
  for fill in ('Zero','Printed limit'):
   s=n=0
   for r in groups:
    w=int(r['n'])if method=='N weighted'else 1
    z=r['Ag_ppm'];n+=w
    if fill!='Zero' or z[0]!='<':s+=float(z.strip('<'))*w
   yield dict(id='W'+method[0]+fill[0],method=method,substitution=fill,denominator=n,Ag_ppm=round(s/n,4),
     text_ppm=14,locator='p. 2 · silver discussion and Table 1',source=page_url('article.pdf',2))

# Read the rows in order. Use visual column positions to distinguish Ph and the two salt scales.
DEPOSITS=[('Buenavista',2),('La Aurora',5),('Korea',3),('Daniela',2),('Aguachile',3),
          ('Cuatropalmas',4),('La Fácil',4),('Las Alicias',6),('El Pilote',9)]
def coahuila():
 for p in (14,15):
  seq=page('coah.pdf',p).replace('to1','to 1').replace('−','-')
  pattern=(r'(fluorite & calcite|fluorite|calcite|garnet) (\d+) (L \+ V(?: \+ HC| \(HC\)| \+ S| \*)?|HC) '
           r'(\d+(?: to \d+)?) (\d+)([ .0-9to\-]*)')
  hits=list(re.finditer(pattern,seq))
  assert len(hits)==(29 if p==14 else 9)
  for n,m in enumerate(hits,1):
   idx=n if p==14 else 29+n
   name=[k for k,nr in DEPOSITS for _ in range(nr)][idx-1]
   host,count,phase,th,mean,suffix=m.groups()
   ca='*'in phase
   unit='wt% CaCl2'if ca else 'wt% NaCl equivalent'
   mode='Halite dissolution'if phase.endswith(' S')else 'Ice melting'
   parts=re.sub(' (to|o) ',r'_\1_',suffix.strip()).split()
   parts=[x.replace('_',' ')for x in parts]
   ph=parts.pop(0)if len(parts)==5 else ''
   if not parts:
    assert 'HC'in phase
    parts=['']*4;unit=mode=''
   tm,s,mt,ms=parts
   detail=['late veinlets','stockwork',*['stratabound']*5,'skarn','skarn'][n-1] if p==15 else ''
   yield dict(id='C'+str(idx),deposit=name,family='MVT-like'if idx<=10 else 'Late hydrothermal'if idx<=29 else 'Fluorite skarn',
      setting=detail,host=host,n=count,phases=phase,Th_C=th,mean_Th_C=mean,Ph_bar=ph,process=mode,
      transition_C=tm,mean_transition_C=mt,salt_unit=unit,salinity=s,mean_salinity=ms,
      issue='Single range cell differs from mean'if idx==3 else 'Printed connector o' if ' o 'in tm else '',
      source=page_url('coah.pdf',p),locator=f'Table 1 · p. {p} · data row {n} (skip totals)')

def pilote():
 body=page('pilote.pdf',7).replace('\x03','-').replace('type 4','Type 4')
 pat=r'(Prograde|Retrograde) in (limestone|rhyolite) Fluorite (\w+) Type (\d) (\d+) '
 items=list(re.finditer(pat,body))
 assert len(items)==9
 for n,i in enumerate((0,2,4,6,7,8),1):
  event,wall,color,kind,count=items[i].groups()
  def spans(k):
   end=items[k+1].start()if k+1<len(items)else len(body)
   return re.findall(r'-?\d+(?:\.\d+)? to -?\d+(?:\.\d+)?',body[items[k].end():end])
  th,tf,sal,*more=spans(i)
  extra=spans(i+1)if i<6 else []
  assert len(extra)==[0,2,5,0,0,0][n-1]
  h,s=(more+['',''])[:2]
  if n==2:extra=[extra[0],'',extra[1]]
  a,c,d,e,f=(extra+['']*5)[:5]
  issue=['Text also gives 0.3–6.2 wt% CaCl2. Table leaves CaCl2 blank.',
    '§6.1.1 reports heating only, Th 160–325 °C, KCl 4.1–4.9 and NaCl 22.1–22.9 wt%, 31.7–32.5 wt% total NaCl equivalent. Salt split unresolved.',
    '§6.1.1 gives Th to 424 °C and treats KCl as negligible. Check duplicated sylvite and halite intervals against Type 3.',
    '§6.2 gives 2.2 wt% NaCl equivalent.','§6.2 gives 13.6–15.6 wt% NaCl equivalent.','§6.2 gives rounded salinity.'][n-1]
  yield dict(id='P'+str(n),deposit='El Pilote',event=event,wall=wall,host='Fluorite · '+color,type=kind,n=count,Th_C=th,
      Tf_C=tf,NaCl_wt_pct_as_labelled=sal,hydrohalite_C=h,KCl_wt_pct=s if n==2 else '',CaCl2_wt_pct=s if n==3 else '',
      sylvite_C=a,solid2_C=c,halite_C=d,solid4_C=e,solid5_C=f,issue=issue,discussion=page_url('pilote.pdf',5 if n<=3 else 6),
      locator=f'Table 2 · p. 348 · population {n}',source=page_url('pilote.pdf',7))

def growth():
 # Only ordered edges. A common locality or a shared host cannot date an individual analysis.
 for n,(f,p,place,ref,first,last,basis) in enumerate([
  ('article',2,'Cerro Proaño','Results · Fig. 1E,G','Oscillatory quartz core','Banded quartz','SEM-CL · successive overgrowth'),
  ('article',2,'Cerro Proaño','Results · Fig. 1E,G','Banded quartz','Sector-zoned quartz','SEM-CL · patchy dissolution textures in brighter sector zones'),
  ('article',2,'Cerro Proaño','Results · Fig. 1E,G','Sector-zoned quartz','Bright mottled quartz','SEM-CL · late overgrowth'),
  ('article',2,'Cerro Proaño','Results · Fig. 1E','Oscillatory quartz core','Fracture with bright quartz','Core cut by cracks. Inclusion numbering disputed.'),
  ('article',2,'Cerro Proaño','Results · Fig. 1E','Fracture with bright quartz','Later growth zones','Overgrown cracks. Exact correspondence to other sample unresolved.'),
  ('pilote',4,'El Pilote','§5 · Fig. 3','Garnet-bearing skarn with green fluorite','Retrograde veins including fluorite','Fracture assemblage cuts both skarn zones.'),
  ('pilote',6,'El Pilote','§6.2','Purple retrograde fluorite','White retrograde fluorite','Explicit early and late phases. No order within purple by wall rock.'),
  ('coah',8,'La Fácil','Fig. 4B–C','Stalactitic fluorite','Brecciation','Broken early growth'),
  ('coah',8,'La Fácil','Fig. 4B–C','Brecciation','Fluorite cement','Later cement'),
  ('coah',8,'Las Alicias','Fig. 4D','Botryoidal skeletal fluorite','Brecciation','Later disruption'),
  ('coah',8,'Las Alicias','Fig. 4F','Brecciated MVT-like fluorite','Carnotite fracture lining','Mineralized fractures'),
  ('coah',8,'El Caracol','Fig. 4E','Zebra fluorite','Brown fluorite and calcite','Crosscutting. Relative timing within the pair unknown.'),
  ('coah',10,'Near Las Alicias','Fig. 5C','Rhyodacite magmatic minerals','Carnotite and calcite','Replacement'),
  ('coah',10,'Aguachile area','Fig. 5E','MVT-like fluorite','Euhedral fracture lining','Overgrowth'),
  ('coah',10,'Aguachile area','Fig. 5E','Euhedral fracture lining','Iron oxyhydroxides and V–Mo–P mineralization','Later generation in caption'),
  ('coah',10,'Aguachile area','Fig. 5F','MVT-like fluorite breccia','Fluorite–U–V–Mo–P stringer','Crosscutting. District scope only.')],1):
  yield dict(id='G'+str(n),place=place,earlier=first,later=last,basis=basis,locator=ref,source=page_url(f+'.pdf',p),
    page_text_sha256=sha(page(f+'.pdf',p).encode()))

def comparison(pts):
 main=[r for r in pts if r['decision']=='Mapped']
 detail=[r for r in main if r['zone']]
 tree=sh.STRtree([sh.Point(r['lon'],r['lat'])for r in detail])
 ell=pyproj.Geod(ellps='WGS84')
 for r in main:
  if r['zone']:continue
  x,y=r['lon'],r['lat']
  for i in sorted(tree.query(sh.box(x-.015,y-.015,x+.015,y+.015))):
   t=detail[i]
   dist=ell.inv(x,y,t['lon'],t['lat'])[2]
   if dist>1000:continue
   a,c=[set(v['material'].split(', '))-{''} for v in (r,t)]
   match='Missing label'if not a or not c else 'Same set'if a==c else 'Shared label'if a&c else 'Different labels'
   yield dict(id=r['id']+'-'+t['id'],national=r['id'],detail=t['id'],metres=round(dist,2),relation=match,
     common=', '.join(sorted(a&c)),left=r['material'],right=t['material'],source=r['source'],sheet_url=t['source'])

def directory():
 with ZipFile(D/'sector.zip')as z:
  name,=[s for s in z.namelist()if s.lower().endswith('.csv')and 'denue_inegi'in s.lower()]
  rows=list(csv.DictReader(io.StringIO(z.read(name).decode('cp1252'))))
 assert len(rows)==3380
 counts=Counter((v['CVE_ENT'],v['ENTIDAD'],v['CODIGO_ACT'],v['NOMBRE_ACT'])for v in rows)
 examples=[v for v in rows if v['ID']in ('6724805','11770837')]
 assert len(examples)==2 and all(v['CODIGO_ACT']=='212232'and v['CVEGEO'].startswith('32010')for v in examples)
 apart=pyproj.Geod(ellps='WGS84').inv(*(float(z[k])for z in examples for k in ['LONGITUD','LATITUD']))[2]
 assert apart<1
 for (code,area,key,label),n in sorted(counts.items()):
  yield dict(id=code+'-'+key,area=area,code=key,activity=label,n=n,
    example_m=round(apart,3)if (code,key)==('32','212232')else '',locator=name,source=url('sector.zip'))

def harbour():
 # Check shared attributes on all 436 records by GIS key before filtering. The KML geometry is not a quarry locator.
 a=etree.fromstring(b('inventory.kml'))
 kml={e.findtext('.//{*}SimpleData[@name="gid"]'):dict(name=e.findtext('{*}name'),
      **{s.get('name'):s.text for s in e.findall('.//{*}SimpleData')})for e in a.iterfind('.//{*}Placemark')}
 z=ZipFile(D/'inventory.zip')
 table=list(db(z.read('Whaling_station_inventories.dbf')))
 assert len(table)==len(kml)==len(set(t['gid']for t in table))==436
 assert all({k:v for k,v in r.items() if k!='id'}==kml[r['gid']]for r in table)
 gis={int(r['basberg_id']):r for r in table if r['station']=='Prince Olav Harbour'}
 assert set(gis)==set(range(1,48))-{35}
 reports={}
 for p in [267,268]:
  s=page('thesis.pdf',p).split('(2009). ')[-1].split(' The organisation of production')[0]
  r=re.split(r'(?<!\d)(\d{1,2}) – ',s)
  reports.update({int(n):(label.strip(),p) for n,label in zip(r[1::2],r[2::2])})
 parts=re.split(r'(\d{1,2})\s*\.{5,}\s*',page('survey.pdf',89))
 plan={int(n):label.strip()for n,label in zip(parts[1::2],parts[2::2])}
 assert len(reports)==95 and reports[91][0]=='Quarry'and len(plan)==38
 # Same number is only a display device. No identity links or coordinates carried across.
 for n in range(1,96):
  label,p=reports[n]
  g=gis.get(n,{})
  yield dict(id='H'+str(n),number=n,feature=label,plan=plan.get(n,''),basberg=g.get('name',''),gid=g.get('gid',''),
    locator='Gustafsson · p. '+str(p-15)+' · feature '+str(n),source=page_url('thesis.pdf',p),
    plan_source=page_url('survey.pdf',89),gis_source=url('inventory.kml'))

def sources(sheets):
 raw={'national.zip':'INEGI · Continuo Nacional 2002','mxmeta2.json':'INEGI · national catalogue entry',
  'states.json':'INEGI · Marco Geoestadístico','mxterms.html':'INEGI · use terms','sector.zip':'INEGI · DENUE · sector 21',
  'zona.pdf':'Consejo de Recursos Minerales · Fresnillo F13-B47','district.pdf':'SGM · geological map F13-B47',
  'article.pdf':'Wilkinson, Simmons & Stoffell (2013) · 10.1038/srep02057','ag.xml':'Europe PMC · PMC3690384 XML',
  'fgmeta.json':'University of Tasmania · Figshare file manifest','openlinks.json':'PMC open access file manifest','coah.pdf':'Camprubí et al. (2019) · 10.3390/min9010058',
  'pilote.pdf':'Levresse et al. (2011) · 10.1016/j.crte.2011.01.006','year.pdf':'Swedish Polar Research Secretariat · 2009 yearbook',
  'thesis.pdf':'Ulf Gustafsson (2019) · Icebound frontiers of exploitation','survey.pdf':'Purcell Miller Tritton · 2011 inspection',
  'grid.html':'South Georgia GIS · data terms'}
 for f in ['inventory.kml','inventory.zip','historic.csv','locations.csv']:raw[f]='South Georgia GIS · accessed 2026 · CC BY 4.0'
 for s in sheets[1:]:
  for f in [s['file'],'book'+s['id']+'.json']:raw[f]='INEGI · Geológicos serie I · '+s['sheet']
 for f,credit in raw.items():
  yield dict(file=f,path='olav68/'+f,bytes=(D/f).stat().st_size,sha256=digest(f),accessed=b(f+'.time').decode().strip(),
    credit=credit,source=url(f))

NAMES='symbols sheets comparisons directory groups elements averages coahuila pilote growth harbour sources'.split()
def datasets():
 from kalba import stringify
 pts,sheets=mapped()
 groups,cells=silver()
 tables=(pts,sheets,comparison(pts),directory(),groups,cells,average(groups),coahuila(),pilote(),growth(),harbour(),sources(sheets))
 data={k:stringify(v)for k,v in zip(NAMES,tables,strict=True)}
 world={v['id']:v['point_code'] or 'unassigned' for v in tab('point-review')}
 data['symbols']=[dict(r,world_conflict=world.get(r['site'],''))for r in data['symbols']]
 return data

FIELDS='id site kind area upc row fc type primary secondary third use material purpose x y dbf_x dbf_y grid_offset_m zone lon lat decision group coincident world_conflict'.split()
def compact(data):
 out={k:[{a:v for a,v in t.items()if v and not a.endswith('sha256')}for t in rows]for k,rows in data.items()
      if k not in ('sources','symbols','elements')}
 out['columns']=FIELDS
 out['symbols']=[[r[k]for k in FIELDS]for r in data['symbols']]
 for t in data['elements']:next(r for r in out['groups']if r['id']==t['group'])[t['element']]=t['ppm']
 return out
def build(table):
 d=datasets()
 for k,v in d.items():table('Vugg-Plata-'+k+'.csv',v)
 return compact(d)
