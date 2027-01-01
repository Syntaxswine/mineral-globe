"""Map the three named survey layers. Rebuild source decisions with --sources --write."""
from pathlib import Path
import json,csv,sys,io,hashlib,math,re
from collections import Counter
root=Path('../..')
d=Path('jetty29')
def sha(b):return hashlib.sha256(b).hexdigest()
def path(k):return root/f'Vugg-Jetty-{k}.csv'
def rows(k):
 with path(k).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def table(k,a):
 s=io.StringIO(newline='')
 w=csv.DictWriter(s,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 raw=s.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv and '--sources'in sys.argv:
  if not path(k).exists() or path(k).read_bytes()!=raw:path(k).write_bytes(raw)
 else:assert path(k).read_bytes()==raw,k
urls={
 "jo87.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/87/query?where=1%3D1&outFields=OBJECTID%2Cquarry_typ%2CShape__Area%2CShape__Length&orderByFields=OBJECTID&f=json",
 "jo86.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/86/query?where=1%3D1&outFields=OBJECTID%2Core_type%2CShape__Area%2CShape__Length&orderByFields=OBJECTID&f=json",
 "jo97.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/97/query?where=1%3D1&outFields=OBJECTID%2CNAME%2CArabicname&orderByFields=OBJECTID&f=json",
 "bs4.json": "https://services7.arcgis.com/7EbO0sDrpxYJfbeG/arcgis/rest/services/Rock_Quarries/FeatureServer/4/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "fj1.json": "https://services1.arcgis.com/O1Rm75XW8zZczaHP/arcgis/rest/services/MRD_WFL1/FeatureServer/1/query?where=1%3D1&outFields=FID%2Cid%2Clatitude%2Clongitude%2Cquarry_nam%2Clocation%2Cquarry_typ%2Cstatus%2Cdate_time_&orderByFields=FID&f=json",
 "jo85n.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/85/query?where=1%3D1&returnCountOnly=true&f=json",
 "jo85w.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/85/query?where=1%3D1&outFields=OBJECTID&orderByFields=OBJECTID&outSR=4326&f=json",
 "jo86n.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/86/query?where=1%3D1&returnCountOnly=true&f=json",
 "jo86w.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/86/query?where=1%3D1&outFields=OBJECTID&orderByFields=OBJECTID&outSR=4326&f=json",
 "jo87n.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/87/query?where=1%3D1&returnCountOnly=true&f=json",
 "jo87w.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/87/query?where=1%3D1&outFields=OBJECTID&orderByFields=OBJECTID&outSR=4326&f=json",
 "jo97n.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/97/query?where=1%3D1&returnCountOnly=true&f=json",
 "jo97w.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/97/query?where=1%3D1&outFields=OBJECTID&orderByFields=OBJECTID&outSR=4326&f=json",
 "bs4n.json": "https://services7.arcgis.com/7EbO0sDrpxYJfbeG/arcgis/rest/services/Rock_Quarries/FeatureServer/4/query?where=1%3D1&returnCountOnly=true&f=json",
 "bs4w.json": "https://services7.arcgis.com/7EbO0sDrpxYJfbeG/arcgis/rest/services/Rock_Quarries/FeatureServer/4/query?where=1%3D1&outFields=OBJECTID&orderByFields=OBJECTID&outSR=4326&f=json",
 "fj1n.json": "https://services1.arcgis.com/O1Rm75XW8zZczaHP/arcgis/rest/services/MRD_WFL1/FeatureServer/1/query?where=1%3D1&returnCountOnly=true&f=json",
 "fj1w.json": "https://services1.arcgis.com/O1Rm75XW8zZczaHP/arcgis/rest/services/MRD_WFL1/FeatureServer/1/query?where=1%3D1&outFields=FID&orderByFields=FID&outSR=4326&f=json",
 "jo85.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/85/query?where=1%3D1&outFields=OBJECTID%2Core_type%2CProvinces&orderByFields=OBJECTID&f=json",
 "glo-75_24.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N24_00_W075_00_DEM/Copernicus_DSM_COG_10_N24_00_W075_00_DEM.tif",
 "glo-75_23.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N23_00_W075_00_DEM/Copernicus_DSM_COG_10_N23_00_W075_00_DEM.tif",
 "glo177_-18.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S18_00_E177_00_DEM/Copernicus_DSM_COG_10_S18_00_E177_00_DEM.tif",
 "glo179_-17.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S17_00_E179_00_DEM/Copernicus_DSM_COG_10_S17_00_E179_00_DEM.tif",
 "glo178_-19.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S19_00_E178_00_DEM/Copernicus_DSM_COG_10_S19_00_E178_00_DEM.tif",
 "glo178_-18.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S18_00_E178_00_DEM/Copernicus_DSM_COG_10_S18_00_E178_00_DEM.tif",
 "glo178_-17.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S17_00_E178_00_DEM/Copernicus_DSM_COG_10_S17_00_E178_00_DEM.tif",
 "glo177_-19.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S19_00_E177_00_DEM/Copernicus_DSM_COG_10_S19_00_E177_00_DEM.tif",
 "glo177_-13.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S13_00_E177_00_DEM/Copernicus_DSM_COG_10_S13_00_E177_00_DEM.tif",
 "glo-180_-17.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S17_00_W180_00_DEM/Copernicus_DSM_COG_10_S17_00_W180_00_DEM.tif",
 "glo-179_-18.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S18_00_W179_00_DEM/Copernicus_DSM_COG_10_S18_00_W179_00_DEM.tif",
 "loc0.json": "https://www.arcgis.com/sharing/rest/content/items/17080a2c234543bd95abdc9a430f505c?f=json",
 "loc2.json": "https://www.arcgis.com/sharing/rest/content/items/ab108aeb93ca4737b40ad102348f50b9?f=json",
 "loc3.json": "https://www.arcgis.com/sharing/rest/content/items/0a61e958aa154f2da15aadad4f03adbf?f=json",
 "loclayers0.json": "https://services7.arcgis.com/NkrZE0oq3mYEhCdR/arcgis/rest/services/MEMR_Data_August2022/FeatureServer/layers?f=json",
 "loclayers2.json": "https://services7.arcgis.com/7EbO0sDrpxYJfbeG/arcgis/rest/services/Rock_Quarries/FeatureServer/layers?f=json",
 "loclayers3.json": "https://services1.arcgis.com/O1Rm75XW8zZczaHP/arcgis/rest/services/MRD_WFL1/FeatureServer/layers?f=json",
 "jo-dashboard.json": "https://www.arcgis.com/sharing/rest/content/items/22d32daf9f704dbf9e640a018f8c2386?f=json",
 "jo-view.json": "https://www.arcgis.com/sharing/rest/content/items/22d32daf9f704dbf9e640a018f8c2386/data?f=json",
 "dashboard1.json": "https://www.arcgis.com/sharing/rest/content/items/4cb56587db7c45e8a855c2a1a0d0f233/data?f=json",
 "jomap1.json": "https://www.arcgis.com/sharing/rest/content/items/500391efd4754d98b85524266206af47/data?f=json"
}
def register(put,links):
 for name,u in urls.items():links['jetty29/'+name]=u
 for r in rows('sites'):
  if not r['site']:continue
  k=r['key']
  put(k,k[:3],float(r['lon']),float(r['lat']),r['country'],r['area'],r['name'],r['status'],r['commodity'],'',r['method'],r['url'],r['raw'],
      file='jetty29/'+r['file'],locator=r['locator'],position=r['position'],dated=r['edition'])
translations={'ركام':'Aggregate','حجر البناء':'Building stone','كسر بازلت':'Crushed basalt','رمل صويلح':'Sweileh sand','رمل سيل':'Stream sand','فرشيات':'Bedding material','رخام':'Marble','رمل':'Sand',
 'الصلصال/الكاؤولين':'Clay / kaolin','الفوسفات':'Phosphate','الحجر الجيري النقي':'Pure limestone','الحجر الجيري':'Limestone','التف البركاني/البوزولانا':'Volcanic tuff / pozzolan','الجبص':'Gypsum','الرمل الزجاجي':'Glass sand','الترافرتين':'Travertine','تف بركاني':'Volcanic tuff'}
def build():
 import pyproj as pp,shapely as sh,numpy as np,rasterio
 from contextlib import ExitStack
 from pyproj.transformer import TransformerGroup
 def read(k):return json.loads((d/k).read_bytes())
 def pnt(r):return sh.Point(r['geometry']['x'],r['geometry']['y'])
 def poly(r):
  rings=r['geometry']['rings']
  assert all(z[0]==z[-1] for z in rings)
  out=sh.build_area(sh.union_all([sh.LineString(t) for t in rings]))
  assert out.is_valid and not out.is_empty
  return out
 def dms(t):
  ns=list(map(float,re.findall(r'\d+(?:\.\d+)?',t)))
  a,b,c=ns;assert b<60 and c<60 and t.strip()[-1]in 'SEW'
  return (a+b/60+c/3600)*(-1 if 'S'in t or 'W'in t else 1)
 def elev(st,ds,p):
  xx,yy=math.floor(p.x),math.floor(p.y)
  if (xx,yy)not in ds:ds[xx,yy]=st.enter_context(rasterio.open(d/f'glo{xx}_{yy}.tif'))
  f=ds[xx,yy];i,j=f.index(p.x,p.y)
  h=f.read(1,window=rasterio.windows.Window(j-1,i-1,3,3))
  assert h.shape==(3,3) and h.min()>=0
  return round(float(h[1,1]),2),int(np.count_nonzero(h))
 defs={}
 for i in [0,2,3]:
  t=read(f'loc{i}.json')
  for l in read(f'loclayers{i}.json')['layers']:defs[i,l['id']]=l
  assert t['url']in urls[f'loclayers{i}.json']
 assert read('jo-dashboard.json')['owner']==read('loc0.json')['owner']=='Memr_Admin'
 for parent,child in [('jo-view','dashboard1'),('dashboard1','jomap1'),('jomap1','loc0')]:
  assert urls[child+'.json'].split('/items/')[1][:32]in (d/(parent+'.json')).read_text(encoding='utf8')
 assert read('loc0.json')['url'].split('://')[1]+'/87'in (d/'jomap1.json').read_text(encoding='utf8')
 def paired(k,i,n,crs):
  a,b=read(k+'.json'),read(k+'w.json')
  key='FID'if i==3 else'OBJECTID'
  assert a['spatialReference']['latestWkid']==crs and b['spatialReference']['wkid']==4326
  assert not a.get('exceededTransferLimit')and not b.get('exceededTransferLimit')
  assert len(a['features'])==len(b['features'])==read(k+'n.json')['count']
  assert read(f'loc{i}.json')['url']+'/'+str(n)+'/query?'in urls[k+'.json']
  def indexed(x):return {t['attributes'][key]:t for t in x['features']}
  native,geo=indexed(a),indexed(b)
  assert len(native)==len(a['features'])and native.keys()==geo.keys()
  for j,r in native.items():
   assert bool(r.get('geometry'))==bool(geo[j].get('geometry'))
   yield j,r,geo[j]
 def byid(k,i,n,j):
  field='FID'if i==3 else'OBJECTID'
  loc=defs[i,n]['name']+' · '+field+' '+str(j)
  return dict(file=k+'.json',oid=j,locator=loc,url=read(f'loc{i}.json')['url']+'/'+str(n)+'/query?where='+field+'%3D'+str(j)+'&outFields='+urls[k+'.json'].split('outFields=')[1].split('&')[0]+'&outSR=4326&f=json')
 tr=TransformerGroup(28192,4326,always_xy=True).transformers
 exact,=[t for t in tr if 'Palestine 1923 to WGS 84 (1)'in t.description]
 alt,=[t for t in tr if 'Ballpark'in t.description]
 project=pp.Transformer.from_crs(4326,32637,always_xy=True).transform
 def transform(p,f):return sh.transform(p,f,interleaved=False)
 admin={r['attributes']['NAME']:poly(r)for j,r,w in paired('jo97',0,97,28192)}
 assert len(admin)==12
 sites=[];areas=[];outlines={};pairs=[]
 for layer,prefix in [(87,'JOQ'),(86,'JMR'),(85,'JEX')]:
  k='jo'+str(layer)
  for j,r,w in paired(k,0,layer,28192):
   g=poly(r);b=poly(w);a=r['attributes']
   assert 'Shape__Area'not in a or abs(g.area-a['Shape__Area'])<1
   primary=transform(g,exact.transform)
   mis=transform(primary,project).hausdorff_distance(transform(b,project))
   assert mis<.02
   # Use a point on surface of the source parcel. Check it against the published WGS84 shape after rounding.
   p=g.representative_point()
   assert g.contains(p)
   x,y=exact.transform(p.x,p.y)
   x,y=round(x,6),round(y,6)
   assert b.contains(sh.Point(x,y))and 34<x<40 and 29<y<34
   u,v=alt.transform(p.x,p.y)
   shift=math.dist(project(x,y),project(u,v))
   units=[name for name,z in admin.items()if z.contains(p)]
   assert len(units)==1
   attr=a.get('quarry_typ')or a.get('ore_type')or''
   commodity=translations.get(attr.strip().replace('/ ','/'),'')
   label=defs[0,layer]['name'];key=f'{prefix}-{j}'
   info=byid(k,0,layer,j)
   outlines[key]=g
   areas.append(dict(key=key,layer=label,raw=attr,commodity=commodity,governorate=units[0],reported=a.get('Provinces',''),area_m2=round(g.area,2),
    easting=round(p.x,3),northing=round(p.y,3),edge_m=round(g.boundary.distance(p),2),lon=x,lat=y,check_m=round(mis,4),offset_m=round(shift,2),**info))
   if layer!=87:continue
   assert commodity
   sites.append(dict(key=key,site=key,hold='',country='Jordan',area=units[0],name=f'{commodity} · quarry {j}',raw=attr,commodity=commodity,method='Quarry',
    status='Quarry polygon · activity unspecified',edition='MEMR · August 2022 layer',position='Interior of quarry polygon. Published WGS84 transformation reproduced outside its stated accuracy area. No surveyed face.',
    lon=x,lat=y,**info))
 table('areas',areas)
 for num,(k,a)in enumerate(outlines.items()):
  for l,b in list(outlines.items())[num+1:]:
   if not a.intersects(b):continue
   area=a.intersection(b).area
   assert not (k.startswith('JOQ-')and l.startswith('JOQ-')and area>0)
   pairs.append(dict(a=k,b=l,intersection_m2=round(area,3),a_pct=round(area/a.area*100,4),b_pct=round(area/b.area*100,4)))
 table('contacts',pairs)
 print('Jordan',len(areas),len(pairs),Counter((r['a'][:3],r['b'][:3])for r in pairs if r['intersection_m2']>0))
 checks=[];near=[];dist=pp.Geod(ellps='WGS84').inv
 with ExitStack()as st:
  ds={}
  for k,i,n,crs,prefix in [('bs4',2,4,32618,'BHQ'),('fj1',3,1,3857,'FQY')]:
   tx=pp.Transformer.from_crs(crs,4326,always_xy=True).transform
   pts={}
   for j,r,w in paired(k,i,n,crs):
    key=f'{prefix}-{j}';a=r['attributes']
    hold='';x=y=z=count=mx=my=gap=test=otherx=othery=''
    if r.get('geometry'):
     g=pnt(r);mx,my=g.x,g.y
     p=pnt(w);x,y=round(p.x,6),round(p.y,6)
     test=round(dist(*tx(mx,my),p.x,p.y)[2],4)
     assert test<.02
     z,count=elev(st,ds,p)
     assert z>0
     pts[key]=p
    else:hold='Geometry absent. No location assigned.'
    if i==2:
     assert a['ID']==j and a['TEXT_DESC']=='RockQuarries'
     country='Bahamas, The';area='San Salvador';name=a['NAME']
     raw=a['GEOFEATURE'];commodity=''
     if name.startswith('?'):hold='The survey questions this quarry label.'
     status='Historical quarry · abandoned or rarely used in survey account'
     edition='Robinson & Davis 1999 · '+a['SOURCE']
     pos='Published point. Grid fields differ by about 153 m. Geological setting only. No site-specific flooding inferred.'
     otherx=a['X_COORD'];othery=a['Y_COORD'];gap=round(math.dist((mx,my),(otherx,othery)),2)
     assert 152<gap<154
    else:
     assert a['date_time_'].startswith('2022/02/02')
     country='Fiji';area=a['location'].strip();name=a['quarry_nam'].strip();raw=a['quarry_typ']
     commodity={'River Gravel Extraction':'River gravel','Hard Rock':'Hard rock'}[raw]
     status=a['status']+' · source label only'
     if a['status']=='In Development':hold='In development. Extraction unconfirmed.'
     edition='MRD_WFL1 · common field date 2 February 2022'
     pos='Public quarry layer. Coordinate text checked. No licence or current activity verified.'
     otherx=a['longitude'];othery=a['latitude']
     if x:
      gap=round(dist(p.x,p.y,dms(otherx),dms(othery))[2],4)
      assert gap<5 and abs(x)>175 and -20<y<-11
     else:assert not str(otherx).strip()and not str(othery).strip()
    checks.append(dict(key=key,source_id=a.get('id',a.get('ID')),crs=crs,x=mx,y=my,listed_x=otherx,listed_y=othery,difference_m=gap,check_m=test,
     elevation_m=z,positive=count))
    sites.append(dict(key=key,site=''if hold else key,hold=hold,country=country,area=area,name=name,raw=raw,commodity=commodity,
      method='River gravel extraction'if raw=='River Gravel Extraction'else'Quarry',status=status,edition=edition,position=pos,lon=x,lat=y,**byid(k,i,n,j)))
   for j,(u,p) in enumerate(pts.items()):
    for v,q in list(pts.items())[j+1:]:
     sep=dist(p.x,p.y,q.x,q.y)[2]
     assert sep>0
     if sep<=500:near.append(dict(a=u,b=v,metres=round(sep,1)))
 table('checks',checks);table('near',near);table('sites',sites)
 print('Map',Counter((r['country'],bool(r['site']))for r in sites),len(near))
def pack():
 data={k:rows(k)for k in 'sites areas contacts checks grid near malta thermal fluids headings ratios means growth'.split()}
 data['urls']={r['file']:r['url']for r in rows('sources')}
 cells={}
 for r in rows('cells'):
  cells.setdefault(r['key'],[]).append([r[k]for k in ('cell','element','value','limit_cell','dl')])
 data['cells']=cells
 return data
def audit():
 data=pack()
 assert len(data['urls'])==54 and len(rows('pages'))==11
 for k in ('sites','areas','checks','grid','malta','thermal','fluids','ratios','means','growth'):
  assert len(set(r['key']for r in data[k]))==len(data[k])
 for r in rows('sources'):
  p=Path(r['local'])
  if '--sources'in sys.argv or p.exists():
   assert sha(p.read_bytes())==r['sha256']and p.stat().st_size==int(r['bytes']),p
 assert len(data['sites'])==214
 assert {r['key']for r in data['sites']if r['hold']}=={'BHQ-6','FQY-39','FQY-42','FQY-46','FQY-68'}
 assert Counter(r['key'][:3]for r in data['sites']if r['site'])==dict(JOQ=124,FQY=66,BHQ=19)
 for r in data['sites']:
  assert r['site']==(''if r['hold']else r['key'])
  assert bool(r['commodity'])==(r['key'][:3]!='BHQ')
 assert len(data['areas'])==297 and all(float(r['check_m'])<.006 for r in data['areas'])
 assert len(data['contacts'])==57 and Counter((r['a'][:3],r['b'][:3])for r in data['contacts']if float(r['intersection_m2']))=={('JMR','JMR'):28,('JMR','JEX'):4}
 assert len(data['grid'])==20 and all(float(r['clrk66'])<.0001 and 152<float(r['WGS84'])<154 for r in data['grid'])
 assert len(data['near'])==7 and len(data['checks'])==90
 assert [r['position']for r in data['malta']]==['outside','inside','inside']
 assert [float(r['boundary_m'])for r in data['malta']]==[154.1,27.81,32.8]
 assert len(data['growth'])==12 and all(any(p['url']==r['url']for p in rows('pages'))for r in data['growth'])
 thermal={t['key']:t for t in data['thermal']}
 assert len(thermal)==378 and Counter(r['kind']for r in thermal.values())=={'LV-type':319,'S1':27,'S2':1,'L':31}
 assert len(data['headings'])==8 and [r['header']for r in data['headings']if r['declared_groups']!=r['blocks']]==['4']
 assert Counter(t['link']for t in data['fluids'])=={'exact':130,'group conflict':10,'no ID match':1,'assemblage only':32}
 assert len({(t['deposit'],t['inclusion'])for t in data['fluids']})==173
 assert Counter(r['kind']for r in rows('cells'))=={'number':2499,'limit':2879,'na':1171}
 for t in data['fluids']:
  k=t['key'];mog=t['deposit']=='Mogutu'
  cells=data['cells'][k]
  assert len(set(c[0]for c in cells))==len(cells)==(24 if mog else 41)
  for c,name,v,dlcell,dl in cells:
   assert re.fullmatch('[A-Z]+'+t['row'],c)and bool(dlcell)==mog
   if mog:assert float(dl)>=0 and re.fullmatch('[A-Z]+'+t['row'],dlcell)
   assert v in ('NA','n.a.')or math.isfinite(float(v.lstrip('<')))
  if mog:
   assert t['thermal'].split()==[x for x,r in thermal.items()if r['group']==t['group']and r['kind']==t['kind']]
  else:
   ids=[x for x,r in thermal.items()if all(r[j]==t[j]for j in ('stage','host','inclusion'))]
   assert ids==t['thermal'].split()
   assert t['link']==('no ID match'if not ids else'exact'if thermal[ids[0]]['group']==t['group']else'group conflict')
 assert Counter(t['test']for t in data['means'])=={'agrees':478,'both unavailable':266}
 rr=data['ratios']
 assert len(rr)==360 and sum(bool(t['alternative'])for t in rr)==9
 assert Counter(t['sigma_test']for t in rr)=={'agrees':300,'n.a.':57,'differs':3}
 assert {t['cell']for t in rr if t['sigma_test']=='differs'}=={'O16','Q16','S16'}
 assert Counter(t['diagnostic_test']for t in rr)=={'agrees':284,'n.a.':55,'differs':21}
 assert sum(t['diagnostic_test']=='differs' and t['nonzero_test']=='agrees'for t in rr)==19
 runs={t['run']for t in rr};keys=[k for run in runs for k in run.split()]
 assert len(runs)==40 and len(keys)==len(set(keys))==132
 p=root/'Vugg-Jetty.json'
 if '--sources'in sys.argv and '--write'in sys.argv:p.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(p.read_bytes())==data
 print('Jetty verified · 209 mapped, 5 held, 173 inclusion analyses, 378 thermal rows and 1,104 comparisons')
def verify(data,records,manifest,original):
 audit()
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Jetty*')if p.suffix in ('.csv','.json')}==manifest['jetty_audits']
 assert {k for k in records if k.startswith(('JOQ-','FQY-','BHQ-','JMR-','JEX-'))}=={r['site']for r in rows('sites')if r['site']}
 for r in rows('sites'):
  if not r['site']:continue
  k=r['site'];m=records[k];v=data['regional'][k]
  assert m[:5]==[float(r['lon']),float(r['lat']),r['name'],r['country'],r['commodity']],(k,m[:5])
  assert v['source']==k[:3]and v['url']==r['url']and v['locator']==r['locator']
  assert (m[6],m[9])==(r['status'],r['area'])
 for code,n,inside in [('JO',142,142),('FJ',76,74),('BS',21,12)]:
  w,=[r for r in data['world']if r['code']==code]
  assert (w['public_records'],w['point_records'])==(n,inside)
if __name__=='__main__':
 if '--sources'in sys.argv:
  import jetty_studies as studies
  build();studies.field(d,table,urls,sha);studies.analysis(d,table)
 audit()
