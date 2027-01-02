"""Independent location, texture and isotope evidence for the Drin register."""
import re,statistics
from collections import Counter

def stations(doc,copper):
 raw=' '.join(doc[5].get_text().split())
 places=[('BO','Bodrishtë'),('JG','Jorgucat'),('MU','Muzinë'),('FR','Frashtan'),('TE','Terihat'),('VA','Vanister'),('MA','Mashkullorë')]
 coords=re.findall(r'(\d+°[0-9.]+N) (\d+°[0-9.]+E) (\d+/\d+)',raw)
 # In Table 1 PDF text the single and double prime glyphs extract as 9 and 99.
 # Checked against the rendered table, including minutes under ten and 1.52 seconds.
 def fix(t):
  m=re.fullmatch(r'(\d+)°(\d{1,2})9(\d{1,2}\.\d\d)99[NE]',t)
  assert m,t
  return ' '.join(m.groups())
 def row(key,label,file,page,lat,lon,material,context,original,bedding=''):
  def convert(s):
   x,y,z=map(float,s.split())
   assert 0<=y<60 and 0<=z<60
   return round(x+y/60+z/3600,8)
  return dict(key='DRF-'+key,name=label,file=file,page=page,context=context,material=material,dms_n=lat,dms_e=lon,lat=convert(lat),lon=convert(lon),bedding=bedding,extracted=original)
 for (k,n),(x,y,h) in zip(places,coords,strict=True):
  yield row(k,n,'isotopes.pdf',6,fix(x),fix(y),'Calcite','Outcrop · Table 1',x+' '+y,h)
 for code,title,page,lat,lon,context in [
  ('KM','Kçira · mine',6,'42 00 09.8','19 49 08.8','Abandoned copper mine · surface and waste'),
  ('KO','Kçira · stream',6,'42 00 26.8','19 48 56.5','Natural outcrop · quartz vein'),
  ('TH','Thirra · vein 6c',7,'42 00 03.1','20 12 11.0','Abandoned copper mine · vein 6c')]:
  def dms(t):
   x,y,z=t.split();return x+'° '+y+'′ '+z+'″'
  text=' '.join(copper[page-1].get_text().split())
  assert dms(lat)+' N, '+dms(lon)in text
  yield row(code,title,'albcu.pdf',page,lat,lon,'Copper',context,dms(lat)+' N, '+dms(lon)+' E')
def fluid(doc,stations,table):
 samples=[];values=[];host=0
 places={t['name']:t['key']for t in stations}
 labels=('d13Cc','d18Oc','d18Ow','d2Hw')
 for page,dx in [(15,0),(16,23.75)]:
  p=doc[page-1];w=p.get_text('words')
  starts=[i for i,v in enumerate(w)if v[0]<40+dx and 120<v[1]<660 and re.fullmatch(r'(?:(?:BO|FR|TE|MU|JG|MA|VA)[0-9.a-b]+|Host)',v[4])]
  for i in starts:
   solid=w[i][4]=='Host'
   direct=w[i+int(solid)+1][4].replace('¨e','ë')
   site=places[direct]
   if solid:host+=1
   k='Host'+str(host) if solid else w[i][4]
   orientation=''if solid else w[i+2][4]
   if not solid:assert site.endswith(k[:2]) and re.fullmatch(r'\d+/\d+',orientation)
   stage='Host'if solid else w[i+3][4]
   if stage=='Prefolding':stage+=' '+w[i+4][4]
   rec=dict(key=k,site=site,page=page,print_page=2419+page,stage=stage,orientation=orientation)
   for j,(start,end)in enumerate(((237,270),(270,305),(305,337),(337,376))):
    cell,=[v for v in w if start+dx<=v[0]<end+dx and abs(v[1]-w[i][1])<4]
    raw=cell[4]
    val=raw.replace(',','.')if raw!='—'else''
    if val:float(val)
    rec[labels[j]]=val
    values.append(dict(key=k,page=page,field=labels[j],phase='Carbonate'if j<2 else'Inclusion water',
     unit='‰ VPDB'if j<2 else'‰ VSMOW',printed=raw,number=val,box_pt=' '.join(f'{c:.2f}'for c in cell[:4])))
   assert bool(rec['d18Ow'])==bool(rec['d2Hw'])
   rec['caution']={'TE1':'Recrystallisation suspected. The authors single this out as altered.',
    'TE6':'Dark fill in chert. Timing unclear.','TE7':'Dark fill in chert. Timing unclear. Decimal comma on carbonate oxygen.',
    'JG2':'Question mark in the fracture column.','MU4':'Partial recrystallisation noted. No calcite numbers printed.',
    'FR2':'Partial recrystallisation noted.','FR3.1':'Same orientation as FR3.2. Independence unresolved.',
    'FR3.2':'Same orientation as FR3.1. Independence unresolved.'}.get(k,'')
   samples.append(rec)
 table('samples',samples);table('cells',values)
 print('isotopes',Counter(t['stage']for t in samples),Counter(t['stage']for t in samples if t['d2Hw']),Counter(t['field']for t in values if t['number']))
 a=[t for t in samples if t['d2Hw']]
 summary=[]
 def stats(name,pop):
  x=[float(t['d18Ow'])for t in pop]; y=[float(t['d2Hw'])for t in pop]
  model=statistics.linear_regression(x,y)if len(x)>2 and len(set(x))>1 else None
  return dict(key=name,n=len(pop),samples=' '.join(t['key']for t in pop),
   O_median=round(statistics.median(x),3),H_median=round(statistics.median(y),3),
   slope=round(model.slope,5)if model else'',intercept=round(model.intercept,5)if model else'',
   r=round(statistics.correlation(x,y),5)if model else'')
 for name in ('All','Prefolding 1','Prefolding 2','Synfolding','Unknown','Without TE1','Synfolding without TE1','Assigned without TE1','Frashtan early','Frashtan late'):
  subset=[t for t in a if {'All':True,'Unknown':t['stage']=='?','Without TE1':t['key']!='TE1',
   'Synfolding without TE1':t['stage']=='Synfolding'and t['key']!='TE1',
   'Assigned without TE1':t['stage']!='?'and t['key']!='TE1',
   'Frashtan early':t['key'].startswith('FR')and t['stage']=='Prefolding 2',
   'Frashtan late':t['key'].startswith('FR')and t['stage']=='Synfolding'}.get(name,t['stage']==name)]
  summary.append(stats(name,subset))
 table('populations',summary)

def originals(cache,table):
 import fitz
 with fitz.open(cache/'isotopes.pdf')as doc,fitz.open(cache/'albcu.pdf')as copper:
  points=list(stations(doc,copper))
  table('stations',points);fluid(doc,points,table);pyrite(copper,table)

def texture():
 # Each row is a local edge or a co-occurrence. A repeated mineral can occupy several stages.
 for i,(area,page,loc,first,last,limit)in enumerate([
 ('Kçira',18,'§5 · Fig. 12 on PDF 19','First sulfide pyrite','Main chalcopyrite and telluride assemblage','Pyrite partly resorbed. The relative order of the minor tellurides remains open.'),
 ('Kçira',18,'§5 · pyrite rims','Pyrite growth','Partial dissolution at grain edges','The change in fluid conditions is interpretive.'),
 ('Thirra · stockwork',18,'Fig. 13a on PDF 20','Early sphalerite and pyrite with chalcopyrite','Pyrrhotite with another chalcopyrite generation','Repeated copper deposition. The authors distinguish two ore types here.'),
 ('Thirra · stockwork',19,'Fig. 10d interpretation','Cobaltite','Chalcopyrite','Cooling is a hypothesis.'),
 ('Thirra · stockwork',14,'Fig. 10b and text','Sphalerite and pyrite','Enclosing massive pyrrhotite','Solid inclusions. No fluid composition measured.'),
 ('Thirra · stockwork',13,'Fig. 10e and text','Quartz','Late veins including pyrite','Other pyrite occurs earlier.'),
 ('Thirra · breccia',14,'Fig. 10c and text','Arsenopyrite','Cutting chalcopyrite veins','Other chalcopyrite grains occur as inclusions in quartz.'),
 ('Thirra · breccia',19,'Fig. 13b on PDF 20','Quartz fragments','Arsenopyrite cement','The inferred sequence includes multiple copper stages.'),
 ('Thirra · breccia',14,'Altered arsenopyrite · see PDF 19','Arsenopyrite','Scorodite','Oxidation overprint. The text gives no complete pore-water composition.'),
 ('Bodrishtë',10,'Fig. 4B','WNW–ESE opening','NNE–SSW vein','The photograph establishes a local truncation.'),
 ('Vanister',10,'Fig. 4C','WNW–ESE vein','Bedding-parallel pressure solution','PDF 8 says 70% postdate burial stylolites. This photograph and the systematic interpretation on PDF 11 require a separate reading.'),
 ('Regional',11,'Structural evolution','Prefolding 1','Prefolding 2','The relative order of WNW–ESE and E–W within the first group remains open.'),
 ('Regional',13,'Structural evolution · see Table 2','Earlier opening sets','NE–SW synfolding veins','Abutting and cutting. A stage assignment does not order all samples within a set.'),
 ('Terihat',14,'TE1 · Fig. 5C and Fig. 7','Calcite vein filling','Possible recrystallisation during reactivation','Do not silently remove the TE1 water measurement.')],1):
  yield dict(key='T'+str(i).zfill(2),file='albcu.pdf'if i<=9 else'isotopes.pdf',area=area,page=page,locator=loc,earlier=first,later=last,limit=limit)
def pyrite(doc,table):
 header='Fe S Cu Zn Pb Bi As Se Co Ni Te Ag Au Tl Total'.split()
 limits=[150,150,500,200,400,400,300,300,200,100,150,300,500,500,None]
 text=' '.join(doc[13].get_text().split())
 assert ' '.join(header)+' d.l. (ppm) '+' '.join(map(str,limits[:-1]))in text
 cells=[];samples=[]
 for page in [14,15,16]:
  w=doc[page-1].get_text('words')
  anchors=[t for t in w if 83<t[0]<91 and re.fullmatch('4[0-9]\\.\\d+',t[4]) and (page!=14 or t[1]>535)]
  for i,t in enumerate(anchors,1):
   values=sorted([v for v in w if v[0]>81 and abs(v[1]-t[1])<3],key=lambda r:r[0])
   key=f'P{page}-{i:02}'
   # On p16 Kcira starts on the 46.71 / 53.32 row. The label is vertically centred.
   area='Kçira' if page==16 and t[1]>240 else'Thirra'
   output=[]
   for col,(v,h,limit)in enumerate(zip(values,header,limits,strict=True)):
    loc=[96,130,165,197,228,258,288,318,350,380,411,441,474,504,539][col]
    assert abs((v[0]+v[2])/2-loc)<5,(v,h)
    raw=v[4];number=float(raw)if raw!='-'else None
    tag='Below limit'if number==None else('Printed below limit'if limit and number*(10000 if col<2 else 1)<limit else'Numeric')
    cells.append(dict(key=key,page=page,line=i,area=area,column=h,unit='wt%'if col<2 or col==14 else'ppm',printed=raw,
     dl_ppm=limit or'',qualifier=tag,box_pt=' '.join(f'{c:.2f}'for c in v[:4])))
    output.append(number)
   mass=sum(v/(1 if j<2 else 10000)for j,v in enumerate(output[:-1])if v is not None)
   co,ni=output[8:10]
   ratio=round(co/ni,4)if co and ni else''
   samples.append(dict(key=key,page=page,line=i,area=area,**dict(zip(header,[t[4]for t in values],strict=True)),
    numeric_sum=f'{mass:.4f}',delta=f'{mass-output[-1]:.4f}',co_ni=ratio))
 assert next(t for t in samples if t['area']=='Kçira')['Co']=='5920'
 table('epma',samples);table('assays',cells);table('growth',texture())
 print('pyrite',len(cells),Counter((r['area'],bool(r['co_ni']))for r in samples),Counter(r['qualifier']for r in cells))
