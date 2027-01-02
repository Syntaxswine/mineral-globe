"""Rosnedra order appendices, two North Pacific district checks and quartz GC–MS.
python koryak.py [--sources] [--write] from source/occurrences.
"""
from pathlib import Path
import csv,io,json,math,re,sys,zipfile
from collections import Counter,defaultdict
from decimal import Decimal
import creeks as c, disc, far
from disc import root,sha
cache=Path('atlas36/koryak41')
def emit(s,b):
 p=root/('Vugg-Koryak'+s)
 if '--write' in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b,p
def table(k,a):
 b=io.StringIO();w=csv.DictWriter(b,fieldnames=a[0],lineterminator='\n')
 w.writeheader();w.writerows(a);emit('-'+k+'.csv',b.getvalue().encode('utf8'))
def read(k):return disc.ref('Koryak-'+k)
def hashes():return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Koryak*'))if p.suffix in ('.csv','.json')}
def raw(k):return (cache/k).read_bytes()
def url(k):return (cache/(k+'.url')).read_text('utf8').strip()
def sources():
 import fitz
 from lxml import html
 files=[];pages=[];members=[]
 def page_list(k,b,indices=None):
  with fitz.open(stream=b,filetype='pdf')as f:
   for i in indices or range(1,len(f)+1):
    pages.append(dict(file=k,page=i,sha256_text=sha(f[i-1].get_text().encode('utf8'))))
 def register(k):
  b=raw(k);files.append(dict(file=k,url=url(k),bytes=len(b),sha256=sha(b)))
 def parsed(k):
  b=raw(k)
  try:s=b.decode('utf8')
  except UnicodeDecodeError:s=b.decode('cp1251')
  return html.fromstring(s)
 for k in orders:
  page=parsed(k+'.html');w=k+'.xlsx'
  assert any(url(w).endswith(link)for link in page.xpath('//a[contains(@href,".xlsx")]/@href'))
  register(k+'.html');register(w)
 for k in 'k1.html k2.html kamt.pdf dv.html dv.pdf d2026.html d26.xlsx dper.docx epi.pdf epi.xml s.zip rod.pdf'.split():register(k)
 for k,pp in [('kamt',[24,50]),('dv',[1]),('epi',[1,3,4,5,6,9,10,11,12,18]),('rod',[1,5,6,7,8,13,14])]:
  page_list(k+'.pdf',raw(k+'.pdf'),pp)
 z=zipfile.ZipFile(cache/'s.zip')
 for name in z.namelist():
  b=z.read(name)
  members.append(dict(file=name,bytes=len(b),sha256=sha(b)))
  if name.endswith('.pdf'):page_list(name,b)
 table('sources',files);table('pages',pages);table('members',members)
 refs=[]
 for source,key in [('k1.html','14572'),('k2.html','31571')]:
  s=txt(parsed(source).text_content())
  assert 'номер БД: '+key in s and 'золото' in s
  y,x=re.search(r'координаты: \(([0-9.]+) ([0-9.]+)\) \(прибл. \+- 60 минут\)',s).groups()
  refs.append(dict(id=key,name=re.search('Паспорт месторождения (.+?) месторождение:',s)[1],
   year=re.search('год создания паспорта: (....)',s)[1],lon=x,lat=y,uncertainty_minutes=60,source=source))
 table('catalogue',refs)
orders='182 186 203 241 253 254 281 314 317 326 387 418 426 444 498 535 606 617 624 627 733 745 858 4 47 107 503'.split()
def num(v):return float(str(v).replace(',','.').strip())
def txt(v):return '' if v is None else ' '.join(str(v).split())
def groups(d):
 import openpyxl as xl
 for k in orders:
  b=xl.load_workbook(d/(k+'.xlsx'),data_only=True,read_only=True)
  w=b.active;w.reset_dimensions()
  items=[];region=None
  for i,r in enumerate(w.iter_rows(max_col=16,values_only=True),1):
   if i==7:assert 'ГСК-2011'in r[3],(k,i,r)
   if i<=10:continue
   if r[1] is not None and r[2] is not None:
    assert r[0]and region
    items.append((k,region,i,r,[]))
   elif txt(r[0]) and not r[2] and r[5] is None:region=txt(r[0])
   if txt(r[4])or txt(r[5]):items[-1][-1].append((i,r))
  yield from items
  b.close()
def dms(r):
 a,b,c,e,f,g=map(num,r[5:11])
 assert 40<=a<83 and 15<=abs(e)<=180 and 0<=b<60 and 0<=f<60 and 0<=c<60 and 0<=g<60,(a,b,c,e,f,g)
 return (math.copysign(abs(e)+f/60+g/3600,e),a+b/60+c/3600)
def rings(pts):
 a=[];head=[];ban=False
 for j,t in pts:
  if t[5]is None:
   s=txt(t[4]);head.append(s)
   if 'исключ' in s.lower():ban=True
   continue
  if not a or head or txt(t[4])=='1':
   a.append((ban,' '.join(head),[]));head=[]
  a[-1][2].append((j,t,dms(t)))
 return a
def english(s):
 # Component cues for search. Raw commodity wording and the order cell remain authoritative.
 tags=[]
 for reg,label in [
  ('россыпн','Placer'),('золот','Gold'),('медн|медь','Copper'),('сереб','Silver'),('цинк','Zinc'),('свин','Lead'),
  ('вольфрам','Tungsten'),('олов','Tin'),('индий','Indium'),('висмут','Bismuth'),('плавиков','Fluorite'),('уран','Uranium'),
  ('сурьм','Antimony'),('титан','Titanium'),('желез','Iron'),('алмаз','Diamond'),('графит','Graphite'),('хром','Chromium'),
  ('марган','Manganese'),('пес','Sand'),('циркони','Zirconium'),('глины','Clay'),('бентонит','Bentonite'),('туф','Tuff'),
  ('каолин','Kaolin'),('мусковит','Muscovite'),('пегматит','Pegmatite'),('известня','Limestone'),('каменная соль','Halite'),
  ('кварцит','Quartzite'),('кварц(?!ит)','Quartz'),('кианит','Kyanite'),('уголь','Coal'),('цеолит','Zeolite'),
  ('яшма','Jasper'),('алеврит','Silt'),('гранодиорит','Granodiorite'),('минеральной ват','Mineral wool feedstock'),
  ('суглин','Loam'),('отвал','Dump material')]:
  if re.search(reg,s.lower()):tags.append(label)
 assert tags,s
 return ', '.join(tags)
def extracts():
 from lxml import html
 listings=[];vertices=[];heads=[];dates={}
 for k in orders:
  label=txt(html.fromstring(raw(k+'.html').decode('utf8')).text_content())
  ds,re_num=re.search(r'от (\d{2}\.\d{2}\.\d{4})\s*№\s*(\d+)',label).groups()
  assert k==re_num
  dates[k]='-'.join(ds.split('.')[::-1])
 for k,region,i,r,records in groups(cache):
  key='RN-'+k+'-'+str(i)
  note=[]
  for j,t in records:
   if t[5] is None:
    heads.append(dict(key=key,row=j,heading=txt(t[4])))
    if 'исключ'in txt(t[4]).lower():note.append(j)
  listings.append(dict(key=key,order=k,date=dates[k],row=i,last=records[-1][0],item=txt(r[0]),region=region,
   name=txt(r[2]),raw_commodity=txt(r[1]),tags=english(txt(r[1])),km2=num(r[3]),reserve_text=txt(r[11]),basis=txt(r[12]),
   purpose=txt(r[13]),offer=txt(r[14]),period=txt(r[15]),exclusions=' '.join(map(str,note)),
   row_sha256=sha(c.packed([txt(v)for v in r]))))
  for m,(omit,title,rr)in enumerate(rings(records),1):
   for j,t,pt in rr:
    vertices.append(dict(key=key,part=m,exclusion=int(omit),row=j,point=txt(t[4]),**dict(zip('FGHIJK',map(txt,t[5:11])))))
 table('entries',listings);table('vertices',vertices);table('headings',heads)
def geometry(data):
 import shapely as sh,pyproj as pp
 trans=pp.Transformer.from_crs(7683,4326,always_xy=True,allow_ballpark=False)
 assert 0<=trans.accuracy<=1
 geod=pp.CRS.from_epsg(7683).get_geod()
 coords=defaultdict(lambda:defaultdict(list));starts={}
 for t in read('vertices'):
  v=dms([None]*5+[t[k]for k in 'FGHIJK'])
  starts[t['key'],int(t['row'])]=v
  if t['exclusion']=='1':continue
  coords[t['key']][t['part']].append(v)
 entries=read('entries')
 assert all(starts['RN-418-48',48+i]==starts['RN-326-56',56+i]for i in range(6))
 groups={};results=[];features={};shapes={}
 for t in entries:
  key=t['key'];parts=list(coords[key].values())
  assert all(len(v)>=3 for v in parts)
  polygons=[sh.Polygon(v)for v in parts]
  assert sh.MultiPolygon(polygons).is_valid,key
  size=sum(abs(geod.geometry_area_perimeter(v)[0])for v in polygons)/1e6
  issues=[]
  if t['exclusions']:issues.append('Exclusions need review')
  if abs(size-float(t['km2']))>max(.011,.01*size):issues.append('Area disagreement')
  if key=='RN-418-48':issues.append('Six vertices repeat RN-326-56')
  hold=' · '.join(issues)
  rings84=[[[round(z,8)for z in trans.transform(x,y)]for x,y in part]for part in parts]
  geom=sh.MultiPolygon([sh.Polygon(v)for v in rings84])
  assert geom.is_valid and all(a.bounds[2]-a.bounds[0]<3 for a in geom.geoms)
  if not hold:
   canon=groups.setdefault(geom.normalize().wkb,key)
   shapes[key]=geom
   if key==canon:features[key]=rings84
   p=max(geom.geoms,key=lambda g:g.area).representative_point()
   x,y=round(p.x,8),round(p.y,8)
   assert geom.contains(sh.Point(x,y))
  else:canon=x=y=''
  results.append(dict(key=key,parts=len(parts),gross_km2=round(size,5),hold=hold,marker=canon,lon=x,lat=y))
 assert {t['key']for t in results if 'Area' in t['hold']}=={'RN-326-49','RN-418-48'}
 # Count core associations by exact shape. Keep extra points, with a separate distinct site count.
 positions=[];ids=[];counter=Counter()
 def add(k,no,x,y):
  if 40<=y<84 and (x>=15 or x< -170):
   ids.append((k,no));positions.append((x,y))
 for row in data['rows']:add(row[7],1,*row[:2])
 for i,x,y in data['extra']:
  counter[i]+=1;add(data['rows'][i][7],1+counter[i],x,y)
 tree=sh.STRtree(sh.points(positions))
 assoc=[];stats={}
 for k in features:
  js=sorted(tree.query(shapes[k],predicate='covers'))
  stats[k]=len({ids[j][0]for j in js})
  for j in js:
   assoc.append(dict(key=k,site=ids[j][0],location=ids[j][1],lon=positions[j][0],lat=positions[j][1]))
 for t in results:t['records']=stats.get(t['marker'],'')
 table('map',results)
 print('Order rows, outlines, held, empty, core positions:',len(entries),len(features),sum(bool(r['hold'])for r in results),sum(n==0 for n in stats.values()),len(assoc))
 if assoc:table('inside',assoc)
 return features,shapes
def thermal():
 import fitz
 from lxml import etree
 doc=etree.fromstring(raw('epi.xml'),parser=etree.XMLParser(resolve_entities=False,no_network=True))
 def body(n):
  t,=doc.xpath('//table-wrap[@id="minerals-15-00002-t00'+str(n)+'"]')
  return [[txt(' '.join(c.itertext()))for c in tr]for tr in t.xpath('.//tr')]
 r2=body(2);r3=body(3)
 assert [v[0]for v in r3[-5:]]==['CO 2','H 2 O','Ar','Number of components','CO 2 /(CO 2 +H 2 O)']
 a=[];b=[]
 z=zipfile.ZipFile(cache/'s.zip')
 for j,sample in enumerate(['BAR 2-1','RSV-3','Laz 1/1','К-97','3053-3'],2):
  name=r3[0][j];r,=[x for x in r2 if x[0]==name];index=r2.index(r)
  filename='Table_S'+str(j)+'_'+name+'.pdf'
  with fitz.open(stream=z.read(filename),filetype='pdf')as f:
   title=txt(f[0].get_text())
   assert 'Quartz '+sample in title
   n=re.search(r'(\d+) components',title)[1]
   a.append(dict(key='S'+str(j),name=name,sample=sample,method='Crushed quartz GC-MS',file=filename,
    declared=n,table3=r3[-2][j-1],water=r3[-4][j],co2=r3[-5][j],ratio=r3[-1][j-1],table2_row=index,
    types=r[1],inclusions=r[2],Th_C_range_mean=r[3],ice_C=r[4],eutectic_C=r[5],NaCl_eq_wt_pct=r[6],bar=r[7]))
   seq=0
   for p in f:
    # Follow PDF stream order so wrapped names and rows with vertically offset area labels stay intact.
    q=[];found=0
    words=p.get_text('words')
    for x,y,_,_,s,*_ in words:
     if x<105:q=[]
     q.append((x,y,s))
     if not (484<x<513 and re.fullmatch(r'<?[0-9.]+',s)):continue
     assert len(q)>=6 and 275<=q[-4][0]<329 and y-q[0][1]<17 and 355<q[-3][0]<407 and 407<q[-2][0]<456
     formula,*names,cas,mass,rt,val=[v[2]for v in q]
     assert re.fullmatch(r'\d+-\d\d-\d|[xх]',cas) and mass.isdigit() and float(rt)>0 and float(val.strip('<'))>0
     assert 79<q[0][0]<98 and 151<q[1][0]<190
     seq+=1;found+=1
     b.append(dict(key='S%d-%03d'%(j,seq),group='S'+str(j),sample=sample,page=p.number+1,row=found,
      formula=formula,component=' '.join(names),cas_printed=cas,mass=mass,rt_min=rt,area_pct=val,x_pt=round(x,2),y_pt=round(y,2)))
     q=[]
    assert found==len([v for v in words if 365<v[0]<390 and v[4].isdigit()]),(j,p.number,found)
 table('fluids',a);table('peaks',b)
def totals():
 rows=read('peaks');out=[]
 for i,t in enumerate(read('fluids')):
  peaks=[r for r in rows if r['group']==t['key']]
  assert len(peaks)==[167,154,210,201,189][i]
  assert [p['key']for p in peaks]==[t['key']+'-%03d'%n for n in range(1,len(peaks)+1)]
  def find(cas):
   p,=[r for r in peaks if r['cas_printed']==cas]
   return Decimal(p['area_pct'])
  water=find('7732-18-5');co2=find('124-38-9')
  limits=[r for r in peaks if r['area_pct'].startswith('<')]
  sub=sum(Decimal(r['area_pct'])for r in peaks if r not in limits)
  upper=sub+sum(Decimal(r['area_pct'][1:])for r in limits)
  out.append(dict(key=t['key'],rows=len(peaks),limits=len(limits),uncensored_sum=sub,plus_limits=upper,
   water=water,co2=co2,ch4=find('74-82-8'),ratio=round(co2/(co2+water),5)))
 table('totals',out)
def growth():
 table('growth',[dict(key='KG'+str(i),file=f+'.pdf',page=p,locator=loc,earlier=a,later=b,scope=s)
  for i,(f,p,loc,a,b,s)in enumerate([
   ('epi',3,'Baranyevskoe · final paragraph','Gold–pyrite–quartz','Gold–sulfosalt–quartz','Study describes early material. Its later assemblage illustration cannot date a specific gas peak.'),
   ('epi',5,'Maletoyvayam · two associations','Pyrite–quartz','Au-bearing maletoyvayamite–quartz','Stage model cited by the authors. No allocation of individual volatiles.'),
   ('rod',6,'Rodnikovoe · Fig. 5a–d discussion','Au–Ag alloy','Acanthite','Rims in the first assemblage.'),
   ('rod',6,'Rodnikovoe · Fig. 5a–d discussion','Au–Ag alloy','Aguilarite','A separate rim possibility. No sequence between the two rim minerals.'),
   ('rod',7,'Rodnikovoe · Fig. 5g–h caption','Acanthite','Jalpaite','Replacement texture. See also the first assemblage on page 6.'),
   ('rod',8,'Rodnikovoe · Fig. 6a, d','Au–Ag alloy','Uytenbogaardtite','Use the caption and the discussion together. The text on page 6 also refers to Fig. 5.'),
   ('rod',8,'Rodnikovoe · Fig. 6f caption','Acanthite','Ag5Cu2S5 phase','Only described as close to mckinstryite.'),
   ('rod',14,'Rodnikovoe · second assemblage interpretation','Uytenbogaardtite replacement','Acanthite replacement','Author sequence for replacement of the alloy. Independent of the first assemblage.')
  ],1)])
def sensitivity(shapes):
 # A half-minute experiment on the two angular controls. No accuracy is assigned to the original points.
 import shapely as sh
 atlas={r['site']:r for r in disc.ref('NE-Asia')}
 rows=read('inside')
 assert {(r['key'],r['site']) for r in rows}=={('RN-326-12','NEA-686'),('RN-606-33','NEA-1163')}
 for t in rows:
  v=atlas[t['site']];g=shapes[t['key']]
  x=float(v['longitude']);y=float(v['latitude'])
  assert v['latitude_dms'].endswith('00N') and v['longitude_dms'].endswith('00E')
  assert abs(x-float(t['lon']))<1e-6 and abs(y-float(t['lat']))<1e-6
  part,=[i for i,p in enumerate(g.geoms,1)if p.covers(sh.Point(x,y))]
  n=sum(g.covers(sh.Point(x+i/120,y+j/120))for i in (-1,1)for j in (-1,1))
  assert (part,c.metrics(g,x,y),n)=={'NEA-686':(2,(1,.416),0),'NEA-1163':(1,(1,.435),2)}[t['site']]
 print('Two core references · 0/4 and 2/4 half-minute corners remain within the same outline')
def checks(shapes):
 import shapely as sh,numpy as np
 from pyproj import CRS, Transformer
 districts={k:sh.Polygon(pts)for k,i,pts in json.loads((root/'Vugg-Creeks-rings.json').read_bytes())if k in ('P58-06','P58-08')}
 steps=[]
 # Compare complete boundaries as well as points. Local metric distances are approximate.
 for key in ['RN-627-18','RN-627-12','RN-606-26','RN-606-22','RN-624-25']:
  g=shapes[key];mid=g.centroid
  trans=Transformer.from_crs(4326,CRS.from_proj4(f'+proj=aeqd +lon_0={mid.x} +lat_0={mid.y} +R=6371008.8 +units=m'),always_xy=True)
  def project(g):return sh.transform(sh.segmentize(g,.002),lambda xy:np.array(trans.transform(xy[:,0],xy[:,1])).T)
  for k,v in districts.items():
   steps.append(dict(key=key,district=k,relation='Inside'if v.covers(g)else 'Partial'if v.intersects(g)else 'Outside',
    edge_gap_km=round(project(g).boundary.distance(project(v).boundary)/1000,3)))
 table('districts',steps)
 controls=[]
 def add(key,label,x,y,source):
  inside,km=c.metrics(shapes[key],x,y)
  controls.append(dict(key=key,control=label,lon=x,lat=y,inside=inside,edge_km=km,source=source))
 for key in ['RN-627-18','RN-627-12','RN-606-22']:
  for t in far.read('survey'):
   if t['key'] in ('FEP-0105','FEP-0107'):add(key,t['key'],t['lon'],t['lat'],'Vugg-FarEast-survey.csv')
  for t in read('catalogue'):add(key,t['id'],t['lon'],t['lat'],t['source'])
 for t in disc.ref('Chita-tungsten'):
  if t['id'] in ('258','261'):add('RN-326-42',t['id'],t['lon'],t['lat'],'Vugg-Chita-tungsten.csv')
 for t in disc.ref('Kukulbey-mines'):
  if t['site'] in ('KUK-1','KUK-2'):add('RN-326-42',t['site'],t['longitude'],t['latitude'],'Vugg-Kukulbey-mines.csv')
 assert len(controls)==16
 table('controls',controls)
def build(data,original):
 if original:sources();extracts();thermal()
 features,shapes=geometry(data)
 sensitivity(shapes);checks(shapes);totals();growth()
 d={k:read(k)for k in 'entries map inside controls districts catalogue sources growth peaks totals fluids'.split()}
 d['features']=features
 d['compare']={k:pts for k,i,pts in json.loads((root/'Vugg-Creeks-rings.json').read_bytes())if k in ('P58-06','P58-08')}
 assert (len(d['entries']),len(features),len(d['peaks']),len(d['growth']))==(111,88,921,8)
 assert sum(int(t['inclusions'])for t in d['fluids'])==210
 assert [t['key']for t in d['map']if t['marker']=='RN-627-18']==['RN-627-18','RN-858-26']
 assert sum(t['records']=='0' and t['marker']==t['key']for t in d['map'])==86
 emit('.json',c.packed(d))
 print('Kamchatka · 5 quartz runs, 921 area entries, 210 microthermometric observations in five groups')
def verify(data,records,manifest,original):
 build(data,original)
 assert hashes()==manifest['koryak_audits']
 assert all(t['site']in records for t in read('inside'))
if __name__=='__main__':build(disc.public_data(),'--sources'in sys.argv)
