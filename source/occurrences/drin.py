"""Albania · keep permits, old working areas, actual samples and the mineral map separate."""
import csv,io,json,hashlib,re,sys,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
import xml.etree.ElementTree as et
from html import unescape
root=Path('../..')
cache=Path('gulf35')
sha=lambda t:hashlib.sha256(t).hexdigest()
OUT='Vugg-Drin'
def raw(f):return (cache/f).read_bytes()
def data(f):return json.loads(raw(f))
def ref(k):
 with (root/('Vugg-'+k+'.csv')).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def rows(k):return ref('Drin-'+k)
def emit(ext,b):
 p=root/(OUT+ext)
 if '--write'in sys.argv:p.write_bytes(b)
 assert b==p.read_bytes(),p
def table(k,values):
 a=list(values);assert a
 f=io.StringIO(newline='')
 w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 emit('-'+k+'.csv',f.getvalue().encode('utf-8-sig'))
def norm(t):
 return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',t.lower()))
def merchandise(t):
 s=norm(t).removeprefix('gd')
 for rx,name in [
  ('hekur.*nikel|feni','Iron / nickel'),('hekur|fe$','Iron'),('baker|bakri|cu$','Copper'),('cuni','Copper / nickel'),
  ('krom','Chromium'),('qym','Coal'),('gelqer|gurgelq|guregelq','Limestone'),('krip','Rock salt'),('nikel','Nickel'),
  ('gips','Gypsum'),('alabaster','Alabaster'),('bitum|zhavorbit','Bitumen'),('argjil','Clay'),('dolomit','Dolomite'),
  ('ranor','Sandstone'),('kaolin','Kaolin'),('kuarc','Quartz'),('mermer','Marble'),('travertin','Travertine'),
  ('gabro','Gabbro'),('granite?','Granite'),('bazalt','Basalt'),('piroksenit','Pyroxenite'),('dunit','Dunite'),
  ('litium','Lithium'),('ar$','Gold'),('squfur','Sulfur'),('barit','Barite'),('boksit','Bauxite'),
  ('gravel','Gravel'),('olivinit','Olivinite'),('fluorit','Fluorite'),('fosfor','Phosphate'),('asbest','Asbestos'),
  ('magnezit','Magnesite'),('plumb','Lead'),('zink','Zinc'),('mangan','Manganese'),('naft','Petroleum'),('gaz','Gas')]:
  if re.match(rx,s):return name
 return 'Other'
def registry():
 import fitz
 doc=fitz.open(cache/'ak26.pdf')
 out=[]
 for page in doc:
  words=page.get_text('words')
  refs=[w for w in words if w[0]<65 and w[4].isdigit()]
  for i,w in enumerate(refs):
   ln=int(w[4]);assert ln==len(out)+1
   head=words.index(w)
   tail=words.index(refs[i+1])if i+1<len(refs)else len(words)
   line=words[head:tail]
   def field(x,z):return ' '.join(t[4]for t in line if x<=t[0]<z)
   def rect(x,z):
    sel=[a for a in line if x<=a[0]<z]
    if not sel:return ''
    return ' '.join(f'{f(a[i]for a in sel):.2f}'for i,f in enumerate((min,min,max,max)))
   # Preserve the permit facts and cell positions. Omit company and tax identifiers.
   out.append(dict(key=f'R{ln:03}',page=page.number+1,row=ln,permit=field(65,103),date=field(103,150),
    municipality=field(377,435),locality=field(435,608),material=field(608,685),km2=field(685,723),kind=field(723,840),
    id_box=rect(65,103),place_box=rect(435,608),material_box=rect(608,685)))
 assert len(out)==520
 table('register',out)
def kml(k):
 doc=et.fromstring(raw(k+'.kml'))
 features=doc.findall('.//{*}Placemark')
 def unpack(t):
  text=t.findtext('{*}description')
  pairs=re.findall(r'atr-name">([^<>]+)</span>:</strong> <span class="atr-value">([^<>]*)</span>',text)
  assert len(pairs)==text.count('atr-value')==len(dict(pairs))
  row={k:' '.join(unescape(v).split())for k,v in pairs}
  assert t.attrib['id'].endswith('.'+row['ogc_fid'])
  return row
 return sorted([(unpack(t),t)for t in features],key=lambda x:int(x[0]['ogc_fid']))
def coordinates(t):
 return [tuple(map(float,u.split(',')[:2]))for u in t.text.split()]
def feature(t):
 from shapely.geometry import Polygon,Point
 p=Point(coordinates(t.find('.//{*}Point/{*}coordinates'))[0])
 a=t.findall('.//{*}Polygon')
 if not a:return p,p
 assert len(a)==1
 rings=[coordinates(r)for r in a[0].findall('.//{*}coordinates')]
 assert all(r[0]==r[-1]for r in rings)
 return p,Polygon(rings[0],rings[1:])
names='asig.xml wms.xml meta0.xml meta1.xml meta2.xml meta6.xml meta7.xml old.kml oldhi.kml areas25.kml areas26.kml a26hi.kml deposit.kml risk347.kml risk726.kml ak26.html ak26.pdf nabgeo.json naba.json nab.json qfields.json alb2.json lbn2.json ALB.json LBN.json albcu.pdf isotopes.pdf'.split()
url=lambda f:(cache/(f+'.url')).read_text('utf8').strip()
def sources():
 import fitz
 sources=[];pages=[]
 for f in names:
  b=raw(f)
  sources.append(dict(file=f,url=url(f),bytes=len(b),sha256=sha(b)))
  if f.startswith('meta'):assert 'Nuk ka kufizime për përdorim publik.'in b.decode()
  if f.endswith('.pdf'):
   doc=fitz.open(cache/f)
   for p in doc:
    pages.append(dict(file=f,page=p.number+1,engine='PyMuPDF '+fitz.VersionBind,
     text_sha256=sha(' '.join(p.get_text().split()).encode()),gray144_sha256=sha(p.get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False).samples)))
 for a,b in [('old.kml','oldhi.kml'),('areas26.kml','a26hi.kml'),('nabgeo.json','naba.json')]:assert raw(a)==raw(b)
 assert 'Rregjistri-i-lejeve-minerare-07.07.2026.pdf'in raw('ak26.html').decode('utf8')
 table('sources',sources);table('pages',pages)

def world():
 import numpy as np,shapely as sh
 from shapely.geometry import shape,Point,Polygon
 from pyproj import Geod,Transformer
 g=Geod(ellps='WGS84')
 grid=Transformer.from_crs(2462,4326,always_xy=True)
 districts={cc:[(t['properties']['shapeName'],shape(t['geometry']))for t in data(cc+'.json')['features']]for cc in ('ALB','LBN')}
 def locate(p,cc):
  return ' / '.join(k for k,s in districts[cc]if s.covers(p))
 for vals in districts.values():sh.prepare([v for _,v in vals])
 spots=[];perm=[];rays=[];geo={};points={};legacy={};prior=[];risks=[];gridcheck=[]
 def label(key,group,fid,name,mat,file,point,f,cc='ALB',hold='',family=''):
  assert not f.is_empty and f.is_valid,key
  polygon=f.geom_type!='Point'
  if not polygon:pick=point;how='Source point'
  elif point is None:pick=f.representative_point();how='Interior label'
  elif point.within(f):pick=point;how='KML label'
  else:pick=f.representative_point();how='Replaced outside label'
  new=Point(round(pick.x,7),round(pick.y,7))
  if polygon:assert f.contains(new),key
  region=locate(pick,cc)
  if not region:hold=hold or 'District screen failed'
  area=round(abs(g.geometry_area_perimeter(sh.orient_polygons(f))[0]))if polygon else ''
  mark=dict(key=key,group=group,file=file,fid=fid,country=cc,name=name,material=mat,family=family or merchandise(mat),
   status='',district=region,lon=new.x,lat=new.y,choice=how,original_lon=point.x if point else '',original_lat=point.y if point else '',
   area_m2=area,hold=hold)
  if cc=='LBN':assert region in ('Nabatiye','Saida')
  if not hold:points[key]=new
  geo[key]=f;spots.append(mark)
  return mark
 def shapeid(f):return sha(sh.normalize(f).wkb)
 def permit(r,t,old):
  p,f=feature(t)
  assert f.is_valid
  keys=('inspireid gjendja emertimi datadokume siperfaqj mineral llojiiakti pasqyri emertimii'if old else
        'inspire_id gjendja emertimi_1 data_e_dok siperfaqja minerali lloji_i__1 pasqyrimi emertimi_i').split()
  ident,status,place,date,area,mat,kind,method,decision=[r.get(k,'')for k in keys]
  fid=r['ogc_fid'];key=('DRA-'if old else'DRP-')+fid
  number=re.sub('^AKBN_BM_(LM_)?L?','',ident)
  place=place.removeprefix('Objekti_')
  row=dict(key=key,fid=fid,inspire=ident,permit=number,document=decision,date=date,locality=place,km2=area,
    material=mat,kind=kind,method=method,status=status,geometry_sha256=shapeid(f))
  if old:prior.append(row);legacy[key]=f;return
  perm.append(row)
  mark=label(key,'Permits',fid,place,mat,'areas26.kml',p,f)
  mark['status']=status
  if norm(kind).startswith('kerkim'):mark['hold']='Exploration';points.pop(key,None)
  if not place:mark['name']=decision
  if status.lower()in('aktiv','aktive'):mark['status']='Active in map'
 for old,k in [(True,'areas25'),(False,'areas26')]:
  for r,t in kml(k):permit(r,t,old)
 events=[];changes=[]
 project=Transformer.from_crs(4326,6870,always_xy=True)
 for a in perm:
  links=[p for p in prior if a['permit']==p['permit']]
  for b in links:
   # KML editions can differ by fractions of a millimetre after transformation.
   u=sh.transform(geo[a['key']],project.transform,interleaved=False)
   v=sh.transform(legacy[b['key']],project.transform,interleaved=False)
   gap=u.hausdorff_distance(v)
   events.append(dict(grid_delta_m=round(gap,7),iou=round(u.intersection(v).area/u.union(v).area,8),key=a['key'],earlier=b['key'],permit=a['permit'],same_shape=int(a['geometry_sha256']==b['geometry_sha256']),
    same_material=int(norm(a['material'])==norm(b['material'])),before=b['status'],after=a['status'],same_status=int(norm(b['status'])==norm(a['status']))))
  same=[b for b in links if any(t['earlier']==b['key']and t['key']==a['key']and t['grid_delta_m']<.001 for t in events)]
  a['previous']=' '.join(t['key']for t in links);a['within_mm']=' '.join(t['key']for t in same)
  a['identical_now']=' '.join(t['key']for t in perm if t!=a and t['geometry_sha256']==a['geometry_sha256'])
  a['active']=int(a['status'].lower()in ('aktiv','aktive'))
  a['same_id']=sum(b['permit']==a['permit']for b in perm)
 for t in rows('register'):
  exact=[p for p in perm if p['permit']==t['permit']]
  family= re.match('[0-9]+',t['permit'])[0]
  candidates=exact or [p for p in perm if re.match('[0-9]+',p['permit'])[0]==family]
  for p in candidates or [None]:
   common=dict(key=t['key'],map=p['key']if p else '',match=('Exact'if exact else 'Stem only'if p else 'None'),candidates=len(candidates))
   changes.append(dict(**common,active=p['active']if p else '',same_place=int(norm(p['locality'])==norm(t['locality']))if p else '',
    same_material=int(norm(p['material'])==norm(t['material']))if p else '',same_date=int(list(map(int,re.findall('[0-9]+',p['date'])))==list(map(int,re.findall('[0-9]+',t['date']))))if p else '',
    same_area=int(float(p['km2'])==float(t['km2']))if p and p['km2'] else ''))
 table('previous',prior);table('permits',perm);table('editions',events);table('links',changes)
 for r,t in kml('old'):
  p,f=feature(t);fid=r['ogc_fid'];key='DRM-'+fid
  hold={'59':'Control zone','63':'Hazard zone'}.get(fid,'')
  name='Miniera Pretush ?' if fid=='9'else r['emri_minie']
  mat='Qymyr Guri' if fid=='9'else r['minerali']
  mark=label(key,'Old mines',fid,name,mat,'old.kml',p,f,hold=hold)
  mark['status']='Historical area'
  rays.append(dict(key=key,name=r['emri_minie'],mineral=r['minerali'],type=r.get('lloi_i_min',''),area=r.get('shape_area',''),note=
   'Name and material appear transposed. Compare DRM-57.'if fid=='9'else hold))
 table('history',rays)
 for k in ('risk347','risk726'):
  for r,t in kml(k):
   p,f=feature(t);key='VKM'+k[4:]+'-'+r['ogc_fid']
   risks.append(dict(key=key,file=k+'.kml',label=r['emer'],geometry_sha256=shapeid(f)))
   geo[key]=f
 table('zones',risks)
 for r,t in kml('deposit'):
  p,_=feature(t);fid=r['ogc_fid'];key='DRD-'+fid
  east,north=float(r['east']),float(r['nord'])
  x,y=grid.transform(east,north)
  gap=g.inv(p.x,p.y,x,y)[2]
  mark=label(key,'Deposits',fid,r['emrivendbu'],r['minerali'],'deposit.kml',p,p,hold='Grid conflict'if gap>.5 else '')
  mark['status']='Resource point'
  gridcheck.append(dict(key=key,east=r['east'],north=r['nord'],alt_lon=round(x,8),alt_lat=round(y,8),
   gap_m=round(gap,4),alternate_district=locate(Point(x,y),'ALB')))
 assert 'Albanian 1987 to WGS 84 (1)'in grid.get_last_used_operation().description
 table('grid',gridcheck)
 for r in data('nabgeo.json')['features']:
  v=r['properties'];f=shape(r['geometry']);fid=v['OBJECTID']
  assert v['SiteClassification'].startswith('Gravel quarry')
  mark=label('DRQ-'+str(fid),'Quarries',fid,v['QuarryName'],v['SiteClassification'],'nabgeo.json',None,f,'LBN')
  mark['status']='Quarry polygon'
 for t in rows('stations'):
  p=Point(float(t['lon']),float(t['lat']))
  mark=label(t['key'],'Field',t['key'][4:],t['name'],t['material'],t['file'],p,p,family=t['material'])
  mark['status']=t['context']
 table('sites',spots)
 print('map',Counter((t['group'],t['hold'])for t in spots))
 return geo,points,legacy

def matches(geo,points,legacy):
 import shapely as sh,numpy as np
 from pyproj import Geod,Transformer
 from shapely.geometry import shape,Point
 g=Geod(ellps='WGS84')
 sites={r['key']:r for r in rows('sites')}
 districts=data('LBN.json')['features']
 quarries=[]
 for t in data('nabgeo.json')['features']:
  v=t['properties'];key='DRQ-'+str(v['OBJECTID']);f=geo[key]
  # Preserve both competing district readings. Do not publish parcel numbers.
  for rec in districts:
   b=shape(rec['geometry'])
   if f.intersects(b):
    quarries.append(dict(key=key,source_district=v['KadaName'],source_class=v['SiteClassification'],
     district=rec['properties']['shapeName'],share=round(abs(g.geometry_area_perimeter(sh.orient_polygons(f.intersection(b)))[0])/abs(g.geometry_area_perimeter(sh.orient_polygons(f))[0]),5)))
 table('districts',quarries)
 # Use only the public countries and skip the three withheld inventories.
 candidates={}
 with (root/'Vugg-mines.csv').open(encoding='utf-8-sig',newline='')as fp:
  for v in csv.DictReader(fp):
   if v['country_as_published'] not in ('Albania','Lebanon') or v['source'] in ('BC','ON','NODD'):continue
   candidates[v['id']]=(v['name'],Point(float(v['longitude']),float(v['latitude'])))
 for v in ref('Cairn-names'):
  if v['code']in('AL','LB') and not v['hold']and not v['prior']:
   candidates[v['key']]=(v['name'],Point(float(v['lon']),float(v['lat'])))
 print('existing positions',len(candidates))
 for key,(name,p)in candidates.items():points[key]=p
 areas=[k for k in geo if geo[k].geom_type=='Polygon']
 parts=[]
 for k in areas:
  if k.startswith('DRQ-'):continue
  f=geo[k]
  parts.append(dict(key=k,wkt=sh.to_wkt(f,rounding_precision=-1),rings=len(f.interiors)+1))
 for key in legacy:parts.append(dict(key=key,wkt=sh.to_wkt(legacy[key],rounding_precision=-1),rings=len(legacy[key].interiors)+1))
 table('geometry',parts)
 # Project every vertex to the historic grid before testing the printed deposit coordinates.
 project=Transformer.from_crs(4326,2462,always_xy=True)
 def local(k):return sh.transform(geo[k],project.transform,interleaved=False)
 al=[k for k in areas if not k.startswith('DRQ-')]
 polys={k:local(k)for k in al};idx=sh.STRtree(list(polys.values()))
 minerals={t['key']:t for t in rows('grid')}
 def pxy(k,p):
  if k in minerals:return Point(float(minerals[k]['east']),float(minerals[k]['north']))
  return Point(*project.transform(p.x,p.y))
 inside=[];district_rows=[]
 for k,p in points.items():
  if k in areas:continue
  name=sites[k]['name']if k in sites else candidates[k][0]
  if p.x>30:
   for key in areas:
    if key.startswith('DRQ-')and geo[key].covers(p):
     inside.append(dict(key=key,point=k,name=name,relation='Inside',edge_m='',source_xy=''))
   continue
  pt=pxy(k,p)
  for i in idx.query(pt.buffer(1)):
   key=al[i];f=polys[key]
   gap=pt.distance(f.boundary)
   if f.contains(pt)or gap<=1:
    inside.append(dict(key=key,point=k,name=name,relation='Edge'if gap<=1 else'Inside',
      edge_m=round(gap,3),source_xy=int(geo[key].contains(p))))
 for k,m in [('DRF-KM','The study reports surface and waste sampling. No underground position supplied.'),
             ('DRF-KO','A vein in a dry stream. An interior location cannot identify a mine.'),
             ('DRD-113','Grid point exactly on the nominal diagonal to metre precision.'),('DRF-TH','Vein 6c. No transfer to the Kçira area.')]:
  ref_id='DRD-111'if k=='DRF-TH'else'DRD-113'
  pt=pxy(k,points[k]);f=polys['DRM-23']
  x,y=points[k].coords[0]
  edge=pt.distance(f.boundary)if k!='DRF-TH'else None
  district_rows.append(dict(key=k,deposit=ref_id,deposit_gap_m=round(g.inv(x,y,*points[ref_id].coords[0])[2],1),
   east=round(pt.x,2),north=round(pt.y,2),mine_edge_m=round(edge,3)if edge!=None else '',
   relation=('Edge'if edge<1 else'Inside'if f.contains(pt)else'Outside')if edge!=None else'Separate district',note=m))
 table('kcira',district_rows)
 table('point_links',sorted(inside,key=lambda r:(r['key'],r['point'])))
 # Include old areas, notional hazard areas and overlaps among permits. No hazard prediction.
 shared=[]
 for i,k in enumerate(al):
  f=polys[k]
  for j in sorted(idx.query(f)):
   if i>=j:continue
   other=al[j];h=polys[other]
   share=f.intersection(h).area
   if share>=1:
    shared.append(dict(first=k,second=other,area_m2=round(share,2),percent_first=round(100*share/f.area,4),percent_second=round(100*share/h.area,4)))
 table('overlap',shared)
 print('interiors',Counter(t['relation']for t in inside),'overlap',len(shared))
def yearbook():
 # Manual leads. Never repurpose the yearbook ID as a new coordinate.
 comparisons={
 'ALB0005':('DRP-455','AlbChrome, chromium and Bulqizë agree. The second facility shares those clues.'),
 'ALB0006':('DRP-455','The same permit also fits ALB0005. No distinction between the two.'),
 'ALB0007':('','Kukës county alone cannot select an opening.'),
 'ALB0008':('DRM-21','Përrenjas resembles the name, but the older area lists iron. The yearbook lists chromium.'),
 'ALB0009':('DRP-92 DRD-494','Operator and Paç 4 support the permit lead. Paç 4,5 has a large grid conflict.'),
 'ALB0010':('DRP-219 DRM-34','Beralb, Karma 2 and copper agree. The historic area names Karma 1.'),
 'ALB0011':('DRP-44 DRD-143','Beralb and copper agree. Compare Lak Rroshi and Lak Roshi.'),
 'ALB0012':('DRP-436 DRP-300 DRM-31 DRD-87','Beralb and Munellë suggest 643/3. Check the yearbook county and distinguish the other material at 1689.'),
 'ALB0023':('DRP-129 DRP-168 DRM-13','Gerold and iron-nickel support 1238. The other Skroskë permit names chromium.'),
 'ALB0043':('DRP-107 DRP-108 DRP-121','Three Antea leads. None supplies a unique Boka e Kuqe opening.'),
 'ALB0044':('DRP-2 DRP-40','Two Zallë polygons have the cement-company name. The yearbook groups quarries.')}
 grouped=defaultdict(list)
 for v in ref('Yearbook'):
  if v['country']in ('Albania','Lebanon'):grouped[v['facility']].append(v)
 assert set(comparisons)=={k for k in grouped if k.startswith('ALB')}
 for k,a in grouped.items():
  keys,why=comparisons.get(k,('','No unambiguous name link in the seven Nabatieh quarry polygons.'))
  yield dict(key=k,name=a[0]['name'],place=a[0]['place'],operator=a[0]['operator'],commodity=a[0]['commodity'],
   entries=' '.join(p['entry']for p in a),leads=keys,note=why)

def disagreements():
 import shapely as sh
 from pyproj import Transformer
 tr=Transformer.from_crs(4326,2462,always_xy=True)
 s={r['key']:r for r in rows('sites')}
 areas={t['key']:sh.transform(sh.from_wkt(t['wkt']),tr.transform,interleaved=False) for t in rows('geometry')
  if t['key']in s and not s[t['key']]['hold']}
 for t in rows('grid'):
  k=t['key'];r=s[k]
  if not r['hold']:continue
  a=sh.Point(tr.transform(float(r['original_lon']),float(r['original_lat'])))
  b=sh.Point(float(t['east']),float(t['north']))
  measures={}
  for tag,p in [('map',a),('grid',b)]:
   dist,key=min((p.distance(f),v)for v,f in areas.items())
   measures[tag+'_near']=key;measures[tag+'_gap_m']=round(dist,1)
   measures[tag+'_inside']=' '.join(v for v,f in areas.items()if f.contains(p))
  yield dict(key=k,map_e=round(a.x,2),map_n=round(a.y,2),different_district=int(t['alternate_district']!=r['district']),**measures)
def coverage():
 for r in ref('country-coverage'):
  if r['code'] not in ('AL','LB'):continue
  cc={'AL':'ALB','LB':'LBN'}[r['code']]
  t=[x for x in rows('sites')if x['country']==cc]
  counts=Counter(x['group']for x in t if not x['hold'])
  yield dict(code=r['code'],inventory=r['public_records'],no_commodity=r['no_commodity'],unplaced_yearbook=r['unplaced_ids'],
   old_areas=counts['Old mines'],permit_areas=counts['Permits'],quarry_areas=counts['Quarries'],resource_points=counts['Deposits'],
   field_sites=counts['Field'],held=sum(bool(v['hold'])for v in t))
def audit():
 keys='sites history permits previous editions register links zones overlap point_links districts grid conflicts kcira yearbook stations samples cells populations epma growth coverage'.split()
 d={k:rows(k)for k in keys}
 # Pure Python packaging is also usable without the original downloads or a GIS installation.
 d['urls']={t['file']:t['url']for t in rows('sources')}
 for r in rows('sources'):
  if '--sources'in sys.argv or (cache/r['file']).exists():assert sha(raw(r['file']))==r['sha256']
 s={t['key']:t for t in d['sites']}
 assert len(s)==len(d['sites'])==1573
 assert Counter(t['group']for t in s.values()if not t['hold'])=={'Old mines':63,'Quarries':7,'Field':10,'Deposits':861,'Permits':573}
 assert len(d['conflicts'])==50 and sum(int(t['different_district'])for t in d['conflicts'])==7
 assert len(d['grid'])==911 and max(float(t['gap_m'])for t in d['grid']if not s[t['key']]['hold'])<.5
 assert sum(t['choice']=='Replaced outside label'for t in s.values())==58
 assert len(d['history'])==65 and len(d['permits'])==580 and len(d['previous'])==577
 assert len(d['editions'])==584 and sum(float(t['grid_delta_m'])<.001 for t in d['editions'])==578
 assert len(d['overlap'])==743 and len(d['point_links'])==162
 assert [r['relation']for r in d['kcira']]==['Outside','Inside','Edge','Separate district']
 assert len(d['yearbook'])==16
 assert all(x in s for t in d['yearbook']for x in t['leads'].split())
 assert len({t['permit']for t in d['register']})==520
 assert Counter({t['key']:t['match']for t in d['links']}.values())=={'Exact':441,'Stem only':68,'None':11}
 assert sum(t['match']=='Exact' and all(t[k]=='1'for k in ('same_date','same_place','same_material','same_area','active','candidates'))for t in d['links'])==198
 assert len(d['samples'])==41 and len(d['cells'])==164
 assert sum(bool(t['d18Ow'])and bool(t['d2Hw'])for t in d['samples'])==26
 assert sum(bool(t['d13Cc'])and t['stage']!='Host'for t in d['samples'])==35
 assert d['samples'][0]['site']=='DRF-BO' and all(t['site']in s for t in d['samples'])
 assert len(d['growth'])==14 and len(rows('pages'))==62
 assert len(d['epma'])==108 and len(rows('assays'))==1620
 assert all(t['printed']==d['epma'][i//15][t['column']]and t['key']==d['epma'][i//15]['key']for i,t in enumerate(rows('assays')))
 assert sum(bool(t['co_ni'])for t in d['epma'])==25
 assert len(d['coverage'])==2
 paths={}
 for t in rows('geometry'):
  if t['key']not in s or s[t['key']]['hold']:continue
  assert t['wkt'].startswith('POLYGON ((')
  rings=[[list(map(float,p.split()))for p in ring.split(', ')]for ring in t['wkt'][10:-2].split('), (')]
  assert len(rings)==int(t['rings']) and all(r[0]==r[-1]for r in rings)
  paths[t['key']]=rings
 assert len(paths)==636
 d['paths']=paths
 emit('.json',(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf8'))
 print('Drin · 1,514 references, 59 held records, 520 July rows, 26 water pairs, 108 pyrite rows.')
def originals():
 import drin_study
 sources();registry();drin_study.originals(cache,table)
 matches(*world())
 table('conflicts',disagreements());table('yearbook',yearbook());table('coverage',coverage())
def verify(data,records,manifest,original):
 if original:originals()
 audit()
 assert manifest['drin_audits']=={f.name:sha(f.read_bytes())for f in root.glob('Vugg-Drin*')if f.suffix in ('.csv','.json')}
 assert not any(t['key']in records for t in rows('sites'))
 assert all(t['point']in records for t in rows('point_links')if not t['point'].startswith('DR'))
 for cc in rows('coverage'):
  v,=[x for x in data['world']if x['code']==cc['code']]
  assert int(v['public_records'])==int(cc['inventory']) and int(v['unplaced_ids'])==int(cc['unplaced_yearbook'])
if __name__=='__main__':
 if '--sources'in sys.argv:originals()
 audit()
