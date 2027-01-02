"""Recover the historical IDs behind the published mineral map. Public audit by default.
Run from source/occurrences. --sources requires the listed archive files.
"""
from pathlib import Path
import struct,zipfile,bisect,re,io,json,sys,math,hashlib,csv
from collections import Counter,defaultdict
from functools import lru_cache
root=Path('../..')
cache=Path('atlas36')
mas='masmils/masm26.dbf'
mr='newmrds/usaa26.DBF'
fpt='newmrds/usaa26.FPT'
manual='mrdsdocs/totaldoc.pdf'
tungsten=Path('literature/kukulbey/tungsten88.pdf')
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,b):
 p=root/('Vugg-Disc'+name)
 if '--write'in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b,p
def table(k,vals):
 a=list(vals)
 s=io.StringIO(newline='')
 out=csv.DictWriter(s,fieldnames=list(a[0]),lineterminator='\n')
 out.writeheader();out.writerows(a)
 emit('-'+k+'.csv',s.getvalue().encode('utf-8-sig'))
def ref(k):
 with (root/('Vugg-'+k+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rows(k):return ref('Disc-'+k)
def dist(x,y,X,Y):
 x,y,X,Y=map(math.radians,map(float,[x,y,X,Y]))
 h=math.sin((y-Y)/2)**2+math.cos(y)*math.cos(Y)*math.sin((x-X)/2)**2
 return round(12742.0176*math.asin(math.sqrt(min(1,h))),4)
def clean(s):return ' '.join(s.rstrip('_ ').split())
def fox(z,n):
 b=z.read(n)
 count,h,w=struct.unpack_from('<IHH',b,4)
 assert len(b)==h+count*w+1 and b[-1]==26
 fields={};j=1
 for i in range(32,h,32):
  if b[i]==13:break
  k=b[i:i+11].rstrip(b'\0').decode('ascii')
  width=b[i+16];typ=chr(b[i+11])
  fields[k]=j,j+width,typ
  j+=width
 assert j==w,(w,j)
 def read(row,cols=None,mem=None):
  out={}
  for k in cols or fields:
   lo,hi,typ=fields[k]
   a=row[lo:hi]
   if typ=='M' and mem is not None:
    off=(struct.unpack('<I',a)[0]if len(a)==4 else int(a.strip()or b'0'))*struct.unpack_from('>H',mem,6)[0]
    if off:
     tp,ln=struct.unpack_from('>II',mem,off)
     assert tp==1 and ln+8+off<=len(mem)
     a=mem[off+8:off+8+ln]
    else:a=b''
   out[k]=a.strip(b' \0').decode('cp1252',errors='replace')
  return out
 return fields,read,((i+1,b[h+i*w:h+(i+1)*w])for i in range(count))

def dbdata(z,fn):
 fields,rd,a=fox(z,fn)
 mem=z.read(fpt)if fn==mr else None
 cols=('SEQ NAM TYP CUR POR POP COMMOD YIP LAT LON CHARLAT CHARLON MINEMET YOD YLP CTRY_NAME DLM DAT COMPANY MDN YFC COM1 MOC1 MAR1 PLT PID MILLMET PMPMET' if fn==mas else
       'RECNO SITE REC_TYPE ACC CTRY_NAME COMMOD LATD LOND LAT LONG DEV_STATUS PROD YR_1ST_PRO YR_DISC YR_LAST FIL_LINK REP_DATE DATE_ISSUE WORK_TYPE MAJOR_COMM DEP_TYPE').split()
 for i,b in a:
  assert b[0]==32
  v=rd(b,cols,mem)
  u=v['SEQ']if fn==mas else v['RECNO']
  k=('DM-'if fn==mas else'DR0-')+u
  r=dict(key=k,id=u,row=i,record_sha256=sha(b),country=v['CTRY_NAME'],name=clean(v.get('NAM',v.get('SITE'))),commod=clean(v['COMMOD']),
   status=v.get('CUR',v.get('DEV_STATUS')),operation=clean(v.get('TYP',v.get('WORK_TYPE'))),prod=v.get('PROD',''),
   discovery=v.get('YOD',v.get('YR_DISC')),first=v.get('YIP',v.get('YR_1ST_PRO')),last=v.get('YLP',v.get('YR_LAST')),
   lat=v.get('LATD',v['LAT']),lon=v.get('LOND',v.get('LON')),north=v.get('CHARLAT',v['LAT']),east=v.get('CHARLON',v.get('LONG')))
  r.update({c:' '.join(v[c].split())for c in cols if c in ('POR','POP','MINEMET','DLM','DAT','COMPANY','MDN','YFC','COM1','MOC1','MAR1','PLT','PID','MILLMET','PMPMET','REC_TYPE','ACC','FIL_LINK','REP_DATE','DATE_ISSUE','MAJOR_COMM','DEP_TYPE')})
  yield r

def links(a):
 # Match only the same series in the later export. Each ID can have several successors.
 needed={('mas_id'if r['key'].startswith('DM-')else 'mrds_id',r['id']):r for r in a}
 held=({r['id']:r['reason']for r in ref('mine-review')if r['source']=='USGS MRDS'} if (root/'Vugg-mine-review.csv').exists()
       else {r['dep_id']:r['review']for r in rows('links')if r['review']})
 found=[]
 with zipfile.ZipFile('mrds.zip')as z:
  stream=csv.DictReader(io.TextIOWrapper(z.open('mrds.csv'),encoding='utf-8-sig',newline=''))
  for i,r in enumerate(stream,1):
   for field in ('mas_id','mrds_id'):
    t=needed.get((field,r[field]))
    if not t:continue
    coords=r['longitude'] and r['latitude']
    gap=dist(t['lon'],t['lat'],r['longitude'],r['latitude'])if coords else ''
    use=bool(coords and r['dev_stat'] in ('Producer','Past Producer')and r['oper_type']not in ('Processing Plant','Well','Geothermal') and r['prod_size']!='N')
    found.append(dict(key=t['key'],field=field,value=r[field],dep_id=r['dep_id'],ordinal=i,name=r['site_name'],country=r['country'],
      lat=r['latitude'],lon=r['longitude'],km=gap,dev=r['dev_stat'],production=r['prod_size'],operation=r['oper_type'],
      included=int(use and r['dep_id']not in held),review=held.get(r['dep_id'],''),first=r['yr_fst_prd'],last=r['yr_lst_prd'],commodity=r['commod1'],sha256=sha(json.dumps(list(r.values()),ensure_ascii=False,separators=(',',':')).encode())))
 table('links',found)

alias={
'BO':'BOLIVIA','BA':'BOSNIA AND HERZEGOV|BOSNIA-HERZEG OVINA','BF':'BURKINA','MM':'BURMA','CF':'CENTRAL AFRICAN REP',
'CN':'CHINA PR','CG':'CONGO REPUBLIC','CD':'CONGO, DR (ZAIRE)|ZAIRE','CI':'COTE D IVOIRE|IVORY COAST','CZ':'CZECH REPUBLIC',
'GE':'GEORGIA-FSU','DE':'GERMANY DR|GERMANY FR','IR':'IRAN','IE':'IRELAND (EIRE)','KP':'KOREA PDR|NORTH KOREA',
'KR':'KOREA R|SOUTH KOREA','KG':'KRYGYZSTAN','LA':'LAOS','MK':'MACEDONIA','RU':'RUSSIA','LK':'SRI LANKA (CEYLON)',
'SR':'SURINAM','SZ':'SWAZILAND','SY':'SYRIA','TW':'TAIWAN|TAIWAN (ROC)','TZ':'TANZANIA','TR':'TURKEY','AE':'UA EMIRATES',
'VE':'VENEZUELA','VN':'VIETNAM','GL':'KALAALLIT NUNAAT','LU':'LUXENBOURG'}
def labels():
 m={v['name'].upper():v['code']for v in ref('country-coverage')}
 m.update({s:c for c,t in alias.items()for s in t.split('|')})
 return m

def angle(s,lat,fmt):
 sign='NS' if lat else 'EW'
 if fmt=='mas':
  hemi=s[0];a=[s[1:-4],s[-4:-2],s[-2:]]
 elif fmt=='mrds':
  hemi=s[-1];a=s[:-1].split('-')
 else:
  hemi=s[-1].upper();a=s[:-1].split()
 if hemi not in sign or len(a)not in (2,3) or any(not k.strip().isdigit()for k in a[:2]):return None
 u,v=map(int,a[:2])
 if len(a)==3 and a[2].strip()and not a[2].strip().isdigit():return None
 w=int(a[2])if len(a)==3 and a[2].strip()else 0
 deg=u+v/60+w/3600
 if deg>(90 if lat else 180)or v>=60 or w>=60:return None
 return round(deg*(1 if hemi==sign[0]else -1),7)
def convert(t,k):
 return angle(t['east'],False,k),angle(t['north'],True,k)

def load_rows(doc):
 for no in range(113,146):
  p=doc[no-1]
  lines=[]
  for u,v,w,z,s,*_ in p.get_text("words"):
   x=792-z
   if u<85 or u>576:continue
   lines.append((u,x,s))
  groups=[]
  for u,x,s in sorted(lines):
   if not groups or u-groups[-1][0]>2:groups.append((u,[[]for _ in range(7)]))
   groups[-1][1][bisect.bisect([176,240,300,357,503,607],x)].append((x,s))
  out=[]
  for y,parts in groups:
   a=[' '.join(q for x,q in sorted(seg))for seg in parts]
   if a[2] or a[3]or a[5]or not out:out.append([no,len(out)+1,y,a])
   else:
    t=out[-1][-1];out[-1][-1]=[' '.join([v,w]).strip()for v,w in zip(t,a)]
  yield from out

def reports():
 import fitz
 doc=fitz.open(cache/'eurd.pdf')
 out=[]
 for p,i,y,items in load_rows(doc):
  name,country,n,e,comm,typ,reference=items
  assert len(items)==7 and items[0]and items[1]and items[2]and items[3]and items[4]and items[6]
  out.append(dict(key=f'DU-{p}-{i}',page=p,row=i,y_pt=round(y,2),part='2A'if p<=137 else'2B',
    name=name,country=country,north=n,east=e,commod=comm,model=typ,reference=reference,
    cells_sha256=sha(json.dumps(items,ensure_ascii=False,separators=(',',':')).encode())))
 table('report',out)
def combine():
 return [(k,r)for k in ('mas','mrds','report')for r in rows(k)]
# Disagreement at the named-deposit scale, even within the correct country.
cases={
 'DR0-W701731':'Antonovogorsk on Sakhalin',
 'DM-4520000504':'Antonovogorsk offset from Chita passport',
 'DR0-SP00023':'Akchatau longitude conflict',
 'DU-124-9':'Repeats a regional coordinate',
 'DU-124-21':'Repeats a regional coordinate',
}
def screen():
 from footprints import units
 import numpy as np
 excluded=defaultdict(list)
 for r in rows('links'):
  if r['review']:excluded[r['key']].append(r['dep_id'])
 m=labels();ranges={v['key']for v in rows('ranges')}
 pts=[];checks=[]
 for k,t in combine():
  coord=convert(t,k)
  x,y=coord if k=='report'else (float(t['lon']),float(t['lat']))
  valid=x is not None and y is not None and -180<=x<=180 and -90<=y<=90
  points=valid and None not in coord
  gap=dist(x,y,*coord)if points and k!='report'else ''
  remarks=[]
  code=m.get(t['country'].upper(),'')
  if not code:remarks.append('Country label unresolved')
  if not t['name']:remarks.append('No name')
  if t['key']in excluded:remarks.append('Existing hold · '+', '.join(excluded[t['key']]))
  if t['key']in cases:remarks.append(cases[t['key']])
  if t['key']in ranges:remarks.append('Range in location note')
  if not points:remarks.append('Check angle')
  if gap!=''and gap>=.1:remarks.append('Angle offset ≥100 m')
  if k=='mas':
   if t['operation']in ('PROC PLANT','WELL')or t['POR']=='PLANT':remarks.append('Plant or well')
   if t['POP']=='99999':remarks.append('Precision over 10 km')
  if k=='mrds' and t['REC_TYPE']!='S':remarks.append('District or region')
  if k=='report'and t['country']=='Slovakia?':remarks.append('Questioned in source')
  pts.append((x,y)if valid else (0.,0.))
  checks.append(dict(key=t['key'],code=code,lon=x,lat=y,dms_lon=coord[0],dms_lat=coord[1],gap_km=gap,
    interior='',hold=' / '.join(remarks)))
 world=ref('country-coverage')
 for r,interior in zip(checks,units(np.array(pts),world),strict=True):
  r['interior']=interior if r['lon']is not None and r['lat']is not None and abs(r['lon'])<=180 else ''
  if r['code'] and r['interior']!=r['code']:
   r['hold']=(r['hold']+' / 'if r['hold']else '')+('Country mismatch'if interior else'No single land unit')
 table('screen',checks)

def notes(z):
 # 10-byte ASCII pointers into big-endian FPT blocks, distinct from the coordinate fields.
 f,rd,it=fox(z,mr);mem=z.read(fpt);out=[];extra=[]
 size=struct.unpack_from('>H',mem,6)[0]
 for i,b in it:
  r=rd(b,['RECNO','LOCATION','SITE'],mem)
  k='DR0-'+r['RECNO']
  angular=re.findall(r'\d+[- ]\d+[- ]\d+\s*[NSWE]\s+TO\s+\d+[- ]\d+[- ]\d+\s*[NSWE]',r['LOCATION'],re.I)
  if not angular and r['RECNO']not in ('SP00018','SP00021','SP00023','W701729','W701731','W701741','W002026'):continue
  for key in ['LOCATION','GEOL_COM','REF','GEN_COM']:
   l,h,_=f[key];bl=int(b[l:h].strip()or b'0')
   if not bl:continue
   p=bl*size;ln=struct.unpack_from('>I',mem,p+4)[0]
   data=mem[p+8:p+8+ln]
   extra.append(dict(key=k,row=i,field=key,block=bl,block_size=size,byte=p+8,length=ln,sha256=sha(data)))
  if any(re.search('[NS]',a)for a in angular):
   out.append(dict(key=k,row=i,name=clean(r['SITE']),ranges=' / '.join(re.findall(r'\d+[- ]\d+[- ]\d+\s*[NSWE]',r['LOCATION'],re.I))))
 table('ranges',out);table('memos',extra)

def poppler():
 import subprocess
 a=rows('report')
 pg=subprocess.check_output(['pdftotext','-f','113','-l','145','-layout','-enc','UTF-8',str(cache/'eurd.pdf'),'-'],stderr=subprocess.PIPE).decode().split('\f')
 normalize=lambda s:''.join(s.split())
 def replay():
  for i,p in enumerate(pg[:33],113):
   lines=p.splitlines()
   hh=next(j for j,s in enumerate(lines) if 'Deposit Name'in s and 'Latitude'in s)
   pos=[lines[hh].index(j)for j in ['Deposit Name','Country','Latitude','Longitude','Commodities','Deposit Type','Reference']]+[300]
   groups=[]
   for s in lines[hh+1:]:
    if not s.strip() or s.strip()==str(i-9):continue
    b=pos.copy()
    if 'Czech Republic' in s:b[2]=s.index('Czech Republic')+14
    for word in ('Kalaallit','Nunaat','Russia'):
     if word in s and 21<s.index(word)<34:b[1]=s.index(word)
    if 'Igneous' in s and 110<s.index('Igneous')<128:b[5]=s.index('Igneous')
    parts=[s[x:y].strip() for x,y in zip(b,b[1:])]
    if parts[2] and any(c.isdigit()for c in parts[2]):groups.append(parts)
    elif groups:groups[-1]=[(a+' '+b).strip()for a,b in zip(groups[-1],parts)]
    else:raise ValueError((i,s))
   rows=[v for v in a if int(v['page'])==i]
   assert len(groups)==len(rows),(i,len(rows),len(groups))
   for txn,r in zip(groups,rows):
    for val,k in zip(txn,['name','country','north','east','commod','model','reference']):
     if normalize(val)!=normalize(r[k]):yield r['key'],k,val,r[k]
 fail=list(replay())
 assert not fail,fail[:3]
 print('Independent Poppler layout check · 5,586 fields in 798 report rows')
def bibliography():
 from inventory_inputs import INPUTS
 items=[]
 for key in ('disc2.zip','eurd.pdf','masbook.pdf','pasto.pdf','akcha.html'):
  p=cache/key
  items.append((key,p,(cache/(key+'.url')).read_text(encoding='utf-8-sig')))
 items.extend([('mrds.zip',Path('mrds.zip'),'https://mrdata.usgs.gov/mrds/mrds-csv.zip'),('ne-units.zip',Path('ne-units.zip'),INPUTS['ne-units.zip'])])
 for f in ('tungsten88.pdf','ontoev64.pdf','redina19.pdf'):
  p=tungsten.parent/f;items.append((f,p,INPUTS[p.as_posix()]))
 table('sources',[dict(source=k,url=url,bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for k,p,url in items])
 with zipfile.ZipFile(cache/'disc2.zip')as z:
  table('members',[dict(member=k,bytes=z.getinfo(k).file_size,sha256=sha(z.read(k)))for k in [manual,mas,mr,fpt]])
  table('mas',dbdata(z,mas));table('mrds',dbdata(z,mr));notes(z)
 import fitz
 pages=[]
 for k,nums in [('eurd.pdf',list(range(113,146))),('masbook.pdf',[33,34]),('pasto.pdf',list(range(1,9))),('tungsten88.pdf',[43,50,57]),(manual,[1,2,7,8,11,12])]:
  if k==manual:
   with zipfile.ZipFile(cache/'disc2.zip')as z:doc=fitz.open(stream=z.read(k),filetype='pdf')
  else:doc=fitz.open(tungsten if k=='tungsten88.pdf'else cache/k)
  for n in nums:
   img=doc[n-1].get_pixmap(colorspace=fitz.csGRAY)
   pages.append(dict(source=k,page=n,width=img.width,height=img.height,gray72_sha256=sha(img.samples)))
 table('pages',pages)
 reports();poppler();links(rows('mas')+rows('mrds'));screen()

def fluids():
 from statistics import linear_regression,correlation
 vals=[('7Mn-WO4 · 1','M','7.04','0.0475','0.101'),
  ('7Mn-WO4 · 2','M','7.09','',''),('7Mn-WO4 · 3','M','6.22','0.1580','0.290'),
  ('7Mn-WO4 · 4','M','5.78','',''),('7Mn-WO4 · 5','M','7.07','',''),
  ('9H-164','M','7.35','0.0357','0.126'),('7H-Blk-WO4','F','5.85','0.3540','0.352'),('9H-Blk-WO4','F','6.94','','')]
 table('pasto',[dict(key='PB'+str(i),sample=s,group=g,density_g_cm3=v,H2O_mg_g=w,CO2_number=c,CO2_table='µmol/g',CO2_figure='µg/g',
   CO2_ug_if_table=round(float(c)*44.01,6)if c else '',page=5,figure_page=4)for i,(s,g,v,w,c)in enumerate(vals,1)])
 out=[]
 for n,name,printed in [(3,'H2O',[7.27,-4.40,-.93]),(4,'CO2',[7.81,-5.48,-.96])]:
  x,y=zip(*[(float(r[n]),float(r[2]))for r in vals if r[n]])
  for remove in [None,*range(4)]:
   a,b=([t for j,t in enumerate(v)if j!=remove]for v in [x,y])
   slope,intercept=linear_regression(a,b);r=correlation(a,b)
   if remove is None:assert [round(v,2)for v in (intercept,slope,r)]==printed
   out.append(dict(field=name,omit='none'if remove is None else ('PB1','PB3','PB6','PB7')[remove],n=len(a),
     intercept=round(intercept,6),slope=round(slope,6),r=round(r,6)))
 table('fits',out)
 table('growth',[dict(key=f'G{i}',place=place,source=file,locator=p,claim=claim,limit=limit)for i,(place,file,p,claim,limit)in enumerate([
  ('Bukuka','disc2.zip','SP00018 · GEOL_COM','Over 80 veins associated with fractures and two mineralized stockworks. More wolframite above and sulfides below in many veins.','Depth zoning. No time order or pit number.'),
  ('Belukha','disc2.zip','SP00021 · GEOL_COM','Over 100 steep veins. Lower horizons include pyrite, pyrrhotite, arsenopyrite, sphalerite and chalcopyrite.','A similar zonation cannot distinguish the two deposits.'),
  ('Pasto Bueno','pasto.pdf','PDF 7 · Fig. 2A','A liquid–vapor inclusion lies in the (010) plane in wolframite.','No sample key to Table 1.'),
  ('Pasto Bueno','pasto.pdf','PDF 8 · Fig. 2B','Wolframite crystals containing inclusions lie along a former growth surface inside quartz. Further quartz growth enclosed them.','Local enclosure relation. The caption gives no Table 1 ID.'),
  ('Akchatau','akcha.html','Zharikov and Zaraisky · first abstract','Greisenization at 550–350 °C starts about 200–270 ka after intrusion in their reconstruction.','A thermal model with multiple inputs. Times are elapsed after intrusion.'),
  ('Akchatau','akcha.html','Quartz and rare-metal interval','Quartz veins with W, Mo, Be, Sn and Bi begin soon after greisenization starts. Authors give 490–260 °C over 220–400 ka.','Overlapping ranges. These are model intervals, without an individual inclusion ID.'),
  ('Akchatau','akcha.html','Post-crystallization stages','The reconstruction places late galena, sphalerite and quartz before the final fluorite–quartz and zeolite–calcite assemblages.','The two final assemblages have no separate durations here.'),
  ('Akchatau','akcha.html','Change in fluid at end of granite crystallization','Authors describe a change from concentrated F–Cl–Na–K fluid to dilute H₂O–CO₂–NaHCO₃ fluid.','Interpretation only. No concentrations assigned.')],1)])

def mappairs(v):
 # Keep separate reference systems for a deposit, a study box, and a specimen.
 out=[]
 def add(label,k,x,y,ref,t):
  a=v[ref]
  out.append(dict(place=label,source=k,lon=x,lat=y,target=ref,km=dist(x,y,a['lon'],a['lat']),locator=t))
 for i,(place,uid,targets)in enumerate([('Bukuka','258',['DR0-SP00018','DR0-W701741','DU-124-21']),
     ('Belukha','261',['DR0-SP00021','DM-4520000183','DU-124-9']),
     ('Antonovogorsk','260',['DR0-W701731','DM-4520000504'])],1):
  c,=[q for q in ref('Chita-tungsten')if q['id']==uid]
  b,=[q for q in ref('Kukulbey-mines')if q['site']=='KUK-'+str(i)]
  for k in targets:
   add(place,'Chita '+uid,c['lon'],c['lat'],k,'Vugg-Chita-tungsten · '+uid)
   add(place,b['site'],b['longitude'],b['latitude'],k,'Vugg-Kukulbey-mines · Redina Fig. 1')
 for k,members in [('DM-4590000101',['DR0-SP00023','DR0-W701729','DU-117-13','DU-117-19']),
   ('DM-3330030056',['DR0-W002026']),('DM-4650000002',['DR0-SP00015','DU-121-25'])]:
  for t in members:add(v[k]['name'],k,v[k]['lon'],v[k]['lat'],t,'Disc 2 · MAS/MILS '+k[3:])
 table('pairs',out)

def public_data():
 import base64,gzip,mine_columns
 manifest=json.loads((root/'provenance.json').read_bytes())
 items=[]
 for x in manifest['mine_parts']:
  b=(root/x['file']).read_bytes()
  assert sha(b)==x['sha256']
  items.append(b.split(b'"')[1])
 data=json.loads(gzip.decompress(base64.b64decode(b''.join(items),validate=True)))
 mine_columns.decode(data)
 assert len(data['rows'])==manifest['mine_records']
 return data

def neighbours(data):
 # Index only latitude bands within reach of the search instead of allocating a global point tree.
 t={r['key']:r for r in rows('screen')}
 group=[r for r in rows('history')if r['result']=='No identifier']
 assert len(group)==122
 bands=defaultdict(list);hits=defaultdict(list)
 def simple(s):
  return re.sub('[^A-Z0-9]','',s.upper())
 for r in group:
  ref=t[r['key']]
  x,y=float(ref['lon']),float(ref['lat'])
  for j in range(math.floor((y-.1)*10),math.floor((y+.1)*10)+1):
   bands[j].append((r,x,y))
 def check(row,i,x,y):
  for r,u,v in bands.get(math.floor(y*10),()):
   km=dist(x,y,u,v)
   if km<=10:
    hits[r['key']].append((km,row[7],i,row[2],row[4],x,y))
 for row in data['rows']:check(row,1,row[0],row[1])
 order=Counter()
 for idx,x,y in data['extra']:
  order[idx]+=1
  check(data['rows'][idx],1+order[idx],x,y)
 candidates=[];review=[]
 for r in group:
  key=r['key'];a=sorted(hits[key])
  equals=0
  for km,target,i,name,material,x,y in a:
   same=int(bool(simple(r['name']))and simple(name)==simple(r['name']))
   equals+=same
   candidates.append(dict(key=key,archive=r['name'],target=target,point=i,lat=y,lon=x,km=km,name=name,listed=material,same_name=same))
  review.append(dict(key=key,code=r['code'],archive=r['name'],positions=len(a),ids=len({v[1]for v in a}),names=equals,
   closest=a[0][1]if a else '',km=a[0][0]if a else ''))
 table('near',candidates);table('unmatched',review)

def audit():
 fluids()
 a=combine();s=rows('screen');l=rows('links')
 assert len(s)==len(set(v['key']for v in s))==28049
 assert Counter(k for k,t in a)=={'mas':6081,'mrds':21170,'report':798}
 assert Counter(r['part']for k,r in a if k=='report')=={'2A':608,'2B':190}
 states=Counter();groups=defaultdict(list);by={};links_by=defaultdict(list)
 for t in l:
  assert t['key']==('DM-'if t['field']=='mas_id'else'DR0-')+t['value']
  links_by[t['key']].append(t)
 assert len(l)==27043 and len(links_by)==26667
 assert set(t['dep_id']for t in links_by['DR0-W002026'])=={'10207040','60001592'}
 world=ref('country-coverage')
 names={r['code']:r['name']for r in world}
 codes=labels()
 total=defaultdict(Counter);history=[];occupied=Counter()
 for (k,t),r in zip(a,s,strict=True):
  key=t['key']
  assert key==r['key']and re.fullmatch(r'(?:DM-\d{10}|DR0-[A-Z0-9]+|DU-\d{3}-\d+)',key),key
  assert r['code']==codes.get(t['country'].upper(),'')
  if k=='report':
   assert tuple(str(v)if v!=None else ''for v in convert(t,k))==(r['lon'],r['lat'])
  else:
   assert float(t['lon'])==float(r['lon']) and float(t['lat'])==float(r['lat'])
  if not r['hold']:
   assert r['interior']==r['code']and r['code']in names and None not in convert(t,k) and t['name']
   assert dist(*convert(t,k),r['lon'],r['lat'])<.1
   occupied[(r['lon'],r['lat'])]+=1
  by[key]={**t,**r};t=by[key];m=links_by.get(key,[])
  for row in m:
   if row['km']:assert dist(t['lon'],t['lat'],row['lon'],row['lat'])==float(row['km'])
  stats=total[t['code']]
  if not t['hold']:stats[k]+=1
  else:stats['held']+=1
  if k!='report'and not m:stats['unmatched']+=1
  if len(m)>1:stats['multiple']+=1
  if k=='mas'and 'PRODUCER'in t['status']and not t['hold']:
   stats['historical']+=1;assert len(m)<=1
   curr=m[0]if m else {}
   result='In inventory'if curr.get('included')=='1'else curr.get('dev','No identifier')
   states[result]+=1
   if result=='Plant':stats['plant']+=1
   if result=='No identifier':stats['missing']+=1
   history.append(dict(key=key,code=t['code'],name=t['name'],status=t['status'],operation=t['operation'],mining=t['MINEMET'],
     plant=t['PLT'],mill=t['MILLMET'],reference=t['POR'],precision=t['POP'],first=t['first'],dep_id=curr.get('dep_id',''),result=result))
 table('history',history)
 assert states=={'In inventory':2158,'Plant':272,'Prospect':2,'No identifier':122},states
 assert sum(bool(r['plant'])for r in history if r['result']=='Plant')==270
 assert sum(not r['hold']for r in s)==24759
 assert sum(bool(r['review'])for r in l)==40
 assert all(by[r['key']]['hold']and r['included']=='0'for r in l if r['review'])
 missing,near=rows('unmatched'),rows('near')
 assert len(missing)==122 and {t['key']for t in missing}=={r['key']for r in history if r['result']=='No identifier'}
 assert len(near)==605 and len({t['key']for t in near})==70
 assert all(dist(by[r['key']]['lon'],by[r['key']]['lat'],r['lon'],r['lat'])==float(r['km'])<=10 for r in near)
 assert [r['target']for r in near if r['same_name']=='1']==['60000172']
 assert len(rows('ranges'))==20
 assert len(rows('members'))==4 and len(rows('pages'))==52
 assert len(rows('pasto'))==8 and len(rows('sources'))==10
 assert set(links_by)<=set(by)
 mappairs(by)
 def geo():
  for r in world+[dict(code='',name='Unresolved labels',public_records='',unplaced_ids='')]:
   k=r['code'];c=total[k]
   yield dict(code=k,name=r['name'],inventory=r['public_records'],unplaced=r['unplaced_ids'],
    **{n:c[n]for n in ('mas','mrds','report','held','historical','plant','missing','unmatched','multiple')})
 table('countries',geo())
 assert sum(bool(r['mas']+r['mrds']+r['report'])for r in geo())==139
 # Column arrays reduce load in the self-contained reader.
 def cols(records,names):
  keys=names.split()
  return [keys]+[[v.get(f,'')for f in keys]for v in records]
 data={k:rows(k)for k in ('sources','memos','ranges','pairs','countries','pasto','growth','fits','near','unmatched')}
 data['points']=cols(by.values(),'key name country code lon lat north east interior hold row commod status operation first last prod discovery POR POP MINEMET MILLMET PLT PID MOC1 MAR1 COM1 REC_TYPE ACC FIL_LINK model reference')
 data['links']=cols(l,'key dep_id km dev operation included name first')
 emit('.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
 print('Disc ·',len(s),'records,',len(l),'series links,',len(history),'historical producer references and',sum(n>1 for n in occupied.values()),'shared position strings')
def verify(data,records,manifest,original):
 if original:bibliography()
 neighbours(data)
 audit()
 assert manifest['disc_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Disc-*')if p.suffix=='.csv'}|{'Vugg-Disc.json':sha((root/'Vugg-Disc.json').read_bytes())}
 assert all(t['target']in records for t in rows('near'))
 assert all(t['key']not in records for t in rows('screen'))
 assert all((t['dep_id']in records)==(t['included']=='1')for t in rows('links'))
if __name__=='__main__':
 if '--sources'in sys.argv:bibliography()
 if '--near'in sys.argv:neighbours(public_data())
 audit()
