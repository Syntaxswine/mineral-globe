"""Cross-check 1997 survey positions against the 1998 North Pacific CD and BC evidence.
Run from source/occurrences. Use --sources to reopen the original archive.
"""
from pathlib import Path
from collections import defaultdict,Counter
import csv,io,json,sys,math,re
import far,disc
from disc import root,sha,dist
cache=Path('atlas36/creeks40')
def emit(s,b):
 p=root/('Vugg-Creeks'+s)
 if '--write'in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b,p
def table(name,items):
 a=list(items)
 out=io.StringIO(newline='')
 w=csv.DictWriter(out,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 emit('-'+name+'.csv',out.getvalue().encode('utf-8-sig'))
def read(k):return disc.ref('Creeks-'+k)
def packed(a):return (json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8')
def sources():
 import fitz
 files=['98.html','98db.html','98files.html','geodep.html','bcgaz.json','gaz.csv','wh.html','hx.html','tl.html','ky.html','ky2.html','ky3.html']
 for f in ['lodedep','placer']:
  files+=[f+'g.'+s for s in ['shp','shx','dbf']]+[f+'m.dbf',f+'m.dbt']
 pages={'b28':[1,5,32,33,47,53,54,70],'b33':[1,36,37,39,42,44,46,49],'hixon':[1,2],'b21':[1,22,24,25,27],
  'valdez':[151,152,153,154],'g32':[1,100,101],'baran':[1,2,5,10,11,15,16,17,19]}
 out=[];images=[]
 for k in files+[n+'.pdf' for n in pages]:
  f=(far.cache if k=='baran.pdf'else cache)/k
  b=f.read_bytes();url=Path(str(f)+'.url').read_text('utf8').strip()
  if k=='gaz.csv':
   z=json.loads((cache/'bcgaz.json').read_bytes())['result']
   assert z['license_title']=='Open Government Licence - British Columbia'and url in [v['url']for v in z['resources']]
  out.append(dict(file=k,url=url,bytes=len(b),sha256=sha(b)))
  if k.endswith('.pdf'):
   with fitz.open(f)as doc:
    for i in pages[f.stem]:
     images.append(dict(source=k,page=i,sha256_text=sha(doc[i-1].get_text().encode('utf8'))))
 table('sources',out);table('pages',images)
def memos(file):
 b=(cache/(file+'.dbf')).read_bytes();m=(cache/(file+'.dbt')).read_bytes()
 n=int.from_bytes(b[4:8],'little')
 assert int.from_bytes(m[20:22],'little')==512 and b[8:12]==b'a\x00\x13\x00'
 out={}
 for i in range(n):
  row=b[97+i*19:97+(i+1)*19]
  code=row[1:9].strip().decode()
  off=int(row[9:])*512
  assert row[0]==32 and code not in out and m[off:off+4]==b'\xff\xff\x08\x00'
  size=int.from_bytes(m[off+4:off+8],'little')
  content=m[off+8:off+size]
  parts=content.decode('cp1252').split('|')
  if code=='N10-06'and file=='lodedepm':
   assert parts[3]=='Mountain)'
   parts[2:4]=[' '.join(parts[2:4])]
  assert parts[1]in ('DEPOSIT NAME:','DISTRICT NAME:') and parts[5]=='MAJOR COMMODITIES:'
  out[code]=dict(memo_row=i+1,memo_name=parts[2],memo_major=parts[6],memo_minor=parts[8],byte=off+8,length=size-8,sha256=sha(content))
 return out
def extract():
 import pyogrio,shapely as sh
 rings=[]
 for layer,kind,n in [('lodedep','L',1079),('placer','P',215)]:
  m,ids,geom,cols=pyogrio.raw.read(cache/(layer+'g.shp'),return_fids=True,encoding='CP1252')
  mem=memos(layer+'m')
  a=[]
  assert list(ids)==list(range(n))
  for i,g,vals in zip(ids,sh.from_wkb(geom),zip(*cols)):
   r=dict(zip(m['fields'],vals))
   k=r['QUADNUMBER']
   assert k[:6]==r['MAP_ROW']+r['MAP_COL_']+'-'+r['NO_IN_SECT'] and g.is_valid
   row=dict(series=kind,number=k,feature=int(i)+1,name=r['DEPOSIT_NA'],model=r['DEPOSIT_TY'],commodity=r['COMMODITIE'],
    **mem[k])
   if kind=='L':
    assert g.geom_type=='Point'
    row.update(lon=g.x,lat=g.y,dbf_lon=r['LONGDD'],dbf_lat=r['LATDD'])
   else:
    assert g.geom_type=='Polygon' and not g.interiors and g.bounds[2]-g.bounds[0]<8
    points=[[round(x,6),round(y,6)]for x,y in g.exterior.coords]
    rings.append([k,int(i)+1,points])
    row.update(vertices=len(points),sha256_wkb=sha(bytes(geom[i])))
   a.append(row)
  assert {r['number']for r in a}==mem.keys()
  table(layer,a)
 emit('-rings.json',packed(rings))
def lodes():
 gis={t['number']:t for t in read('lodedep')}
 matches={v['entry']:v for v in disc.ref('NE-Asia')}
 ed=defaultdict(list)
 for v in far.read('editions'):ed[v['key']].append(matches[v['entry']])
 a=[]
 for t in far.read('survey'):
  if t['series']!='L':continue
  code=t['number']+('b' if t['name']in ('Tuguchak-2','Jualin')else '')
  r=gis.pop(code)
  assert t['name'].split()[0]==r['name'].split()[0]or code=='N10-06',(t['name'],r['name'])
  km=dist(t['lon'],t['lat'],r['lon'],r['lat'])
  dd=dist(r['lon'],r['lat'],r['dbf_lon'],r['dbf_lat'])
  a.append(dict(key=t['key'],number=code,feature=r['feature'],name=t['name'],lon97=t['lon'],lat97=t['lat'],
   lon98=r['lon'],lat98=r['lat'],km=km,dbf_km=dd,check='Review'if km>1 else 'Within 1 km'))
 assert not gis
 conflicts=[r for r in a if r['check']=='Review']
 assert {r['number']for r in conflicts}=={'R53-0'+str(i)for i in range(3,10)}
 chain=[]
 for v in conflicts:
  offsets=[(dist(v['lon98'],v['lat98'],t['lon97'],t['lat97']),t)for t in a]
  (gap,other),= [p for p in offsets if p[0]<.02]
  later,=ed[v['key']]
  assert later['name'].replace('Kyuchyus','Kyuchyuss')==v['name']or later['name']==v['name']
  chain.append(dict(**v,occupies=other['key'],other=other['name'],residual_km=gap,entry=later['entry'],
    name03=later['name'],line=later['line'],site=later['site'],source=later['source']))
 assert {v['occupies']for v in chain}=={r['key']for r in conflicts}
 table('positions',a);table('cycles',chain)
def metrics(area,x,y):
 # Spherical azimuthal equidistant, centered on each query. Sample every 0.02 degree or closer.
 import numpy as np,shapely as sh
 from pyproj import CRS,Transformer
 x,y=float(x),float(y)
 trans=Transformer.from_crs(4326,CRS.from_proj4(f"+proj=aeqd +lon_0={x} +lat_0={y} +R=6371008.8 +units=m"),always_xy=True)
 projected=sh.transform(sh.segmentize(area,.02),lambda xy:np.array(trans.transform(xy[:,0],xy[:,1])).T)
 return int(area.covers(sh.Point(x,y))),round(projected.boundary.distance(sh.Point(0,0))/1000,3)
def gazetteer():
 names={3:'Fraser River',5:'Tulameen River|Princeton|Similkameen River',13:'Ymir|Ymir Creek|Nelson|Slocan|Fortynine Creek',
  16:'Wild Horse River|Fort Steele|Bull River|Parsnip River',26:'Hixon Creek',27:'Barkerville',28:'Horsefly River|Quesnel Forks|Quesnel River'}
 b=(cache/'gaz.csv').read_bytes().splitlines()
 t=list(csv.DictReader([v.decode('utf8')for v in b]))
 out=[]
 for ordinal,labels in names.items():
  for label in labels.split('|'):
   (i,v),=[(i,v)for i,v in enumerate(t,2)if v['Official Name']==label and (label!='Hixon Creek'or v['Mapsheet']=='93G/7')and (label!='Bull River'or v['Feature Type']=='River')]
   assert v['Datum']=='WGS84'
   out.append(dict(key=f'FEP-{ordinal:04}',name=label,feature=v['Feature Type'],sheet=v['Mapsheet'],line=i,
     lon=v['LongDD'],lat=v['LatDD'],sha256=sha(b[i-1])))
 table('names',out)
def geometry(data):
 import numpy as np,shapely as sh
 shapes=json.loads((root/'Vugg-Creeks-rings.json').read_bytes())
 by=defaultdict(list)
 for r,(k,i,pts)in zip(read('placer'),shapes,strict=True):
  assert k==r['number'] and int(r['feature'])==i and len(pts)==int(r['vertices'])
  g=sh.Polygon(pts)
  assert g.is_valid and g.bounds[2]-g.bounds[0]<8
  by[k].append(g)
 assert len(shapes)==215 and len(by)==158
 areas={k:sh.union_all(l)for k,l in by.items()}
 # Count primary and additional point locations, then count distinct atlas IDs within each outline group.
 keys=[];coords=[];ids=[]
 def collect(row,j,x,y):
  if 41<y<75 and (x<-105 or x>118):
   keys.append(row[7]);coords.append((x,y));ids.append(j)
 for row in data['rows']:collect(row,1,*row[:2])
 counts=Counter()
 for i,x,y in data['extra']:
  counts[i]+=1
  collect(data['rows'][i],1+counts[i],x,y)
 pts=sh.STRtree(sh.points(coords))
 hits=[]
 tally={}
 for k,g in sorted(areas.items()):
  points=sorted(pts.query(g,predicate='covers'))
  for i in points:
   hits.append(dict(number=k,site=keys[i],location=ids[i],lon=coords[i][0],lat=coords[i][1]))
  tally[k]=len(points),len(set(keys[i]for i in points))
 table('inside',hits)
 out=[]
 russia={v['survey']:v for v in far.read('districts')}
 a=[v for v in far.read('survey')if v['series']=='P']
 entry={v['key']:v for v in a}
 screen={v['key']:v for v in far.read('screen')}
 for t in a:
  k=t['number'][:6];key=t['key']
  covers,km=metrics(areas[k],t['lon'],t['lat'])
  mas=russia.get(key)
  old,old_km=metrics(areas[k],mas['lon'],mas['lat'])if mas else ('','')
  other=' '.join(sorted(j for j,g in areas.items()if j!=k and g.covers(sh.Point(float(t['lon']),float(t['lat'])))))
  out.append(dict(key=key,number=k,name=t['name'],code=screen[key]['code'],polygons=len(by[k]),covers=covers,edge_km=km,
   inside_other=other,mas=mas['key']if mas else '',mas_inside=old,mas_edge_km=old_km,positions=tally[k][0],records=tally[k][1]))
 assert sum(v['covers']for v in out)==115 and sum(v['mas_inside']==1 for v in out)==11
 table('districts',out)
 controls=[]
 for v in read('names'):
  t=entry[v['key']]
  covers,km=metrics(areas[t['number']],v['lon'],v['lat'])
  controls.append(dict(**v,covers=covers,edge_km=km,to_point_km=dist(v['lon'],v['lat'],t['lon'],t['lat'])))
 table('controls',controls)

def parcel():
 from lxml import html
 def text(file,encoding):return far.norm(html.fromstring((cache/file).read_text(encoding)).text_content())
 a=text('ky.html','cp1251')
 b=text('ky2.html','utf8')
 def parse(s):
  assert 'Кючус'in s and '225,5'in s and '1909-р'in s
  return re.findall(r'(\d) (69)°(\d\d).(\d\d)" (13[45])°(\d\d).(\d\d)"',s.split('имеющий следующие координаты')[1])
 z=parse(a);assert z==parse(b)and len(z)==5
 num=lambda t:round(int(t[0])+int(t[1])/60+int(t[2])/3600,8)
 table('auction',[dict(vertex=v[0],north=' '.join(v[1:4]),east=' '.join(v[4:]),lat=num(v[1:4]),lon=num(v[4:]))for v in z])
def kyuchus():
 import shapely as sh
 a=sh.Polygon([(float(v['lon']),float(v['lat']))for v in read('auction')])
 v,=[v for v in read('cycles')if v['number']=='R53-06']
 out=[]
 for yr in ['97','98']:
  inside,d=metrics(a,v['lon'+yr],v['lat'+yr])
  out.append(dict(key=v['key'],edition='19'+yr,inside=inside,edge_km=d))
 assert [r['inside']for r in out]==[0,0]and 3.55<out[0]['edge_km']<3.60 and 73<out[1]['edge_km']<74
 table('lease',out)
def shafts():
 # Smith, 1970, fig. 1. Page rendered with pdftoppm at width 2,103, original aspect.
 # Interpolate the 147°29′ W and 63°10′ N marginal ticks. Scale from the 2,000 ft bar.
 import shapely as sh
 features=json.loads((root/'Vugg-Creeks-rings.json').read_bytes())
 g=sh.union_all([sh.Polygon(pts)for k,i,pts in features if k=='P06-02'])
 out=[]
 for i,(label,x,y) in enumerate([('Upper',1623,396),('Lower',1487,544)],1):
  refx=775+(781-775)*(y-275)/(2358-275)
  refy=1433+(1431-1433)*(x-135)/(1874-135)
  meters=2000*.3048/306
  lat=63+10/60+(refy-y)*meters/111195.08
  lon=-147-29/60+(x-refx)*meters/(111195.08*math.cos(math.radians(lat)))
  inside,edge=metrics(g,lon,lat)
  out.append(dict(key='TAM-'+str(i),shaft=label+' shaft',x=x,y=y,width=2103,metres_per_px=round(meters,4),
   lat=round(lat,5),lon=round(lon,5),inside=inside,edge_km=edge,pdf='valdez.pdf',page=152,printed='D147',figure=1))
 table('shafts',out)
def thermal():
 import fitz,numpy as np
 from PIL import Image
 with fitz.open(far.cache/'baran.pdf')as f:
  p=f[15]
  a=[]
  for i,y in enumerate([641,652,663],1):
   cells=[t[4]for t in sorted(p.get_text('words'))if abs(t[1]-y)<2]
   assert cells[:2]==['Bar-5','2/'+str(i)]
   a.append(dict(key='BAR-'+str(i),sample=' '.join(cells[:2]),analyses=cells[2],host='Quartz',hom_C=cells[3],
    eutectic_C=cells[4],ice_C=''.join(cells[5:-2]),NaCl_eq_wt_pct=cells[-2],calculated_MPa=cells[-1],source='baran.pdf',page=16,table=7,row=i,y_pt=y))
  table('fluids',a)
  ref,=[r[0]for r in p.get_images()if r[2:4]==(1244,617)]
  raw=f.extract_image(ref)['image']
  rgb=np.array(Image.open(io.BytesIO(raw)).convert('RGB'),dtype=int)
  R,G,B=rgb.transpose(2,0,1)
  red=(R>105)&(R-G>62)&(R-B>58)
  bins=[]
  for i in range(10):
   x=47+57*i
   y=np.flatnonzero(red[:526,x+4:x+52].sum(1)>15)
   top=int(y[0]) if len(y)else 529
   bins.append(dict(low_C=220+i*10,high_C=230+i*10,x_left=x,top_y=top,implied_count=round((529-top)/47.8),
    sha256_image=sha(raw),source='baran.pdf',page=16,figure='12a'))
  table('bins',bins)
def growth():
 table('growth',[dict(key='B'+str(i),source='baran.pdf',page=p,locator=loc,earlier=before,later=after,reading=reason)
  for i,(p,loc,before,after,reason)in enumerate([
  (5,'Central zone description','Gold–pyrite–quartz veins','Metasomatic rocks','Superposition in the Central zone. This observation cannot date an individual Northern zone inclusion.'),
  (5,'Pyrite replacement','Pyrite','Hematite','Partial replacement described for the early assemblage. The iron oxide in Fig. 8 need not all be hematite.'),
  (11,'Fig. 9c · Northern zone','Chalcopyrite','Covellite','Authors describe partial replacement in Bar-5-2.'),
  (11,'Fig. 9d · Northern zone','Chalcopyrite','Geerite','Another replacement in Bar-5-2. The order between covellite and geerite remains open.'),
  (19,'Discussion of late bismuth and tin','Gold–pyrite–quartz association','Gold–sulfosalt–quartz association','Author stage model. Section 4.5 on page 15 restricts the fluid observations to the latter.')],1)])
def hashes():return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Creeks*'))if p.suffix in ('.csv','.json')}
def build(data,original):
 if original:
  sources();extract();gazetteer();parcel();thermal()
 geometry(data);lodes();kyuchus();shafts();growth()
 d={k:read(k)for k in 'sources districts controls cycles auction lease shafts growth fluids bins'.split()}
 d['rings']=json.loads((root/'Vugg-Creeks-rings.json').read_bytes())
 d['gaps']=sorted({r['number']for r in d['districts']if r['records']=='0'})
 assert len(d['gaps'])==57
 assert len(read('inside'))==3764
 assert [r['implied_count']for r in d['bins']]==list('11234')+['10','8','1','0','1']
 assert [r['analyses']for r in d['fluids']]==['6','13','11']
 emit('.json',packed(d))
 print('North Pacific · 215 outlines, 1,079 lode comparisons, seven shifts, 3,764 core positions and 57 open districts')
def verify(data,records,manifest,original):
 build(data,original)
 assert hashes()==manifest['creeks_audits']
 assert all(v['site']in records for v in read('inside'))
if __name__=='__main__':build(disc.public_data(),'--sources'in sys.argv)
