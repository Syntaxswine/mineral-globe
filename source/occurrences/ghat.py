"""Kerala district lithologies and quarry symbols. Rebuild from published extracts or check against the PDFs."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('ghat106')
def read(k):return table('Ghat-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Ghat-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join((s or '').split())
def scr(s):return ''.join(s.split())
def fingerprint(row):return sha(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode())
dist=['Thiruvananthapuram','Kollam','Pathanamthitta','Idukki','Ernakulam','Thrissur','Palakkad','Kannur']
# State map print order, district layer in boundary drawing, and source PDF list index.
order=[4,3,1,6,2,0,5,7]
boundary=[8,13,12,9,7,6,5,1]
types={'0.90196 0 0':'Granite (building stone)','0 1 0':'Laterite','1 0 0.77255':'Dimension stone','0 0.43922 1':'Ordinary clay','0.45098 0.45098 0':'Ordinary sand'}
def grids(k,start,end):
 import pdfplumber
 with pdfplumber.open(d/(k+'.pdf'))as x:
  for i in range(start,end+1):
   t=x.pages[i-1]
   for j,g in enumerate(t.extract_tables(),1):
    yield (i,j,[[clean(s)if s else '' for s in row]for row in g])

import pypdf
def rawmap(k):
 p=pypdf.PdfReader(d/(k+'.pdf')).pages[0]
 return p.get_contents().get_data().decode("latin1").replace('\r','')
def titles(r):return [s.split(')')[0]for s in r.split('/Title (')[1:]]

def layers(k):
 return rawmap(k).split('/Title (')[1:]
def verts(s):
 return [(float(x),float(y),j) for x,y,j in re.findall(r'([.\d]+) ([.\d]+) ([ml])(?=[ \n])',s)]
def tags(s):
 return re.findall(r'([.\d]+ [.\d]+ [.\d]+) rg|/ESRIDefaultMarker 1 Tf\n([.\d]+) 0 0 ([.\d]+) ([.\d]+) ([.\d]+) Tm\n\((.*?)\)Tj',s)
def pts(s):
 c=''
 for color,w,h,x,y,m in tags(s):
  if color:c=color
  else:yield (float(x),float(y),m,c,float(w),float(h))

import numpy as np
def paths(z):
 gs=[]
 for x,y,j in verts(z):
  if j=='m':gs.append([])
  gs[-1].append([x,y])
 return [np.array(g) for g in gs]
def solve(a,b):
 return np.array([np.polyfit(a[:,i],b[:,i],1)for i in (0,1)])
def tr(a,coeff):return a*coeff[:,0]+coeff[:,1]
def trans(z,h):
 a=paths(z[1])[1:];b=paths(h[1])[1:];b.pop(13 if 'paththaluk' in h[4]else 14)
 tick=np.array([v[0]for v in paths(h[3])if len(v)==2][::2])
 assert tick.shape==(34,2)
 ct=np.array([np.polyfit(tick[:14,0],np.arange(14)/4+74.5,1),np.polyfit(tick[14:,1],np.arange(20)/4+8.25,1)])
 aa=np.concatenate([[np.min(p,axis=0),np.max(p,axis=0)]for p in a])
 bb=np.concatenate([[np.min(p,axis=0),np.max(p,axis=0)]for p in b])
 return solve(aa,bb),ct
def sitechars(z):
 return [t for t in pts(z)if t[2]not in (r'\050',r'\051',',','*')]

def product(m,c):
 if c=='0 0 0':return {'#':'Lime shell','%':'Brick or tile clay'}[m]
 return types.get(c,'')
def calibrate():
 from shapely.geometry import Polygon
 z=layers('state')
 a,b=trans(z,layers('loc1'))
 alt,other=trans(z,layers('loc2'))
 P=paths(z[1])[1:]
 assert len(P)==14
 outlines=[Polygon(tr(tr(P[ix],a),b)).buffer(0)for ix in boundary]
 return z,a,b,alt,other,outlines
def review(rows):
 import yearbook
 _,changes,_=yearbook.spatial([[float(t['lon']),float(t['lat']),t['name'],'India','','','',t['key']]for t in rows if not t['hold']],table('country-coverage'))
 for t in rows:
  if not t['hold']:
   t['world']=changes.get(t['key'],'IN')
   if t['world']!='IN':t['hold']='Country comparison'
   else:t['site']=t['key']
 print('Review',Counter(t['hold']for t in rows))
def distance(x,y,u,v):
 from pyproj import Geod
 if not hasattr(distance,'g'):distance.g=Geod(ellps='WGS84')
 return round(distance.g.inv(float(x),float(y),float(u),float(v))[2],1)
def mosaic(z,a,b,alt,other,outlines):
 from shapely.geometry import Point
 import shapely.ops as ops
 from pyproj import Transformer
 project=Transformer.from_crs(4326,32643,always_xy=True).transform
 regions=[ops.transform(project,g) for g in outlines]
 out=[];seen={};num=0
 for layer,j in enumerate(order,3):
  for order_no,(x,y,m,c,w,h) in enumerate(sitechars(z[layer]),1):
   num+=1;k='KQM-'+str(num)
   # Approximate centre of a 700-unit wide marker, retain original text matrix.
   p=np.array([x+0.35*w,y+0.35*h])
   lon,lat=tr(tr(p,a),b)
   lon2,lat2=tr(tr(p,alt),other)
   delta=distance(lon,lat,lon2,lat2)
   edge=round(regions[j].distance(Point(*project(lon,lat))),1)
   mat=product(m,c)
   hold='Check colour'if not mat else 'District boundary'if edge>1000 else ''
   prior=seen.setdefault((layer,x,y,m,c),k)
   if k!=prior:hold='Repeated symbol position'
   out.append(dict(key=k,number=num,name=dist[j]+' · symbol '+str(order_no),district=dist[j],layer=layer,ordinal=order_no,marker=m,colour=c,x=x,y=y,font_x=w,font_y=h,material=mat,lon=round(lon,6),lat=round(lat,6),alt_lon=round(lon2,6),alt_lat=round(lat2,6),check_m=delta,outside_m=edge,first=prior if k!=prior else '',world='',hold=hold,site=''))
 print('State symbols',len(out),max(t['check_m']for t in out))
 review(out);save('map',out)
sections={'thir':(0,35,54,'Varkala Chirayinkizh Nedumangad Thiruvananthapuram Kattakkada Neyyattinkara'.split()),
 'kol':(1,30,41,'Kunnathur Kollam Kottarakkara Pathanapuram Punalur'.split()),
 'path':(2,30,60,'Mallappally Thiruvalla Ranni Kozhencherry Adoor Konni'.split())}
def field(outlines,cached=False):
 from shapely.geometry import Point
 out=[]
 for tag,(district,start,end,areas)in sections.items():
  h=-1;parents={}
  for page,j,g in (load(tag+'-grid')if cached else grids(tag,start,end)):
   for i,t in enumerate(g,1):
    if len(t)!=9:continue
    if 'uarry'in t[0]+t[1]:
     h+=1;continue
    if not t[0]:
     if t[4]:
      assert t[4]=='(Water Filled)'and out[-1]['status']=='Abandoned'and i==1
      out[-1]['status']+=' '+t[4]
      out[-1]['continued']=page
     continue
    no=scr(t[0]);group=re.match(r'\d+',no)[0]
    if t[1]:parents[group]=(t[1],no)
    code,anchor=parents[group]
    key='KQF-'+str(len(out)+1);area=areas[h]
    x,y=map(float,[scr(t[3]),scr(t[2])])
    edge=round(111000*outlines[district].distance(Point(x,y)))
    hold='Printed coordinate'if not 74<x<78 or not 8<y<13 else 'District comparison'if edge>2000 else ''
    out.append(dict(key=key,name=area+' · location '+no,district=dist[district],taluk=area,location=no,group=group,report=tag,page=page,grid=j,row=i,continued='',code=t[1],group_code=code,anchor_row=anchor,dmg=t[5],status=t[4],latitude=t[2],longitude=t[3],lat=scr(t[2]),lon=scr(t[3]),area_ha=t[7],wall_ft=t[8],material='Crystalline building stone',distance_to_district_m=edge,sha256=fingerprint(t[:6]+t[7:]),world='',hold=hold,site=''))
  assert h+1==len(areas)
 review(out);save('field',out)
 print('Field',Counter(t['district'] for t in out),[(t['location'],t['district'],t['lon'],t['lat'],t['distance_to_district_m'])for t in out if t['hold']][:18])

PLACE={'IND0756':'GHM-1','IND0818':'GHM-2'}
products='Heavy mineral sand, Ilmenite, Rutile, Zircon, Monazite, Garnet'
bounds=[
 ('Sivaganga · TAMIN','Tamil Nadu · Sivaganga','Graphite','sal',6,'9 53 11.76','9 54 0.72','78 23 40.20','78 27 0.36','TAMIN feasibility pp. 6, 9, 16 · also siv p. 63','Existing operation in report','2017 filing','Name, state, operator and graphite match the yearbook.'),
 ('Chettichavadi Jaghir · Dalmia','Tamil Nadu · Salem','Magnesite, Dunite','sd3',51,'11 43 09.71','11 44 36.233','78 07 23.268','78 09 13.068','EAC pp. 50–51 · 449.364 ha. Also sd2 pp. 166–167, sd0 pp. 63, 66','Mining stopped 11 Jan 2017 per earlier minutes','2023 minutes','Two yearbook rows both say magnesite. The Dalmia filing also names dunite. The later assumed-active label does not document a restart.'),
 ('Manavalakurichi · IREL · 7.06 ha','Tamil Nadu · Kanyakumari',products,'sd4',17,'8 08 16','8 09 10','77 18 14','77 17 31','CRZ minutes pp. 17–18 · sand goes to plant on another lease','Operating since 1970 per filing','2018 minutes','IND0676 has no unique lease key. The two filings share processing infrastructure.'),
 ('Manavalakurichi · IREL · 141.2269 ha','Tamil Nadu · Kanyakumari',products,'sd4',21,'8 08 14','8 10 31','77 15 50','77 18 16','CRZ minutes pp. 21–23 · includes mineral separation plant','Operating since 1984 per filing','2018 minutes','IND0676 kept open. Products describe the project, not separate workings.'),
 ('Chavara · IREL · NK Block IVEE','Kerala · Kollam','Heavy mineral sand','chav4',6,'9 00 55.97','9 02 03.80','76 31 17.19','76 30 29.90','IREL pre-feasibility pp. 1, 5–7 · Neendakara–Kayamkulam','Operating since 2011 per filing','Pre-feasibility report','Multiple blocks. Do not equate Chavara with a unique IND0990 site or the KMML operation.')]
def dms(t):
 a,b,c=map(float,t.split());assert 0<=b<60 and 0<=c<60
 return a+b/60+c/3600
def leases():
 out=[]
 for i,(name,region,material,f,page,a,b,c,e,loc,status,dated,note)in enumerate(bounds,1):
  key='GHM-'+str(i);fid=next((k for k,v in PLACE.items()if v==key),'')
  x,y=(dms(c)+dms(e))/2,(dms(a)+dms(b))/2
  out.append(dict(key=key,name=name,district=region,material=material,file=f+'.pdf',page=page,lat1=a,lat2=b,lon1=c,lon2=e,lon=round(x,7),lat=round(y,7),diagonal_m=distance(dms(c),dms(a),dms(e),dms(b)),fid=fid,locator=loc,decision=note,status=status,dated=dated,hold='',site='',world=''))
 review(out);save('leases',out)
def mapped():return[t for k in ('field','map','leases')for t in read(k)if t['site']]
basefiles='state.pdf loc1.pdf loc2.pdf mis.html thir.pdf kol.pdf path.pdf dept.html sal.pdf siv.pdf sd0.pdf sd2.pdf sd3.pdf sd4.pdf chav4.pdf'.split()
def register(put,links):
 u=urls()
 for f in basefiles:links['ghat106/'+f]=u[f]
 for t in mapped():
  k=t['site'][:3];fields=t['material'].split(', ')
  if k=='KQM':
   file='state.pdf';page='1';loc='State mosaic · layer '+t['layer']+' · symbol '+t['ordinal']
   pos='Map symbol · approximate kilometre scale or coarser'
   method='Quarry symbol';date='DMG state map · date unspecified';status='Mapped · activity unknown'
  elif k=='KQF':
   file=t['report']+'.pdf';page=t['page'];loc=t['district']+' · p. '+page+' · row '+t['row']+' · location '+t['location']
   pos='Survey location · may represent a group of pits'
   method='Quarry survey';date='Field programme · 2020–21';status=t['status']or'No status on row'
  else:
   file=t['file'];page=t['page'];loc=t['locator']
   pos='Lease bounds midpoint · not a pit location'
   method='Lease reference';date=t['dated'];status=t['status']
  put(t['site'],k,float(t['lon']),float(t['lat']),'India',t['district'],t['name'],status,fields[0],', '.join(fields[1:]),method,u[file]+'#page='+page,t['material'],position=pos,file='ghat106/'+file,locator=loc,dated=date)

idx=[*range(7),*range(9,15)]
def lists(cached=False):
 out=[]
 for i in idx:
  key='dm'+str(i)
  late=i>=9
  for pg,j,g in (load(key+'-grid')if cached else grids(key,1,len(pypdf.PdfReader(d/(key+'.pdf')).pages))):
   for n,t in enumerate(g,1):
    if (i,pg,j,n)==(6,1,1,2):
     assert t[0].startswith('525 Granite(Building Biotite Granite Erimayoor-II')
     t=['525','Granite(Building Stone)','Biotite Granite','Erimayoor-II','','']
    off=int(i in (4,5)or late)
    if not t[off].isdigit():continue
    if late:
     district='Malappuram'
     taluk=['Ernad','Nilambur','Perinthalmanna','Ponnani','Tirur','Tirurangadi'][i-9]
     assert len(t)==10+(i==10)
     code,date,mat=t[1:4]
     village,loc,status=t[4+(i==10)],t[6+(i==10)],t[-1]
     rock=''
    else:
     district=dist[i]
     code,mat,rock,village=t[off:off+4]
     loc=t[off+4]if i not in(3,6)else ''
     taluk=status=date=''
    keyid='D'+str(i)+'-'+code
    record=dict(key=keyid,district=district,taluk=taluk,code=code,material=mat,rock=rock,village=village,locality=loc,date=date,status=status,file=key+'.pdf',page=pg,grid=j,row=n)
    record['sha256']=fingerprint([code,mat,rock,village,loc,date,status])
    out.append(record)
 counts=Counter(t['key']for t in out)
 for t in out:
  if counts[t['key']]>1:t['key']+='-'+str(t['page'])+'-'+str(t['row'])
 assert len(set(t['key']for t in out))==len(out)
 save('lists',out)
 print('District lists',len(out),len(counts))
def links():
 look=defaultdict(list);out=[];used=Counter()
 for t in read('lists'):look[t['district'],t['code']].append(t)
 for t in read('field'):
  cell=t['dmg']
  ok=re.fullmatch(r'\d+(?: *, *\d+)*',cell)
  for j,code in enumerate([x.strip()for x in cell.split(',')] if ok else [''],1):
   found=look[t['district'],code]
   decision='No numeric code'if not re.search(r'\d',cell)else 'Review cell'if not ok else 'Code absent'if not found else 'Repeated code'if len(found)!=1 else 'One list row'
   hit=found[0]if decision=='One list row'else {}
   if hit:used[hit['key']]+=1
   out.append(dict(key=t['key']+'-'+str(j),field=t['key'],district=t['district'],cell=cell,code=code,decision=decision,candidates='|'.join(r['key']for r in found),listed=hit.get('key',''),material=hit.get('material',''),rock=hit.get('rock',''),village=hit.get('village',''),locality=hit.get('locality','')))
 for t in out:t['mentions']=used[t['listed']]if t['listed']else ''
 print('Code tokens',len(out),Counter(t['decision']for t in out),len(used),Counter(used.values()))
 print('Products',Counter(t['material']for t in out))
 save('links',out)
def waters():
 out=[]
 for k in ('field','lists'):
  for t in read(k):
   if k=='lists'and t['district']!='Malappuram':continue
   val=scr(t['status']).lower()
   water='waterfilled'in val
   if not val:kind='No status'
   elif water and ('active'in val or 'tempor'in val or val.count('abandoned')>1):kind='Water and other status'
   elif water:kind='Water reported'
   else:kind='No water statement'
   out.append(dict(key=t['key'],source=k,district=t['district'],taluk=t['taluk'],location=t.get('location',t.get('code')),group=t.get('group',''),status=t['status'],water='yes'if water else '',reading=kind,dated=t.get('date','2020–21 programme'),site=t.get('site','')))
 print('Status',Counter((t['source'],t['reading'])for t in out))
 save('waters',out)

def contrasts():
 sets=defaultdict(list);out=[]
 for t in read('links'):sets[t['field']].append(t)
 for t in read('field'):
  rows=sets[t['key']]
  if len(rows)<2 or not all(r['material']=='Granite(Building Stone)' and r['rock'] for r in rows):continue
  rocks=Counter(r['rock']for r in rows)
  villages=sorted({r['village']for r in rows})
  strong=len(villages)==1 and bool(villages[0])and all(r['mentions']=='1' for r in rows)
  out.append(dict(key=t['key'],district=t['district'],area=t['taluk'],village=' | '.join(villages),links='|'.join(r['key']for r in rows),listed='|'.join(r['listed']for r in rows),labels=' | '.join(k+' × '+str(v)for k,v in rocks.items()),count=len(rows),different=len(rocks),single_village='yes'if strong else '',pair='yes'if set(rocks)=={'Charnockite','Garnet Biotite Gneiss'}else ''))
 save('contrasts',out)
 print('Contrasts',len(out),Counter((bool(t['single_village']),t['different']>1,bool(t['pair']))for t in out))
# Shaji et al. (2016), field excursion itinerary. E and N override typographical separators.
guide='https://www.researchgate.net/publication/344514268_Field_Excursion_Guide_Book_Kerala_Khondalite_Belt'
def stops():
 out=[]
 for i,(name,x,y,why)in enumerate([
 ('Koliakodu','76 53 27','8 38 21','The two nearest survey entries cite 620 and 621 separately. Both are water-filled in the survey. The detail map prints these codes together.'),
 ('Kakkodu','76 49 7','8 45 53','The nearest survey row cites both 691 and 692. Look for replacement rims on monazite. The guide discusses fluid alteration near melt crystallisation.'),
 ('Kottavattom','76 52 42','9 00 24','D1-242 lists charnockite at Kottavattom, Chakkuvarakkal. The nearest survey location lacks a DMG code. Seek a parcel or marked sample sketch.')],1):
  lon,lat=dms(x),dms(y)
  for k in ['field','map']:
   nearby=sorted((distance(lon,lat,t['lon'],t['lat']),t['key'])for t in read(k)if t['site'])
   for j,(gap,key)in enumerate(nearby[:3],1):
    out.append(dict(key=str(i)+'-'+k+'-'+str(j),stop=i,name=name,longitude=x,latitude=y,lon=round(lon,6),lat=round(lat,6),register=k,rank=j,neighbour=key,metres=gap,lead=why))
 save('stops',out)
 print('Nearest',[(t['name'],t['neighbour'],t['metres'])for t in out if t['rank']==1])
minerals=['Quartz','Plagioclase','K-feldspar','Garnet','Biotite','Orthopyroxene','Graphite','Ilmenite']
# Santosh 1991, Table 1 columns, Fig 3 x centre at 1,240px page height, Fig 13D markers at 2,500px.
def traverse():
 cols=[
 ('M1',140,'32.3 26.8 22.8 8.8 8.4 — 0.8 0.1',None,None),
 ('M2',195,'29.6 27.8 20.4 12.3 8.7 — 1.0 0.2',376,217),
 ('M3',230,'27.7 29.6 22.2 11.8 7.6 — 0.9 0.2',337,176),
 ('M4',255,'20.4 30.5 34.7 6.8 2.2 4.6 0.4 0.4',143,160),
 ('M8',379,'29.8 28.3 23.5 9.3 7.9 — 1.0 0.2',286,202),
 ('M11',550,'31.7 25.6 21.6 9.8 9.5 — 1.7 0.1',417,271)]
 out=[]
 for i,(key,x,raw,a,b)in enumerate(cols,1):
  modes=dict(zip(minerals,raw.split()))
  tot=round(sum(float(v)for v in modes.values()if v!='—'),1)
  row=dict(key=key,column=i,lithology='Charnockite'if key=='M4'else 'Gneiss',x_px=x,cm_from_M4=round((x-255)*50/49),**modes,total=tot,carbon_y=a,delta_y=b,carbon_ppm=round((467-a)*1.2/413,2)if a else '',delta13C_permil=round(-30*(b-50)/412,1)if b else '')
  out.append(row)
 save('traverse',out)
 print('Traverse',[(t['key'],t['total'],t['carbon_ppm'],t['delta13C_permil'])for t in out])
def windows():
 obs=table('Overprint-records')
 names={s for t in obs for s in t['strict_mapped_list'].split('|') if s}
 samples=read('traverse')
 full=[{m.lower()for m in minerals if t[m]!='—'}for t in samples]
 projected=[s&names for s in full]
 assert all(p=={'quartz'}for p in projected)
 out=[]
 for t in table('Pamir-windows'):
  k=t['tag']
  rr=[s for s in obs if s['candidate']==k]
  data=[set(filter(None,s['strict_mapped_list'].split('|')))for s in rr]
  same=[r for r,lst in zip(rr,data)if lst==projected[0]]
  both=[r for r,lst in zip(rr,data)if lst>=projected[0]]
  out.append(dict(key=k,place=t['region'],mineral=t['mineral'],listings=len(rr),overlap='|'.join(sorted(projected[0])),contains=len(both),exact=len(same),yes=sum(s['evidence']=='listed'for s in both),no=sum(s['evidence']=='unlisted'for s in both),exact_codes='|'.join(s['code']for s in same),test=t['test']))
 save('windows',out)
 print('Windows',[(f,sum(t[f]for t in out),sum(t[f]>0 for t in out))for f in ('contains','exact','listings')],sum(bool(t['yes']and t['no'])for t in out))

def registration(cached=False):
 # Coarse offsets voted independently by each axis, then a 2-D affine fit using neighbouring marks only.
 import pdfplumber
 out=[];controls=[]
 for i,district,target,labels,legend,header,sx,sy,ax,ay in [
  (0,1,(1257.5,-532.2),'242',2,'53',.000261,.000259,76.542504,9.139519),
  (1,0,(304.7,-1323.3),'620 621',5,'193, 196',.0003155,.0003135,76.796591,9.05319),
  (7,0,(920.2,-1101.8),'691 692',8,'171, 175',.0002195,.000219,76.618091,9.00469)]:
  k='tal'+str(i)
  if cached:ts=load('tc'+str(i))
  else:
   with pdfplumber.open(d/(k+'.pdf'))as doc:
    ts=[[round(c['x0'],3),round(c['top'],3),c['text'],c['non_stroking_color'],round(c['size'],2)]for c in doc.pages[0].chars]
  red=[a for a in ts if a[2]=='!'and a[3][0]>0.8 and a[4]==(6.96 if i==7 else 7.92)]
  points=np.array([[a[0],-a[1]]for a in red]).round(1)
  pts,ns=np.unique(points,axis=0,return_counts=True)
  rows=[t for t in read('map')if t['district']==dist[district]and t['material'].startswith('Granite')and t['site']]
  big=np.array([[float(t['lon']),float(t['lat'])]for t in rows])
  pred=pts*[sx,sy]+[ax,ay]
  train=np.linalg.norm(pts-target,axis=1)>2
  A=np.column_stack([pts,np.ones(len(pts))])
  for r in (125,80,80,80):
   gap=np.linalg.norm(pred[:,None,:]-big[None,:,:],axis=2)*110500
   include=train&(gap.min(1)<r)
   fit=np.linalg.lstsq(A[include],big[gap.argmin(1)[include]],rcond=None)[0]
   pred=A@fit
  for j,(x,y)in enumerate(pred):
   delta,row=min((distance(x,y,t['lon'],t['lat']),t['key'])for t in rows)
   controls.append(dict(file=k+'.pdf',left=pts[j,0],top=-pts[j,1],red=ns[j],used=int(include[j]),fit_lon=round(x,7),fit_lat=round(y,7),near=row,gap_m=delta))
  ref=next(t for t in controls if t['file']==k+'.pdf'and (t['left'],-t['top'])==target)
  residuals=[t['gap_m']for t in controls if t['file']==k+'.pdf'and t['used']]
  assert not ref['used']and ref['red']==len(labels.split())
  text=''.join(a[2]for a in ts)
  for n,label in enumerate(labels.split()):
   c=ts[text.index(label)]
   assert abs(c[0]-target[0])<10 and abs(c[1]+target[1])<8
   stop={0:3,1:1,7:2}[i]
   t=next(s for s in read('stops')if int(s['stop'])==stop)
   out.append(dict(key=label,stop=stop,name=t['name'],listed='D'+str(district)+'-'+label,**ref,label_left=c[0],label_top=c[1],legend='tal'+str(legend)+'.pdf',line=header,controls=len(residuals),median_m=round(float(np.median(residuals)),1),max_m=max(residuals),guide_m=distance(t['lon'],t['lat'],ref['fit_lon'],ref['fit_lat'])))
 save('fit',controls);save('marks',out)
 print('Registered',len(controls),[(t['key'],t['near'],t['gap_m'],t['guide_m'],t['controls'],t['max_m'])for t in out])

def profiles():
 # Santosh et al., Fig. 2, page rendered 2520 px high. Crop starts at x430 y1328.
 out=[]
 for name,base,one,bar,iso in [
  ('Gneiss',634,47,[627,582,598,590,540,598,606,628],[230,218,295,228,168,191,211,279]),
  ('Incipient charnockite',631,44,[623,578,561,517,310,502,611,611],[302,322,288,216,164,164,170,201])]:
  for temp,y,b in zip([300,400,500,600,700,800,900,1200],bar,iso):
   out.append(dict(key=('G'if name=='Gneiss'else'C')+str(temp),rock=name,step_C=temp,hist_y=y,point_y=b,zero_y=base,one_y=one,yield_ppm_C=round((base-y)/(base-one),2),delta13C_permil=round(50*(one-b)/(base-one),1)))
 save('profiles',out)
def salt(x):
 assert 0<=x<=21.2
 return round(1.78*x-0.0442*x**2+0.000557*x**3,2)
def fluids():
 rows=[]
 def add(place,file,p,locator,host,measure,reading,scope,limit,ice=None):
  rows.append(dict(key=str(len(rows)+1),locality=place,file=file+'.pdf',page=p,locator=locator,host=host,method=measure,reported=reading,scope=scope,caution=limit,ice_min_C=ice[0]if ice else '',ice_max_C=ice[1]if ice else '',trial_low=salt(-ice[1])if ice else '',trial_high=salt(-ice[0])if ice else ''))
 add('Mannantala','osa',33,'Fig. 11, also p. 32','Carbonic inclusion, host unspecified in caption','Laser Raman','CO₂ spectrum','One example from the charnockite quarry','Keep separate from the bulk quartz analyses. No numerical purity.')
 add('Southern Kerala','osa',31,'§2.8.2, Figs. 10–11','Several minerals','Heating and freezing','Most melt near −56.6 °C','Carbonic inclusions','Regional. Possible minor gases in some inclusions. No sample assignment.')
 add('Southern Kerala','osa',30,'§2.8.1–2.8.2, Fig. 9','Charnockite','Trail relationships','Carbonic → mixed carbonic and aqueous → aqueous','Proposed succession','An interpretation across textures. Late aqueous trails cannot stand for the initial fluid.')
 add('Kottavattom','osa',32,'p. 31, Klatt et al. (1988)','Incipient charnockite','Earlier work cited','Up to 14 mol% N₂','Some carbonic inclusions','Secondary quotation. No link to the illustrated Raman inclusion or to 16JT2.')
 add('Ponmudi','fi1',9,'§3.2.2, Fig. 9','Plagioclase at a garnet replacement front','Homogenisation to liquid','+26 to +30 °C','Carbonic inclusions. Some cavities show cubes.','The authors suspect modification in cleavable feldspar. Crystal identity and trapping conditions remain uncertain.')
 add('Ponmudi','fi1',9,'§3.2.2, Fig. 9 inset','Quartz','Optical comparison','No new homogenisation measurement','Negative crystals','Below −20 °C refers to comparisons. It is not a reading on this quartz.')
 add('Kottavattam','fi1',9,'§3.3, Figs. 10–12','Slab 16JT2','Contact and stained veinlets','Cavity with quartz, possible brine textures','Textural inference','No fluid inclusions studied on this slab. Neither a quantitative salinity nor a confirmed quarry code.')
 add('Kabbal','fi1',7,'§2, before §2.3','Quartz','Homogenisation','25–30 °C','Mostly secondary carbonic trails','Separate from earlier primary carbonic measurements and disrupted brines.')
 add('Kabbal','fi1',7,'Before §2.3, right column','Brine remnants','Saturation assumption','At least 55 wt% NaCl if saturated at 700 °C','Conditional estimate','Disruption prevents recovering the original salinity by microscopy.')
 def vein(label,method,reading,reason,ice=None):
  add('Chigargunta','fi4',3,'Fluid Inclusion Studies, Fig. 3 caption (body cites Fig. 2)','Auriferous veins · '+label,method,reading,'Three selected samples from Champion gneiss',reason,ice)
 vein('I','CO₂ melting','−59 to −56 °C, cluster −57 to −56.6 °C','Other gases possible. No mole fractions reported.')
 vein('I','CO₂ homogenisation to liquid','−22.1 to +18.1 °C','Clusters −20 to −10 °C and +5 to +10 °C.')
 vein('I','Raman','CO₂ with minor CH₄','Selected inclusions only.')
 vein('II','Last ice melting','−19.5 to −1.3 °C','Described as low salinity. Check the cold tail and salt system before using that label.',(-19.5,-1.3))
 vein('II','Last ice melting · cold cluster','−16 to −12 °C','Cluster edges only. No pairing to homogenisation bins.',(-16,-12))
 vein('II','Last ice melting · warm cluster','−6 to −2 °C','Cluster edges only. No pairing to homogenisation bins.',(-6,-2))
 vein('II','Liquid–vapour homogenisation','140 to 226 °C','Clusters 140–160 and 200–220 °C. Both trails and clusters occur.')
 for k,val in enumerate(['2.3 kbar at 362 °C','1.3 kbar at 243 °C','0.9 kbar at 185 °C'],1):
  vein('I + II','Isochore intersection '+str(k),val,'Inferred trapping conditions depend on synchronous entrapment. The numbering gives no time order.')
 save('fluids',rows)
def growth():
 lines=[
 ('Mannantala','osa',14,'Reaction i, Fig. 3, Table 1','Garnet, biotite and quartz','Orthopyroxene and feldspars','Reactant and product interpretation','A traverse compares places. The reaction is inferred with textures. Do not read distances as ages.'),
 ('Mannantala','osa',23,'Discussion of reaction iii','6.5 cc biotite loss','1.8 cc pyroxene predicted','Test of a biotite-only explanation','Observed 4.6 vol% orthopyroxene exceeds that yield. The authors also consider garnet breakdown.'),
 ('Ponmudi','fi1',7,'Fig. 8, 16JT4','Garnet','Orthopyroxene','Smaller enclosed remnants support replacement','Do not silently treat Fig. 9 as the same numbered sample.'),
 ('Ponmudi','fi1',8,'Fig. 9, 16JT6','Garnet','Orthopyroxene','Replacement with quartz and plagioclase','The inclusion discussion distinguishes hosts. Individual readings lack a numbered cavity.'),
 ('Ponmudi','fi1',8,'Fig. 9 caption and §3.2.1','Orthopyroxene and Fe–Ti oxide','Quartz-bearing microvein','Crosscutting','Timing of any individual inclusion relative to the cut is unresolved.'),
 ('Kottavattam','fi1',9,'Fig. 10, 16JT2','Foliated paragneiss','Charnockite','Fabric lost across contact','A cavity is visible. No inclusion chemistry on this slab.'),
 ('Kottavattom','tour',9,'Printed p. 122','Garnet–biotite gneiss','Charnockite pods and veins','Field association','No link to code 242 or to a particular slab.'),
 ('Nellikkala','tour',9,'Printed p. 122','Orthopyroxene','Cordierite rim','Rim on incipient charnockite grains','Separate from cordierite around pegmatitic garnet.'),
 ('Nellikkala','tour',9,'Printed p. 122','Garnet','Cordierite surround','Pegmatitic rocks','Spatial enclosure alone cannot date both populations.'),
 ('Manali','nasa77',2,'Printed p. 160','Folded banded charnockite and gneiss','Incipient charnockite','Crosscutting','A later generation can carry the earlier rock name.'),
 ('Chigargunta','fi4',3,'Fluid Inclusion Studies','Isolated type I and clusters','Type II also on intragranular trails','Primary and pseudosecondary interpretation','Both types occur in clusters. Do not turn two fluid classes into a fixed sequence.')]
 save('growth',[dict(key=str(i),locality=p,file=k+'.pdf',page=pg,locator=loc,first=a,second=b,evidence=e,limit=l)for i,(p,k,pg,loc,a,b,e,l)in enumerate(lines,1)])
def pdftext(path):
 import subprocess
 return subprocess.check_output(['pdftotext','-layout',path,'-'],stderr=subprocess.DEVNULL).decode('utf8').split('\f')
def oxygen():
 lines=pdftext(Path('pamir105/dis.pdf'))[182].splitlines()
 out=[]
 for phase,first,last in [('I',14,26),('II',28,33),('III productive',36,39),('III unproductive',41,46),('IV',48,54)]:
  subtotal=0
  for j in range(first,last+1):
   raw=lines[j-1];name,q,temp,water,n=clean(raw).replace('\uf02d','−').replace('\uf0b1','±').rsplit(' ',4)
   is_sum=j==last
   assert is_sum==(name=='Рудное поле')
   if not is_sum:subtotal+=int(n)
   note={31:'МТ-273 at Myutenbai. М-273 is a different label. No link made.',36:'М-231 corresponds to МТ-9 on p. 167. Rb–Sr age 230.2 ± 3.5 Ma for the vein.',41:'М 256 compared with М-256. Page 167 discusses a 256.1 ± 7.1 Ma age jointly with gold-bearing veinlets.'}.get(j,'')
   out.append(dict(key=str(j),phase=phase,location=name,quartz_permil=q,temp_C=temp,model_water_permil=water,n=n,subtotal=subtotal if is_sum else '',difference=int(n)-subtotal if is_sum else '',bulk={36:'9',41:'8'}.get(j,''),note=note,sha256=sha(raw.encode())))
 save('oxygen',out)
 print('Isotopes',len(out),[(t['phase'],t['difference'])for t in out if t['subtotal']])

extra=['path2.pdf','osa.pdf','nasa77.pdf','fi1.pdf','fi4.pdf','tour.pdf','dis.pdf']+['dm'+str(i)+'.pdf'for i in idx]+['tal'+str(i)+'.pdf'for i in [0,1,2,5,7,8]]
def sources():
 u=urls();out=[];pp=[]
 loc={'osa':[14,15,17,23,30,31,32,33,34,35,36,37],'fi1':[7,8,9,10],'nasa77':[1,2,3],'dis':[164,167,172,182,183],'fi4':[2,3,4],'tour':[8,9],'path2':[46],'sd0':[63,66],'sd2':[166,167],'siv':[63],'sal':[6,9,16],'sd3':[50,51],'sd4':[17,18,21,22,23],'chav4':[1,5,6,7]}
 for k in basefiles+extra:
  path=d/k
  if k=='dis.pdf':
   path=Path('pamir105/dis.pdf')
   u[k]=next(t['url']for t in table('Pamir-sources')if t['file']==path.as_posix())
  b=path.read_bytes()
  out.append(dict(file=path.as_posix(),url=u[k],bytes=len(b),sha256=sha(b),scope='Source snapshot'))
  if path.suffix=='.pdf':
   q=pdftext(path)
   for i in loc.get(path.stem,range(1,len(q))):
    text=clean(q[i-1])
    pp.append(dict(file=k,page=i,characters=len(text),sha256=sha(text.encode())))
 save('sources',out);save('pages',pp)
 print('Files',len(out),'pages',len(pp))

counts=dict(traverse=6,windows=54,contrasts=178,marks=5,stops=18,field=813,links=1435,lists=5873,map=4769,waters=2602,leases=5,growth=11,fluids=19,profiles=16,oxygen=36,fit=436,pages=773,sources=41)
def build(original=False):
 if original:
  z=calibrate()
  mosaic(*z)
  field(z[-1]);leases();lists();sources();oxygen()
 links();waters();contrasts();stops();traverse();windows();profiles();fluids();growth()
 if original:registration()
 t=mapped()
 assert len(t)==len({s['site']for s in t})==4497
 assert all(r['world']=='IN'and not r['hold'] and r['material']for r in t)
 assert {r['fid']:r['site']for r in read('leases')if r['fid']}==PLACE
 assert [r['key']for r in read('field')if not r['site']]==['KQF-612']
 assert sum(r['single_village']=='yes'and int(r['different'])>1 for r in read('contrasts'))==33
 assert [int(t['difference'])for t in read('oxygen')if t['subtotal']]==[2,-2,0,0,2]
 assert all(t['total']=='100.0'for t in read('traverse'))
 assert all(float(t['gap_m'])<35 and t['used']=='0'for t in read('marks'))
 assert {r['listed'] for r in read('links')if r['field']in ('KQF-89','KQF-92','KQF-38')}=={'D0-620','D0-621','D0-691','D0-692'}
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')},guide=guide)
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  if k in ('pages','sources','fit'):continue
  assert len({t['key']for t in rows})==n
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Ghat.json',b)
 print('India',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Ghat*')if p.suffix in ('.csv','.json')}==manifest['ghat_audits']
 from study_pack import verify_register
 verify_register(root,'Ghat')
 assert {k for k in rows if k.startswith(('KQM-','KQF-','GHM-'))}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]=='India'and r[4]==t['material'].split(', ')[0],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
