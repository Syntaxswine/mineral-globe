"""Norilsk location and mine history, core assays and two distinct fluid studies.
Run in source/occurrences. Default reads the public registers, --sources reopens originals.
"""
from pathlib import Path
import csv,sys,math,io,re,json,bisect,zipfile
from collections import Counter,defaultdict
import disc
from disc import sha,root,dist
cache=Path('atlas36/taimyr38')
def emit(s,b):
 p=root/('Vugg-Taimyr'+s)
 if '--write'in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b,p
def table(name,items):
 a=list(items)
 out=io.StringIO(newline='')
 w=csv.DictWriter(out,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 emit('-'+name+'.csv',out.getvalue().encode('utf-8-sig'))
def read(name):return disc.ref('Taimyr-'+name)
def norm(s):return ' '.join(s.split())
def fingerprint(v):return sha(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode())
def pdf(name):
 import fitz
 return fitz.open(cache/(name+'.pdf'))
def tree(name):
 from lxml.html import fromstring
 return fromstring((cache/(name+'.html')).read_text('utf8'))
books=['NP-29','KZ-1713','KZ-1799','KZ-1879','SG-28']
passports=['1250','1443','53955','1446','36105']
pages={'mines':[3,4,23,25],'maps':[1,9,35,59],'soviet':[1,65,66,67],
 'spi':[1,3,4,5,6,7,8,9,10,11],'apl':[24],'miro':[1,22],'likh':[2,3,10],
 'sukhoi':[1,29,30,31,32,33,35],'polar':[2]}
def sources():
 import fitz
 records=[];imgs=[]
 for name in [*(f+'.pdf'for f in pages),*('p'+k+'.html'for k in passports),'op.html','ops.html',*(f+'.'+t for f in books for t in ('xls','txt'))]:
  b=(cache/name).read_bytes()
  records.append(dict(file=name,url=(cache/(name+'.url')).read_text('utf8').strip(),bytes=len(b),sha256=sha(b)))
  if name.endswith('.pdf'):
   f=pdf(name[:-4])
   for i in pages[name[:-4]]:
    pix=f[i-1].get_pixmap(colorspace=fitz.csGRAY)
    imgs.append(dict(file=name,page=i,width=pix.width,height=pix.height,gray72_sha256=sha(pix.samples)))
 table('sources',records)
 table('pages',imgs)
def vector():
 # PDF-page coordinates in points, y down. Keep both independent drawing operators.
 p=pdf('mines');g=p[22].get_drawings()
 a=[]
 for i,kind in [(542,'88 E'),(543,'88 30 E'),(544,'69 30 N'),(545,'69 10 N'),(562,'8 km')]:
  (typ,l,r),=g[i]['items']
  assert typ=='l'
  a.append(dict(path=i,label=kind,x1=l.x,y1=l.y,x2=r.x,y2=r.y))
 table('grid',a)
 boxes=[]
 for i in range(10):
  for kind,k in [('edge',519+i),('fill',546+i)]:
   (typ,r,_),=g[k]['items']
   assert typ=='re' and g[k]['type']=={'edge':'s','fill':'f'}[kind]
   boxes.append(dict(key='N6-'+str(i+1),role=kind,path=k,x1=r.x0,y1=r.y0,x2=r.x1,y2=r.y1))
 # Independently recover all squares on the map (the legend key is to the right).
 import pdfplumber
 with pdfplumber.open(cache/'mines.pdf')as doc:
  shapes=[r for r in doc.pages[22].rects if 5.27<r['width']<5.29 and 5.27<r['height']<5.29 and r['x0']<371]
  assert len(shapes)==len(boxes)==20
  for box in boxes:
   v,=[r for r in shapes if r['stroke']==(box['role']=='edge')and r['fill']==(box['role']=='fill')and
    all(abs(box[a]-r[b])<.002 for a,b in [('x1','x0'),('x2','x1'),('y1','top'),('y2','bottom')])]
 table('boxes',boxes)
def marks():
 labels=[
  ('Oktyabr’sk Mine','Oktyabrsky'),('Komsomolsk Mine','Komsomolsky'),('Taimyrsky Mine','Taimyrsky'),
  ('Mayak Mine','Mayak'),('Skalisty Mine','Skalisty'),('Medvezhy Creek open pit','Medvezhy Ruchei'),
  ('Maslovskoe deposit',''),('Zopolyarny Mine','Zapolyarny'),('Noril’sk II deposit',''),('Chernogorskoye deposit','')]
 geo=lambda r:tuple(float(r[k]) for k in ('x1','y1','x2','y2'))
 grid=read('grid')
 assert [r['label']for r in grid]==['88 E','88 30 E','69 30 N','69 10 N','8 km']
 l,r,t,b,scale=[geo(q)for q in grid]
 def locate(x,y):
  def xx(line):
   x1,y1,x2,y2=line
   return x1+(y-y1)*(x2-x1)/(y2-y1)
  def yy(line):
   x1,y1,x2,y2=line
   return y1+(x-x1)*(y2-y1)/(x2-x1)
  return 88+.5*(x-xx(l))/(xx(r)-xx(l)),69.5-(y-yy(t))/(3*(yy(b)-yy(t)))
 out=[]
 boxes=read('boxes');assert len(boxes)==20
 for i,(name,other)in enumerate(labels):
  edge,fill=boxes[i*2:i*2+2]
  key='N6-'+str(i+1)
  assert edge['key']==fill['key']==key and max(abs(a-b)for a,b in zip(geo(edge),geo(fill)))<.005
  x,y,X,Y=geo(edge);x0=(X+x)/2;y0=(Y+y)/2
  assert abs(X-x-5.28)<.005 and abs(Y-y-5.28)<.005
  lng,lat=locate(x0,y0)
  span=scale[2]-scale[0]
  # Horizontal ground distance over one printed bar, evaluated at the symbol.
  bar=dist(*locate(x0-span/2,y0),*locate(x0+span/2,y0))
  diam=dist(*locate(x,y),*locate(X,Y))
  assert 88<lng<88.5 and 69.166<lat<69.61
  out.append(dict(key=key,label=name,reading=other,kind='mine'if i<5 or i==7 else 'open pit'if i==5 else 'deposit',
    x=round(x0,6),y=round(y0,6),lon=round(lng,6),lat=round(lat,6),grid='north extension'if y0<205 else 'inside',
    symbol_diagonal_km=diam,bar_as_grid_km=bar,
    evidence='2024 northern group'if i<5 else '2024 Norilsk I'if i==7 else '2007 Norilsk I'if i==5 else 'deposit symbol only'))
 table('symbols',out)
def catalogue():
 out=[]
 for id in passports:
  s=norm(tree('p'+id).text_content())
  sub=lambda a,b:s.split(a,1)[1].split(b,1)[0].strip()
  lat,lon=re.findall(r'координаты: \(([\d.]+) ([\d.]+)\) \(прибл. \+- 60 минут\)',s)[0]
  local,central=re.findall(r'регламенту: ([А-Я]-\d+)',s)[:2]
  assert 'номер БД: '+id+' 'in s
  out.append(dict(key='RG-'+id,name=sub('Паспорт месторождения','месторождение:'),local=local,federal=central,
   edition=sub('год создания паспорта:','полезные ископаемые:'),state=sub('состояние паспорта:','географическое'),
   lat=lat,lon=lon,warning_arcmin=60,main=sub('полезные ископаемые:','полезные ископаемые (дополнительные)'),
   additional=sub('полезные ископаемые (дополнительные):','примечания:'),note_sha256=sha(sub('примечания:','Приблизительное').encode())))
 table('catalogue',out)
 notes=[]
 for name,start in [('op','The Company has been developing Norilsk'),('ops','The Norilsk site develops'),('ops','Norilsk Concentrator processes all')]:
  pars=[norm(p.text_content())for p in tree(name).xpath('//p')]
  i,=[i for i,v in enumerate(pars)if v.startswith(start)]
  if start=='The Norilsk site develops':
   assert all(t['reading'] in pars[i] for t in read('symbols') if '2024'in t['evidence'])
  notes.append(dict(file=name+'.html',paragraph=i+1,starts=start,sha256=sha(pars[i].encode())))
 table('operator',notes)

def historical():
 s={v['key']:v for v in disc.rows('screen')}
 a=[]
 for kind,v in disc.combine():
  r=s[v['key']]
  if r['code']!='RU' or not r['lat'] or not r['lon'] or not (68.5<float(r['lat'])<70 and 87<float(r['lon'])<89):continue
  a.append(dict(key=v['key'],row=v['row'],series=kind,name=v['name'],lon=r['lon'],lat=r['lat'],
   commodity=v['commod'],reference=v.get('POR',v.get('ACC','')),precision=v.get('POP',''),first=v.get('first',''),
   status=v.get('status',''),prod=v.get('prod',''),hold=r['hold']))
 assert Counter(v['series']for v in a)=={'mas':14,'mrds':19,'report':1}
 table('editions',a)
 return a

def memos():
 ids={v['key'][4:]for v in read('editions')if v['series']=='mrds'}
 out=[]
 with zipfile.ZipFile(disc.cache/'disc2.zip')as z:
  import struct
  assert all(sha(z.read(x['member']))==x['sha256']for x in disc.rows('members'))
  fields,rd,records=disc.fox(z,disc.mr)
  mem=z.read(disc.fpt);size=struct.unpack_from('>H',mem,6)[0]
  for n,b in records:
   k=rd(b,['RECNO'])['RECNO']
   if k not in ids:continue
   for field in ('LOCATION','SYN','REF','DEP_DESC_C','EXPL_COM'):
    x,y,_=fields[field]
    block=int(b[x:y].strip()or b'0')
    if not block:continue
    typ,length=struct.unpack_from('>II',mem,block*size)
    offset=block*size+8
    value=mem[offset:offset+length]
    assert typ==1 and len(value)==length
    out.append(dict(key='DR0-'+k,row=n,field=field,block=block,offset=offset,bytes=length,sha256=sha(value),
     text=norm(value.decode('cp1252').strip(' _'))if field in ('LOCATION','SYN')else''))
 table('memos',out)

def links():
 entries=historical()
 marks()
 t={v['key']:v for v in entries+read('catalogue')+read('symbols')}
 t['PP630']={'name':'Mertie 1969 · p. 60','lon':'89','lat':'69'}
 # Candidate name and context comparisons only. Never transfer the town's location or status.
 links=[]
 series={
  'N6-9':'DM-4520000150 DR0-M045645 RG-1250 PP630 N6-8 N6-6',
  'N6-8':'DM-4520000153 DR0-M046659 RG-1443 RG-53955 N6-6',
  'N6-6':'DM-4520000153 DR0-M046659 RG-1443 RG-53955',
  'N6-10':'DM-4520000151 DR0-M046660','N6-4':'DM-4520000300 DR0-M045822 DM-4520000152',
  'N6-2':'DR0-M046613','N6-1':'DM-4520000106 DR0-M046613','N6-3':'DM-4520001011 DR0-M046621',
  'N6-5':'RG-1446','RG-1250':'RG-1443 RG-53955 DR0-M045645',
  'RG-1443':'RG-53955','DR0-M045645':'PP630','DM-4520000107':'DU-129-16 DR0-ISM0241 DR0-ISM0328'}
 for a,tgts in series.items():
  for k in tgts.split():
   r=t[k];v=t[a]
   links.append(dict(origin=a,target=k,label=r.get('name',r.get('label')),lon=r['lon'],lat=r['lat'],
    km=dist(v['lon'],v['lat'],r['lon'],r['lat'])))
 table('offsets',links)
 repeats=[]
 for a in entries:
  for b in entries:
   if a['key']<b['key'] and a['lat']==b['lat']and a['lon']==b['lon']:
    repeats.append(dict(left=a['key'],right=b['key'],lat=a['lat'],lon=a['lon']))
 table('repeated',repeats)
 assert all(t[k]['reference']=='TOWN'and t[k]['precision']=='5000'and t[k]['first']=='1935'and
  t[k]['lat']==t['DM-4520000107']['lat']and t[k]['lon']==t['DM-4520000107']['lon']for k in ['DM-4520000150','DM-4520000153','DM-4520000107'])
 assert t['RG-1443']['federal']==t['RG-53955']['federal']=='А-1220' and t['RG-1250']['federal']=='А-1001'

def column(j):
 return (column((j-1)//26)if j>26 else'')+chr(65+(j-1)%26)
def cores():
 import xlrd
 a=[]
 for name in books:
  sheet=xlrd.open_workbook(cache/(name+'.xls')).sheet_by_index(0)
  # In the text export Mac Roman 0xD0 is an en dash. Preserve all published limits.
  t=list(csv.reader((cache/(name+'.txt')).read_text('mac_roman').splitlines(),delimiter='\t'))
  for i in range(58):
   for j in range(1,sheet.ncols):
    x=sheet.cell_value(i,j);v=t[i][j].strip()if j<len(t[i])else''
    if isinstance(x,float):
     tol=.5*10**(-len(v.partition('.')[2]))+1e-8
     assert abs(x-float(v))<=tol,(name,i,j,x,v)
    else:assert x.strip()==v,(name,i,j,x,v)
    if i<4 or i+1 in (5,20,34,39,42,54):continue
    assert t[0][j].strip()==name
    unit='wt %'if i<19 else 'ppb'if i in (39,40)else 'ratio'if i>=54 else 'ppm'
    label=norm(sheet.cell_value(i,0))
    assert label
    a.append(dict(hole=name,sheet=sheet.name,column=column(j+1),cell=column(j+1)+str(i+1),
     sample=t[1][j].strip(),height_m=t[2][j].strip(),rock=t[3][j].strip(),field=label,unit=unit,printed=v,
     workbook=str(x).strip(),kind='numeric'if isinstance(x,float)else'limit'if '<'in v else'mark'if v else'blank'))
 table('assays',a)

def profiles():
 a=defaultdict(list);groups=Counter();checks=Counter()
 for r in read('assays'):
  a[(r['hole'],r['column'])].append(r)
  checks[r['kind']]+=1
 out=[]
 for (b,col),cells in a.items():
  t=cells[0];groups[b]+=1
  assert len(cells)==48 and all(v['sample']==t['sample'] and v['height_m']==t['height_m']for v in cells)
  vals={v['field'].split(',')[0].strip():v['printed']for v in cells}
  out.append(dict(key=b+'-'+col,hole=b,column=col,sample=t['sample'],height_m=t['height_m'],rock=t['rock'],
   **{key:vals[key]for key in ('MgO','S','Cu','Ni','Pt','Pd')}))
 assert groups=={'NP-29':22,'KZ-1713':20,'KZ-1799':34,'KZ-1879':28,'SG-28':17}
 table('cores',out)
 print('Core evidence',groups,checks)

chem='Li Be B Naa Na Mg Al Cl Ka K Ca Sc V Cr Mn Co Ni Cu Zn Ge Ga Se Rb Sr Mo Ag Sn Sb Cs Ba La Ce Pr Nd Gd W Au Pb Bi'.split()
sample=['2/198','6/237','36/72','6-198.2']
def distler():
 import subprocess
 f=pdf('sukhoi')
 a=f[31].get_text('words')
 pick=lambda lo,hi,top,bot:[w for w in a if lo<=w[0]<hi and top<=w[1]<bot]
 assert [w[4]for w in pick(330,503,189,192)]==sample
 assert [w[4]for w in pick(280,330,203,587)]==chem
 out=[];meta=[];pub=[]
 for i,k in enumerate(sample):
  x=333+i*41.2
  def cell(y):
   v=pick(x,x+41.2,y-3,y+3)
   assert len(v)<=1
   if v:assert re.fullmatch(r'\d+(?:\.\d+)?|n\.d\.',v[0][4])
   return v[0][4]if v else''
  key='SL'+str(i+1)
  meta.append(dict(key=key,sample=k,column=i+1,quartz_g=cell(593),extract_ml=cell(603),water_g=cell(623)))
  for j,el in enumerate(chem):
   y=204.34+j*9.963
   val=cell(y)
   out.append(dict(key=key,sample=k,order=j+1,element=el[:-1]if el in ('Naa','Ka')else el,
    method='titration'if el in ('Naa','Ka')else'ICP-MS',
    value=val,unit='g/kg H2O',state='not detected'if not val else'not determined'if val=='n.d.'else'numeric',
    left_pt=round(x,2),right_pt=round(x+41.2,2),top_pt=round(y-3,2),bottom_pt=round(y+3,2)))
 # Check ordered nonempty row content against an independent renderer. Empty-cell locations from PDF boxes.
 def pop(n):
  return subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),'-enc','UTF-8',str(cache/'sukhoi.pdf'),'-'],stderr=subprocess.PIPE).decode().splitlines()
 lines=pop(32)
 start=next(i for i,l in enumerate(lines)if '0.000843'in l)
 for j,el in enumerate(chem):
  terms=lines[start+j].split()
  expected=[el]+[r['value']for r in out if r['order']==j+1 and r['value']]
  assert terms[-len(expected):]==expected,(el,terms,expected)
 # Independent assignment by nearest sample heading and element label, including empty cells.
 from xml.etree import ElementTree as ET
 blob=subprocess.check_output(['pdftotext','-bbox','-f','32','-l','32',str(cache/'sukhoi.pdf'),'-'],stderr=subprocess.PIPE)
 # The adjoining prose contains an XML-invalid minus glyph, outside the table.
 doc=ET.fromstring(blob.replace(b'\x01',b' '))
 words=[(float(w.get('xMin')),float(w.get('yMin')),w.text)for w in doc.iter()if w.tag.endswith('word')]
 cols=sorted((x,w)for x,y,w in words if w in sample and x>328)
 assert [w for x,w in cols]==sample
 labels=sorted((y,w)for x,y,w in words if 285<x<289 and 202<y<588)
 assert [w for y,w in labels]==[k[:-1]if k in ('Naa','Ka')else k for k in chem]
 rebuilt={}
 for x,y,w in words:
  if not (x>324 and 202<y<588):continue
  cx,header=min(cols,key=lambda t:abs(t[0]-x))
  row,yy=min(enumerate(labels,1),key=lambda t:abs(t[1][0]-y))
  assert abs(cx-x)<6 and abs(yy[0]-y)<1 and (header,row)not in rebuilt
  rebuilt[header,row]=w
 assert len(rebuilt)==114
 for v in out:assert rebuilt.get((v['sample'],v['order']),'')==v['value'],v
 table('extracts',meta);table('chemistry',out)
 # Each source row is a grouped population. Endpoints remain unpaired.
 groups=[]
 for i,y in enumerate((149.58,169.48,179.45,189.43,199.35,209.33,219.31)):
  words=sorted((x,s)for x,y1,r,b,s,*_ in f[29].get_text('words')if abs(y1-y)<1.3 and x>=101)
  fields=[[]for _ in range(10)]
  for x,s in words:fields[bisect.bisect([161,194,222,267,308,352,385,418,455],x)].append(s)
  host,temp,n,p,r,salt,co2,ch4,ratio,gas=[' '.join(a)for a in fields]
  assert host and n.startswith('(')and salt and temp
  groups.append(dict(key='P'+str(i+1),setting='Quartz–sulfide veinlets'if i<5 else'Quartz vein',
   host_types=host,n=int(n[1:-1]),temperature_C=temp,pressure_bar=p,total_over_water=r,
   salinity_wt_NaCl_eq=salt,CO2_m=co2,CH4_m=ch4,CO2_over_CH4=ratio,vapour=gas,y_pt=y))
  seq=''.join(s for x,s in words)
  pub.append(seq)
 lines=[''.join(l.split())for l in pop(30)]
 assert all(sum(l.endswith(s)for l in lines)==1 for s in pub)
 table('populations',groups)
def chemistry():
 cells=read('chemistry');samples=read('extracts');groups=read('populations')
 assert len(cells)==156 and len(groups)==7 and [t['sample']for t in samples]==sample
 assert [int(t['n'])for t in groups]==[334,184,147,24,24,214,42]
 methods=[]
 for i,r in enumerate(samples):
  a=[v for v in cells if v['key']==r['key']]
  assert len(a)==39
  assert [v['element']+('a'if v['method']=='titration'else'')for v in a]==chem
  for v in a:
   assert v['sample']==sample[i]and v['state']==('not detected'if not v['value']else'not determined'if v['value']=='n.d.'else'numeric')
   if v['state']=='numeric':assert float(v['value'])>0
  for key in ('Na','K'):
   pair={t['method']:t['value']for t in a if t['element']==key}
   if i<2:assert set(pair.values())=={'n.d.'};continue
   x,y=pair['titration'],pair['ICP-MS']
   methods.append(dict(key=r['key'],sample=r['sample'],element=key,titration=x,ICP_MS=y,
    difference_g_kg=round(float(x)-float(y),6),titration_over_ICP=round(float(x)/float(y),6)))
 table('methods',methods)
 ratios=[]
 for g in groups:
  if not g['CO2_over_CH4']:continue
  lo,hi=sorted(map(float,g['CO2_m'].split('–')))
  a,b=sorted(map(float,g['CH4_m'].split('–')))
  bottom,top=sorted(map(float,g['CO2_over_CH4'].split('–')))
  ratios.append(dict(key=g['key'],min_CO2=lo,max_CO2=hi,min_CH4=a,max_CH4=b,min_ratio=bottom,max_ratio=top,
   min_possible=round(lo/b,5),max_possible=round(hi/a,5),min_at_peak_CO2=round(hi/b,5),
   outside=int(lo/b>bottom or hi/a<top),peak_excluded=int(hi/b>top)))
 table('ratios',ratios)
 print('Sukhoi Log',Counter(v['state']for v in cells),sum(int(g['n'])for g in groups),'reported inclusions')

def iron():
 f=pdf('spi')
 out=[]
 for i in range(6):
  row=[w[4]for w in sorted(f[8].get_text('words'))if abs(w[1]-124.2-13*i)<1.2]
  assert len(row)==18 and row[0]==str(46+i)
  out.append(dict(analysis=row[0],ni_wt=row[1],fe_wt=row[3],ni_atoms=row[9],fe_atoms=row[11],cations=row[12],y_pt=round(124.2+13*i,1)))
 table('probe',out)
def compare():
 out=[]
 for t in read('probe'):
  # An atomic ratio cancels the unknown overall formula scaling.
  implied=float(t['ni_atoms'])*float(t['fe_wt'])*58.6934/(float(t['ni_wt'])*55.845)
  out.append(dict(**t,fe_from_ratio=round(implied,6),factor=round(float(t['fe_atoms'])/implied,4)))
 assert [v['analysis']for v in out if abs(v['factor']-1)>.1]==['48']
 table('iron',out)
def textures():
 table('growth',[dict(key='G'+str(i),place='Komsomolsky'if f=='spi'else'Sukhoi Log'if f=='sukhoi'else'Talnakh area',
  source=f+'.pdf',page=p,locator=loc,earlier=a,later=b,relation=v,limit=note)
  for i,(f,p,loc,a,b,v,note) in enumerate([
  ('spi',4,'p. 19 · Fig. 2 discussion','Dolomite','Calcite','Overgrowth and replacement','Some replacements preserve the entire dolomite shape. No identification of the fluid population.'),
  ('spi',4,'p. 19 · Figs. 3–6','Niccolite','Rammelsbergite 1','Corrosion and overgrowth','Relics remain in the later mineral.'),
  ('spi',4,'p. 19 · Figs. 3–6','Rammelsbergite 1','Nickelskutterudite 1','Corrosion and overgrowth','This is one local intergrowth in the first generation.'),
  ('spi',6,'p. 21 · Fig. 5','Nickelskutterudite 1','Rammelsbergite 2','Rim','A boundary between generations in a polished section.'),
  ('spi',6,'p. 21 · Figs. 5, 6B','Rammelsbergite 2','Nickelskutterudite 2','Zoned overgrowth','Fig. 6B identifies analyses 07–08 below 16–17.'),
  ('spi',11,'p. 26 · Fig. 9A','Fe-skutterudite 2','Fe-safflorite 3 and Co-rammelsbergite 3','Overgrowth','Analyses 26–30 below 39–45. No order assigned within the pair.'),
  ('spi',11,'p. 26 · Fig. 9A and p. 23','Fe-safflorite 3 and Co-rammelsbergite 3','Nickelskutterudite 3','Overgrowth','Analyses 39–45 then 46–48 in the caption. Table 3 agrees on the texture. Check the iron normalization for analysis 48.'),
  ('spi',8,'p. 23 · Fig. 10 discussion','Fe-skutterudite 3','Ferroskutterudite 3','Rim','Both occur within larger areas of nickelskutterudite.'),
  ('mines',25,'N13 · Fig. N7B caption','Pyrrhotite-rich solid','Mooihoekite and cubanite','Authors interpret early and late sulfide crystallization','A model of orebody zoning. No tie to the later carbonate vein.'),
  ('sukhoi',35,'p. 41 · REE discussion','Monazite','Nd-rich phases','Overgrowth','Phase species unresolved. No link to an extraction row.')],1)])
 table('fluids',[dict(key=k,source=f,page=p,host=h,variable=v,lo=l,hi=r,unit=u,scope=s)for k,f,p,h,v,l,r,u,s in [
  ('F1','spi.pdf',3,'Calcite','NaCl–MgCl₂ salinity','6.5','12.6','wt % NaCl equivalent','Primary inclusions in arsenide veins. No sample key or mine assignment.'),
  ('F2','spi.pdf',3,'Calcite','Deposition temperature','127','216','°C','Estimated from inclusions. No pairing with salinity endpoints.'),
  ('F3','spi.pdf',3,'Calcite','Deposition pressure','0.1','0.9','kbar','Reported estimate. No pressure path inferred.'),
  ('F4','apl.pdf',24,'Intrusion minerals','Gas fraction','5','10','%','Abstract only. The percentage basis and individual host are unresolved.'),
  ('F5','apl.pdf',24,'Intrusion minerals','Extract mineralization','3.66','33.9','mg per 100 g sample','Secondary abstract. Bulk sample denominator. No solution concentration calculated.'),
  ('F6','apl.pdf',24,'Intrusion minerals','Extract pH','7.45','8.0','pH','Secondary abstract. Laboratory extract, no in-situ pH.'),
  ('F7','sukhoi.pdf',33,'Vapor-rich inclusions','CO₂ in N₂-rich gas','3','5','mol %','The authors found dense nitrogen only in quartz–sulfide veinlets.'),
  ('F8','sukhoi.pdf',33,'Vapor-rich inclusions','CO₂ in mixed gas','70','90','mol %','Reported range for N₂–CH₄–CO₂. Extremes are unpaired.'),
  ('F9','sukhoi.pdf',33,'Vapor-rich inclusions','CH₄ in mixed gas','3','15','mol %','Gas phase only. No pairing to an extract.'),
  ('F10','sukhoi.pdf',33,'Vapor-rich inclusions','N₂ in mixed gas','7','15','mol %','Gas phase only. Do not sum the maxima.')]])
def build(original=False):
 if original:
  sources();vector();marks();catalogue();historical();memos();cores();distler();iron()
 links();profiles();chemistry();textures();compare()
 data={k:read(k)for k in ('sources','symbols','editions','memos','offsets','catalogue','cores','populations','extracts','chemistry','methods','ratios','growth','fluids','iron')}
 assert len(data['sources'])==26
 assert len(read('pages'))==36 and len(read('memos'))==57
 assert {t['key']for t in data['ratios']if t['outside']=='1'or t['peak_excluded']=='1'}=={'P2'}
 assert [r['sample']for r in data['extracts']]==sample
 assert Counter(r['state']for r in data['chemistry'])=={'numeric':98,'not determined':16,'not detected':42}
 assert Counter(r['kind']for r in read('assays'))=={'numeric':5535,'limit':52,'mark':210,'blank':11}
 assert sum(v['grid']=='north extension'for v in data['symbols'])==4
 assert all(7.3<float(r['bar_as_grid_km'])<7.5 for r in data['symbols'])
 assert all(v['key']in {r['key']for r in data['editions']}for v in data['memos'])
 assert {p['file'] for p in data['sources']} >= {v['source'] for k in ['growth','fluids']for v in data[k]}
 emit('.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
 print('Taimyr · 10 symbols, 34 archive entries, 5 catalogue records, 121 core samples and 10 texture readings')
def hashes():
 return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Taimyr*'))if p.suffix in ('.csv','.json')}
def verify(records,manifest,original):
 build(original)
 assert manifest['taimyr_audits']==hashes()
 assert all(v['key']not in records for v in read('symbols'))
if __name__=='__main__':build('--sources'in sys.argv)
