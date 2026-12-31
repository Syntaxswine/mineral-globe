"""Quarry inventories, paired working records and inclusion tables. Rebuild from published extracts or check against the PDFs."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('sud110')
def read(k):return table('Sud-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Sud-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join((s or '').split())
def scr(s):return ''.join(s.split())
def fingerprint(row):return sha(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode())
from ghat import pdftext,distance
from rift import project,spatial

import zipfile
import numpy as np
import shapely as sh
from pyproj import Transformer

import sqlite3,subprocess
catalog='https://hub.geosciences-ir.it/catalogo_dati/dataset/database-of-italian-quarries-and-hydrogeological-parameters'
def dataset():
 z=zipfile.ZipFile(d/'cave.zip')
 assert z.namelist()==['Cave.gpkg']
 c=sqlite3.connect(':memory:')
 c.deserialize(z.read('Cave.gpkg'))
 c.row_factory=sqlite3.Row
 assert tuple(c.execute("select table_name,geometry_type_name,srs_id,z,m from gpkg_geometry_columns").fetchone())==('Cave-SiteObservationView','MULTIPOLYGON',4258,1,0)
 features=list(c.execute('SELECT * FROM "Cave-SiteObservationView" ORDER BY fid'))
 attrs=list(c.execute('SELECT * FROM "Cave-database" ORDER BY fid'))
 c.close()
 assert len(features)==len(attrs)==4043
 assert all(f['geom'][:8]==b'GP\0\x05\xa2\x10\0\0'for f in features)
 geometries=sh.force_2d(sh.from_wkb([f['geom'][56:] for f in features]))
 assert all(sh.is_valid(geometries)) and not any(sh.is_empty(geometries))
 return features,attrs,geometries
def italy():
 features,attrs,geo=dataset()
 planar=sh.transform(geo,Transformer.from_crs(4258,3035,always_xy=True).transform,interleaved=False)
 inv=Transformer.from_crs(3035,4258,always_xy=True)
 out=[];hyd=[];parts=[]
 for f,r,g,h in zip(features,attrs,geo,planar,strict=True):
  raw=f['gml_id'];i=int(raw.split('_')[1]);k='ITQ-'+str(i)
  assert raw==r['gml_id']==f['label']==f['identifier']=='Quarry_'+str(i) and f['fid']==r['fid']
  assert f['observedValue']==r['Hydrogeolo']and r['DEN_REG']==f['LocationString']
  assert f['observedProperty']=='Hydrogeological Complex'and f['source']=='UNITUS01'
  assert [r[a]for a in ['Slope_UOM','Runoff_UOM','Distance_1','Infiltra_1','Area_UOM','Water le_1']]==['%','mm/year','m','mm/year','Km2','m']
  assert abs(h.area/1e6/r['Area']-1)<.00002
  largest=max(range(len(h.geoms)),key=lambda j:h.geoms[j].area)
  for j,x in enumerate(h.geoms):
   p=x.representative_point()
   lon,lat=map(lambda t:round(t,6),inv.transform(p.x,p.y))
   if not g.geoms[j].contains(sh.Point(lon,lat)):
    assert j!=largest
    lon,lat=g.geoms[j].representative_point().coords[0]
   assert g.geoms[j].contains(sh.Point(lon,lat))
   parts.append(dict(key=k+'-'+str(j+1),group=k,part=j+1,area_m2=round(x.area,3),lon=lon,lat=lat,largest=int(j==largest)))
   if j==largest:point=(lon,lat)
  out.append(dict(key=k,gml=raw,name='Quarry '+str(i)+' · '+r['DEN_REG'],region=r['DEN_REG'],country='Italy',lon=point[0],lat=point[1],parts=len(h.geoms),largest=largest+1,area_km2=r['Area'],derived_m2=round(h.area,3),hold=''))
  hyd.append(dict(key=k,fid=f['fid'],gml=raw,water_m=r['Water leve'],distance_m=r['Distance f'],runoff_mm=r['Runoff'],infiltration_mm=r['Infiltrati'],slope_pct=r['Slope'],soil=r['Soil Textu'],complex=r['Hydrogeolo'],
   fields_sha256=fingerprint(dict(r)),feature_sha256=fingerprint({a:f[a]for a in f.keys()if a!='geom'}),geometry_sha256=sha(f['geom'])))
 municipalities(spatial(out),geo)
 save('quarries',out);save('water',hyd);save('parts',parts)
 print(len(parts),len(set((t['lon'],t['lat'])for t in out)),Counter(t['hold']for t in out))
 print([(t['key'],t['region'],t['lon'],t['lat'])for t in out if t['hold']][:15])
def mapped():return [t for t in read('quarries')if t['site']]
def register(put,links):
 u=urls()
 for k in ('it.json','cave.zip'):links['sud110/'+k]=u[k]
 for t in mapped():
  put(t['site'],'ITQ',float(t['lon']),float(t['lat']),'Italy',t['region'] if t['region']==t['istat_region'] else t['region']+' / '+t['istat_region'],t['name'],'Active in source','','','Quarry',catalog,'',
   position='Inside largest mapped polygon · atlas reference',file='sud110/cave.zip',locator='Cave.gpkg · '+t['gml']+' · no commodity field',dated='Università degli Studi della Tuscia · DEB · GeoPackage 2025')

def municipalities(sites,geo):
 import istat,pyogrio
 p=Path('shore35/Limiti.zip')
 assert sha(p.read_bytes())==istat.HASH
 m,_,wb,v=pyogrio.raw.read('/vsizip/'+p.resolve().as_posix()+'/'+istat.FILE,columns=['COD_REG','PRO_COM_T','COMUNE'],encoding='UTF-8')
 assert m['crs']=='EPSG:32632'
 f=dict(zip(m['fields'],v));regions=['Piemonte',"Valle d'Aosta",'Lombardia','Trentino-Alto Adige','Veneto','Friuli Venezia Giulia','Liguria','Emilia-Romagna','Toscana','Umbria','Marche','Lazio','Abruzzo','Molise','Campania','Puglia','Basilicata','Calabria','Sicilia','Sardegna']
 polys=sh.from_wkb(wb)
 tree=sh.STRtree(polys)
 trans=Transformer.from_crs(4258,32632,always_xy=True)
 out=[]
 for t,g in zip(sites,geo,strict=True):
  pt=sh.Point(*trans.transform(t['lon'],t['lat']))
  inside=tree.query(pt,predicate='within')
  t.update(screen=t['hold']or'Italy',municipality='',comune='',edge_m='',istat_region='')
  if len(inside)==1:
   j=inside[0]
   t.update(municipality=f['PRO_COM_T'][j],comune=f['COMUNE'][j],edge_m=round(pt.distance(polys[j].boundary),1),istat_region=regions[int(f['COD_REG'][j])-1])
   footprint=sh.transform(g,trans.transform,interleaved=False)
   pieces=[]
   for a in sorted(tree.query(footprint,predicate='intersects')):
    area=footprint.intersection(polys[a]).area
    if area>0:
     region=regions[int(f['COD_REG'][a])-1]
     pieces.append(dict(key=t['key']+'-'+f['PRO_COM_T'][a],quarry=t['key'],region=region,code=f['PRO_COM_T'][a],name=f['COMUNE'][a],pct=round(area*100/footprint.area,7),area_m2=round(area,4)))
   out.extend(pieces)
   if t['region'] in {p['region']for p in pieces}:
    t['hold']='';t['site']=t['key']
   else:t['hold']='Source region and polygon disagree';t['site']=''
  else:t['hold']='Municipality unresolved';t['site']=''
 save('municipal',out)
 return sites

from lxml import html
from pyproj import Geod
def page(s):
 h=html.fromstring((d/(s+'.html')).read_bytes())
 return clean(' '.join(h.xpath("//body//text()[not(ancestor::script) and not(ancestor::style)]")))
def hazard(s):
 p=page('a'+s)
 t=p.split('UTM Zone Easting Northing ')[1]
 return re.findall(r'(.+?) 17 (\d{6}) (\d{7})',t)

# Transect controls manually read as PDF pixel coordinates, pdftoppm -scale-to 6784
controls={'W':[(127,168,-38,53),(3987,150,-7,53),(124,5806,-38,22),(3904,5792,-8,22)],'E':[(171,191,-8,53),(3979,172,23,53),(181,5770,-8,22),(4028,5757,23,22)]}
anchors={'W':[(3863,152,-8,53)],'E':[(295,191,-7,53),(307,5770,-7,22)]}
symbols=[('c','W',42,3507,4639),('c','W',42,3457,4715),('c','W',42,3528,4786),('g','W',47,3183,4807),('b','E',31,1353,3694),('f','E',45,1089,4037),('f','E',45,1200,3907)]

names={'b':('8743','Blezard','MDI gives a converted location. The 1899 description on p. 98 concerns the Great Lakes Copper property in Blezard township. Do not equate it with this mine.'),
 'c':('10383','Creighton','The Snider card also places shafts 5, 11 and 9 in Creighton township. Three map symbols share number 42. The name is also used for the Stobie Falls property.'),
 'g':('11353','Gertrude','The MDI locator identifies an open pit. The western shaft references lie closer to the historical map symbol. A single coordinate cannot represent all of these features.'),
 'f':('11253','Frood','The card combines Frood and Stobie. MED also has a Frood–Stobie record 8182 and a Stobie record 23492. Do not count these as independent deposits.')}
am={'05268':('g','A5284','Compares the pit with western workings. Multiple features share a coordinate.'),
 '05264':('b','A5280','Three shaft rows. One identification is tentative.'),
 '00594':('c','A3161','Test pits. The record corrects the earlier grid entry. Do not identify with the operating nickel mine from its name.'),
 '05267':('c','A5283','Separate gold record. Keep distinct from the nickel mine.'),
 '04944':('f','A4973','Junior Frood · a trench record, not evidence for the main Frood shaft.'),
 '05605':('f','','Stobie Mine · the description refers to two operations and the feature list includes the Stobie pit.')}
grid_to_deg=Transformer.from_crs(26917,4269,always_xy=True)
deg_to_grid=Transformer.from_crs(4269,26917,always_xy=True)
def gap(s,t):return round(math.hypot(float(s['east'])-float(t['east']),float(s['north'])-float(t['north'])),1)
def point(x,y):
 lon,lat=grid_to_deg.transform(x,y)
 return dict(east=x,north=y,lon=round(lon,7),lat=round(lat,7))
def ontario():
 ref=[];features=[];reg=[];pairs=[]
 center=dict(zip(['east','north'],deg_to_grid.transform(-80.966666666667,46.5)))
 for k,(code,name,note)in names.items():
  t=page(k);n=re.search(r'MDI41I\w{9,10}',t)
  ident=re.search(r'MDI41I\d{2}[NS][EW]\d{5}',t).group(0)
  assert ident in urls()[k+'.html']
  x,y=map(float,re.search(r'UTM Zone: 17 Easting: ([0-9.]+) Northing: ([0-9.]+) UTM Datum: NAD83',t).groups())
  v=point(x,y)
  area=t.split('Township or Area: ')[1].split(' Latitude')[0]
  minerals=re.findall(r'(\d+) ([A-Za-z]+) Economic (Ore|Gangue)',t.split('Mineralization and Alteration Rank')[1].split('Mineral Record Details')[0])
  assert len(minerals)=={'b':4,'g':3,'f':16,'c':3}[k]
  p=next(i for i,a,b in minerals if a=='Pyrrhotite')
  n=next((i for i,a,b in minerals if a=='Pentlandite'),'')
  ref.append(dict(key=k,name=name,code=code,record=ident,area=area,modified=t.split('Date Last Modified ')[1].split()[0],**v,
    distance=gap(v,center),pentlandite=n,pyrrhotite=p,total=len(minerals),note=note))
  for pair in next(r['pairs']for r in table('Pine-pools')if r['key']=='L14-75143').split('|'):
   a,b=pair.split(' + ')
   if k=='b':pairs.append(dict(key=str(len(pairs)+1),pair=pair,first=a,second=b,found=''))
   if {a,b}<={s.lower()for i,s,j in minerals}:next(t for t in pairs if t['pair']==pair)['found']+=k
 for key,(k,site,note)in am.items():
  v=page('a'+key);name=v.split('Official Name: ')[1].split(' Site Classification')[0]
  x,y=map(int,re.search(r'UTM Zone: 17 \| Easting: (\d+) \| Northing: (\d+)',v).groups())
  t=point(x,y)
  lon,lat=map(float,re.search(r'Longitude \(dd\): (-[\d.]+) \| Latitude \(dd\): ([\d.]+)',v).groups())
  assert Geod(ellps='GRS80').inv(lon,lat,t['lon'],t['lat'])[2]<2
  if site:
   source=next(r for r in table('OAM-records')if r['site']=='OAM-'+site)
   assert source['number']==key and float(source['longitude'])==lon and float(source['latitude'])==lat
  ls=hazard(key)
  base=next(t for t in ref if t['key']==k)
  reg.append(dict(key=key,mine=k,name=name,site='OAM-'+site if site else '',count=len(ls),distance=gap(t,base),note=note,
   modified=v.split('Date Record Last Modified: ')[1].split()[0]))
  for j,(s,x,y)in enumerate(ls,1):
   kind=next((b for a,b in [('Adit','Adit'),('Exploration Shaft','Exploration shaft'),('Head Frame','Headframe'),('Open Pit','Open pit'),('Shaft','Shaft'),('Smelter','Smelter'),('Stope','Stope'),('Waste Rock','Waste rock'),('Raise','Raise'),('Roastng','Roasting yard'),('Test Pit','Test pit'),('Trench','Trench'),('Miscellaneous','Other structure')]if s.strip().startswith(a)),'Unspecified')
   if 'Gertrude West No.'in s:kind+=' · Gertrude West '+s.split('Gertrude West No.')[1][0]
   q=point(int(x),int(y))
   features.append(dict(key=f'{key}-{j}',record=key,mine=k,row=j,kind=kind,**q,mdi_m=gap(q,base),sha256=sha(clean(s).encode())))
 save('names',ref);save('register',reg);save('features',features)
 assert not any(t['found']for t in pairs)
 print(len(features),[(t['name'],t['distance'])for t in ref])
def survey():
 ref={t['key']:t for t in read('names')}
 a=read('features')
 labels=[];rows=[];offsets=[]
 fits={}
 for half,c in controls.items():
  X=np.array([[x,y,1]for x,y,u,v in c])
  Y=np.array([deg_to_grid.transform(-81+u/60,46+v/60)for x,y,u,v in c])
  m=np.linalg.lstsq(X,Y,rcond=None)[0]
  fits[half]=m
  for j,(x,y,u,v)in enumerate(c+anchors[half],1):
   e,n=deg_to_grid.transform(-81+u/60,46+v/60)
   labels.append(dict(key=half+str(j),sheet=half,pixel_x=x,pixel_y=y,lon=round(-81+u/60,8),lat=round(46+v/60,8),role='Fit' if j<=4 else 'Held out',
    residual_m=round(np.linalg.norm([x,y,1]@m-[e,n]),2)))
 for i,(k,h,n,x,y)in enumerate(symbols,1):
  e,w=[x,y,1]@fits[h]
  q=point(round(e,2),round(w,2))
  key=h+str(n)+'-'+str(i)
  near=sorted([(gap(t,q),t['key']) for t in a if t['mine']==k and t['record']not in ['04944','05267']])
  for dist,ident in near:offsets.append(dict(key=key+'-'+ident,symbol=key,feature=ident,gap_m=dist))
  rows.append(dict(key=key,mine=k,property=n,sheet=h,pixel_x=x,pixel_y=y,**q,mdi_m=gap(ref[k],q),nearest=near[0][1],gap_m=near[0][0]))
 save('grid',labels);save('symbols',rows);save('distances',offsets)
 print([(t['key'],t['mdi_m'],t['nearest'],t['gap_m'])for t in rows])

def binghi_points():
 q={r['key']:r for r in table('Pine-survey')}
 raw=next(t for t in table('NSW')if t['site']=='NSW-162139')
 assert raw['occ_row']=='13253' and raw['mine_row']=='3656' and raw['occ_name']==raw['mine_name']=='Empress shaft'
 assert raw['mine_source']=='field checked' and raw['occ_accuracy']=='50 metres'
 pts=dict(empress=dict(lon=raw['longitude'],lat=raw['latitude']),burtons=q['162116'],pine=q['162141'])
 g=Geod(ellps='WGS84')
 for name,code in [('empress','242947'),('burtons','242920'),('pine','18813')]:
  r=next(t for t in table('Overprint-records')if t['candidate']=='L45' and t['code']==code)
  t=pts[name];delta=g.inv(float(t['lon']),float(t['lat']),float(r['longitude']),float(r['latitude']))[2]
  assert round(delta,1)==dict(empress=11.6,burtons=15.5,pine=720.1)[name]
  print(name,code,round(delta,1),'m')
 return pts
def trials():
 cases=[t for t in table('Overprint-cases')if t['tag']in ('L14','L15')]
 lists=[t for t in table('Overprint-records')if t['candidate']in ('L14','L15')]
 args=dict(survey=binghi_points(),cases=cases,lists=lists,labels=read('names'),symbols=read('symbols'),
  screen=dict(cases=table('Overprint-cases'),lists=table('Overprint-records'),edges=table('Overprint-original')))
 raw=subprocess.check_output(['node','sud_fit.cjs'],input=json.dumps(args).encode())
 run=json.loads(raw)
 assert [t[2]for t in run['moves']]==['band']*6+['gap']
 assert [t[-2:]for t in run['moves']]==[[5.682,7.345],[6.486,7.345],[5.648,7.342],[5.656,7.343],[7.13,7.342],[6.479,7.342],[8.742,7.338]]
 print('NSW L45',run['moves'])
 save('fits',run['rows']);save('paths',run['path']);save('stress',run['stress'])
 print(len(run['rows']),len(run['path']),Counter(t['result']for t in run['rows']))
 a=next(t for t in lists if t['code']=='10383')
 b=next(t for t in lists if t['code']=='11253')
 A=set(a['strict_mapped_list'].split('|'));B=set(b['strict_mapped_list'].split('|'))
 pairs=[]
 for k,p in enumerate(next(t['pairs']for t in table('Pine-pools')if t['key']=='L14-75143').split('|'),1):
  s=set(p.split(' + '));x=s&A;y=s&B
  assert len(x)==len(y)==1 and x!=y
  pairs.append(dict(key=k,creighton=x.pop(),frood=y.pop()))
 save('pairs',pairs)

def sketch(a,b=None,pt=None):
 # North-up in UTM, one scale in both directions. Full precision for every test.
 x,y,u,v=sh.total_bounds([g for g in (a,b,pt) if g is not None])
 scale=min(306/(u-x),177/(v-y))
 def xy(lon,lat):return str(round(170+(lon-(x+u)/2)*scale))+','+str(round(100-(lat-(y+v)/2)*scale))
 def path(g):
  if g is None:return ''
  return ''.join('M'+' '.join(xy(*p) for p in ring.coords[:-1])+'Z'
   for part in sh.get_parts(g.simplify(.55/scale)) for ring in (part.exterior,*part.interiors))
 return dict(shape=path(a),other=path(b),dot=xy(pt.x,pt.y)if pt is not None else'',m100=round(100/scale,2))
def overlap():
 import lombardy
 _,_,g=dataset()
 fwd=Transformer.from_crs(4258,32632,always_xy=True)
 v=sh.transform(g,fwd.transform,interleaved=False)
 tree=sh.STRtree(v)
 quarry=read('quarries');flags=[];matches=[];tuscany=[];lakes=[];diagrams=[]
 def pair(a,b):
  ab=a.intersection(b).area
  return dict(area_m2=round(ab,3),national_pct=round(100*ab/a.area,5),other_pct=round(100*ab/b.area,5),iou=round(ab/(a.area+b.area-ab),6))
 def key(i):return quarry[i]['key']
 def pt(i):return sh.Point(*fwd.transform(float(quarry[i]['lon']),float(quarry[i]['lat'])))
 for i,a in enumerate(v):
  diagrams.append(dict(key=key(i),**sketch(a,pt=pt(i))))
  for j in sorted(tree.query(a,predicate='intersects')):
   if j<=i:continue
   p=pair(a,v[j])
   if p['area_m2']>0:
    flags.append(dict(key=key(i)+'-'+key(j),left=key(i),right=key(j),shared=int(pt(i).equals(pt(j))),**p,**sketch(a,v[j])))
 for t in table('Pine-tuscany'):
  p=sh.Point(*fwd.transform(float(t['lon']),float(t['lat'])))
  for i in sorted(tree.query(p,predicate='within')):
   tuscany.append(dict(key=key(i)+'-'+t['key'],quarry=key(i),symbol=t['key'],code=t['code'],status=t['status'],m=round(p.distance(v[i].boundary),2),site=t['site'],**sketch(v[i],pt=p)))
 features=lombardy.geometries()
 for oid,(r,b,code) in sorted(features.items()):
  if r['layer'] not in (0,1,5,7):continue
  for i in sorted(tree.query(b,predicate='intersects')):
   p=pair(v[i],b)
   if p['area_m2']<=0:continue
   obj=dict(key=key(i)+'-'+str(oid),quarry=key(i),cava=r['cava'],oid=oid,layer=r['layer'],topic=code,material=r['raw_material'],status=r['status'],**p,**sketch(v[i],b))
   if r['layer']in (5,7):lakes.append(obj)
   else:matches.append(obj)
 # Keep misses in the denominator, distinguishing regional themes and register editions.
 checked=[]
 for oid,(r,b,c)in sorted(features.items()):
  if r['layer']not in (5,7):continue
  seen=[t for t in lakes if t['oid']==oid]
  checked.append(dict(key=oid,cava=r['cava'],layer=r['layer'],topic=c,n=len(seen),quarries='|'.join(t['quarry']for t in seen),area_m2=round(b.area,3),url=r['url']))
 save('themes',checked);save('plans',diagrams);save('overlaps',flags);save('contacts',matches);save('lakes',lakes);save('tuscany',tuscany)
 print('Intersection',len(flags),len(matches),len(tuscany),len(lakes),len(checked))
 print('Same location',[(t['key'],t['iou'])for t in flags if t['shared']])
 print('Water',Counter((t['topic'],t['n']>0)for t in checked))
 print('Areas',len({t['quarry']for t in matches}),sum(t['iou']>=.5 for t in matches))
doi='https://doi.org/10.2113/gsecongeo.103.5.1005'
def chemistry(original):
 rows=[];cells=[]
 title=['Vapour loss','Halite dissolution','SX1 dissolution','SX2 dissolution','Total homogenization','Eutectic','Ice melting','Salinity']
 printed=['Th (L-V)L','Th (L-H)L','Th (L-SX1)L','Th (L-SX2)L','Th (total)','T eut','Tm (ice)','Salinity']
 settings=['Massive sulfide veins','Silicate–quartz–sulfide veins']
 records=[
  ('M1',0,'IA','Primary','134/105/165/8 298/290/310/5 454/441/470/5 138/120/185/5 454/441/470/5 . . .'),
  ('M2',0,'II','Secondary','185/128/225/6 . . . 185/128/225/6 . . .'),
  ('Q1',1,'IA','Primary','196/124/391/22 313/223/363/22 460/415/492/22 158/81/430/8 460/415/492/22 . . 39/33/44/22'),
  ('QB',1,'IB','Primary and early secondary','171/73/260/46 291/143/371/46 . 103/70/165/15 291/151/371/46 61/-75/-50/7 47/-62/-42/7 38/29/44/46'),
  ('Q2',1,'II','Secondary','133/105/157/11 . . . 133/105/157/11 51/-54/-50/9 -16/-30/-19/9 21/17/25/9')]
 if original:lines=pdftext(d/'cu.pdf')[16].splitlines()
 notes={'M1':'Total follows the last solid to dissolve. Only five measurements there versus eight for vapour loss.',
  'M2':'Keep the massive-vein row separate. The type II prose on p. 1021 only gives 105–157 °C.',
  'Q1':'Total tracks SX1. Halite gives approximate NaCl equivalent. Other ions, daughter phases and vapour absence limit calibration.',
  'QB':'Mixed trapping stages. IB halite minima differ between the table and prose. The printed melting averages fail their own ranges.',
  'Q2':'CaCl₂ model applied to ice melting. Two averages fail the printed ranges. The prose gives a different warm ice endpoint.'}
 comments={('QB',1):'Table minimum 143 °C. Text on p. 1020 gives 219 °C. Total has a third minimum of 151 °C.',
  ('QB',6):'Text on p. 1021 gives −62 to −43 °C.',
  ('Q2',6):'Text on p. 1021 gives −30 to −13 °C, which includes the printed mean.'}
 for i,(key,v,kind,origin,values)in enumerate(records):
  rows.append(dict(key=key,row=i+1,setting=settings[v],host='Quartz',kind=kind,origin=origin,note=notes[key]))
  for j,s in enumerate(values.split()):
   unit='°C' if j!=7 else ('wt% CaCl₂ eq'if key=='Q2'else 'wt% NaCl eq')if s!='.'else''
   a=b=c=n='';flag='Blank'
   if s!='.':
    a,b,c,n=map(int,s.split('/'))
    flag='Mean outside range'if not b<=a<=c else 'Within range'
   offset=[40,53,66,79,93,107,121,134,156]
   if original:
    tokens=[clean(line[offset[j]:offset[j+1]])for line in lines[9+4*i:12+4*i]]
    if s=='.':assert tokens==['','',''],tokens
    else:
     suffix={2:' (Na)1',3:' (Na)',4:' (Ca)2'}.get(i,'')if j==7 else ''
     assert [q.replace('–','-')for q in tokens]==[str(a)+suffix,str(b)+(' to 'if b<0 else '-')+str(c),str(n)],tokens
   cells.append(dict(key=key+'-'+str(j+1),group=key,row=i+1,field=title[j],column=printed[j],unit=unit,mean=a,low=b,high=c,n=n,status=flag,note=comments.get((key,j),''),
    locator=f'Péntek et al. 2008 · p. 1021 · Table 5 · row {i+1} · {printed[j]}',layout=f'{10+4*i}–{12+4*i} / {offset[j]+1}–{offset[j+1]}'))
 save('groups',rows);save('cells',cells)
 assert Counter(t['status']for t in cells)=={'Blank':15,'Within range':21,'Mean outside range':4}
def growth():
 data=[
 ('South zone · S-15','Quartz monzonite','Hydrous silicates and sulfides','Replacement',6,'Fig. 4B','Rock texture. No sequence between the replacement minerals.'),
 ('Broken Hammer · massive veins','First magnetite','Chalcopyrite','Replacement',6,'Right column · Figs. 5A–B','Some early grains were completely consumed.'),
 ('Broken Hammer · massive veins','First magnetite','Second magnetite','Overgrowth',6,'Right column · Figs. 5A–B','Other early grains provided surfaces for later growth. Compare BH-16, Fig. 5B on p. 1011.'),
 ('Broken Hammer · massive veins','Enclosed chalcopyrite','Second magnetite','Enclosure',6,'Right column · second generation','Local inclusion relationship. No single absolute age for all chalcopyrite.'),
 ('Broken Hammer · distal veins','Chalcopyrite and millerite','Bornite and violarite','Replacement',8,'Left column · Fig. 5A','Group-level observation. Does not establish four individual reaction paths.'),
 ('South zone · thin veins','Pyrite octahedra','Host chalcopyrite','Enclosure',8,'Left column · first paragraph','Only the enclosed grains are constrained.'),
 ('Sulfide veins','Sulfides and silicates','Chlorite','Replacement',8,'Bottom left before Table 1 → top right','The sentence crosses the column break. No assignment to a specific sulfide.'),
 ('Broken Hammer · massive vein','Quartz','Type II inclusion trails','Fracture',16,'Fig. 10D','Fracture trails cut quartz. This constrains secondary trapping.'),
 ('Broken Hammer · silicate–quartz veins','Quartz growth underway','Some type IB inclusions','Internal fractures',16,'Left column · first paragraph','Short fractures end within grains. The table pools early secondary and primary IB.'),
 ('Broken Hammer · massive veins','Quartz and epidote','Type IA inclusions','Growth context',16,'Fig. 10A','Primary entrapment in quartz. Intergrowth does not order quartz against epidote.'),
 ('Broken Hammer · BH-03','Chalcopyrite, millerite and magnetite','Bornite and violarite','Partial replacement',7,'Fig. 5A','Photograph caption includes magnetite in the primary assemblage. Compare BH5, same event family.'),
 ('Broken Hammer · disseminated','Quartz monzonite','Chalcopyrite and biotite','Replacement',7,'Fig. 5E','Intergrowth within the replacing assemblage.'),
 ('Sudbury Breccia matrix','Chalcopyrite','Epidote and actinolite','Rim',7,'Fig. 5F','Restricted to the rim. Intergrowth in the same field permits overlap.'),
 ('Broken Hammer · BH-13','Actinolite','Chalcopyrite','Intergrowth only',7,'Fig. 5G','No order between these minerals inferred.')]
 save('growth',[dict(key='BH'+str(i+1),zone=a,first=b,next=c,relation=r,page=p,locator='p. '+str(1004+p)+' · '+loc,note=n)for i,(a,b,c,r,p,loc,n)in enumerate(data)])
def sources():
 files=[];pages=[]
 scopes={'it.json':'Geosciences IR catalogue · UNITUS DEB','cave.zip':'Cave.gpkg · UNITUS DEB · CC BY 4.0',
 'arm.pdf':'Ontario Bureau of Mines · ARM09B · district map, context only','1900.pdf':'Ontario Bureau of Mines · ARV09 · pp. 98–99',
 'p2602.pdf':'Ontario Geological Survey · west sheet','p2603.pdf':'Ontario Geological Survey · east sheet',
 'cu.pdf':'Péntek et al. (2008) · '+doi}
 for k in names:scopes[k+'.html']='Ontario MDI · '+names[k][1]
 for k in am:scopes['a'+k+'.html']='Ontario AMIS · '+k
 for key,note in scopes.items():
  p=d/key;b=p.read_bytes()
  files.append(dict(file=p.as_posix(),url=urls()[key],bytes=len(b),sha256=sha(b),scope=note))
  if p.suffix=='.pdf':
   ss=pdftext(p)
   for j in {'cu':[6,7,8,11,15,16,17],'1900':[104,105],'p2602':[3],'p2603':[2],'arm':[2]}[p.stem]:
    t=ss[j-1]
    pages.append(dict(file=key,page=j,characters=len(t),sha256=sha(t.encode())))
 save('sources',files);save('pages',pages)
 p=Path('MED_export.csv')
 b=p.read_bytes()
 assert sha(b)==next(t['sha256']for t in table('Overprint-inputs')if t['path']=='occurrences/MED_export.csv')
 raw=b.splitlines();out=[]
 for t in table('Overprint-records'):
  if t['candidate']!='L14' or t['position']!='75143':continue
  i=int(t['original_row']);line=raw[i-1]
  r=next(csv.DictReader([raw[0].decode('utf-8-sig'),line.decode()],delimiter='\t'))
  assert r['mindat_id']==t['code'] and r['LLN']==t['name'] and r['gps']=='46.5,-80.966666666667'
  vals=set(r['MED_minerals_at_loc'].lower().split(','))
  assert set(t['strict_mapped_list'].split('|'))<=vals
  out.append(dict(key=t['code'],line=i,med=r['MED_id'],gps=r['gps'],source=r['gps_source'],link=r['mindat_url'],evidence=t['evidence'],sha256=sha(line)))
 save('raw',out)
counts={"fits":58,"stress":1598,"names":4,"symbols":7,"register":6,"pairs":27,"growth":14,"groups":5,"quarries":4043,"overlaps":92,"contacts":425,"tuscany":514,"themes":48,"lakes":22}
linked={"features":46,"distances":67,"grid":11,"paths":910,"cells":40,"municipal":4764,"water":4043,"parts":4114,"plans":4043,"raw":4}
def audit_spacing():
 # Independent spherical inverse and centred SVD. No use of the JS projector or fit.
 globe=Geod(a=6371008.8,b=6371008.8)
 lists=defaultdict(list);checks=defaultdict(list)
 for t in table('Overprint-records'):lists[t['candidate']].append(t)
 for t in read('stress'):checks[t['area']].append(t)
 for c in table('Overprint-cases'):
  k=c['tag'];loc={};codes=defaultdict(set)
  shared={}
  for level in ['all','eligible']:
   count=Counter(r['position']for r in lists[k]if level=='all'or r['evidence']!='held')
   shared[level]={i for i,n in count.items()if n>1}
  for r in lists[k]:
   if r['evidence']!='listed':continue
   az,_,m=globe.inv(float(c['lon']),float(c['lat']),float(r['longitude']),float(r['latitude']))
   az=math.radians(az)
   loc[r['position']]=(math.sin(az)*m/1000,math.cos(az)*m/1000)
   codes[r['position']].add(r['code'])
  assert len(loc)==int(c['n'])
  assert {r['drop']for r in checks[k]if r['mode'].startswith('control-')}==set(loc)
  assert {r['drop']for r in checks[k]if r['mode'].startswith('one-')}==set(loc)-shared['all']
  for t in checks[k]:
   mode=t['mode'].split('-')
   skip=set(mode[1:])|shared.get('all'if mode[0]=='one'else mode[0],set())
   assert set(filter(None,t['excluded'].split('|')))==skip
   chain=[s.split('@')for s in t['stations'].split('|')]
   assert set(i for i,v in chain)==set(loc)-skip and len(chain)==int(t['retained'])
   xy=np.array([loc[i]for i,v in chain]);xy-=xy.mean(axis=0)
   _,_,axes=np.linalg.svd(xy,full_matrices=False)
   along,across=(xy@axes.T).T
   if along[0]>along[-1]:along=-along
   along-=along.min()
   assert max(abs(along-np.array([float(v)for i,v in chain])))<.000501,t['key']
   span=along.max();width=np.ptp(across)
   gap=max(np.diff(along));limit=min(.44*span,10.8)
   j=int(t['gap_index'])
   assert abs(along[j+1]-along[j]-gap)<1e-7
   assert codes[chain[j][0]]==set(t['from'].split('|')) and codes[chain[j+1][0]]==set(t['to'].split('|'))
   assert max(abs(float(t[f])-v)for f,v in [('span',span),('width',width),('gap',gap),('limit',limit)])<.000501
   assert len(chain)>=5 and span>=6.75 and width<=span/3
   assert t['result']==('gap'if gap>limit else 'line'if width<=span/8 else 'band')
 print('Checked spacing independently in',sum(map(len,checks.values())),'trials')
def build(original=False):
 if original:italy();ontario();overlap();sources()
 survey();trials();chemistry(original);growth()
 assert len(read('sources'))==17 and len(read('pages'))==12
 assert len(mapped())==4043 and len({(t['lon'],t['lat'])for t in mapped()})==4041
 assert len({t['quarry']for t in read('contacts')})==197
 assert len({t['quarry']for t in read('tuscany')})==72
 assert sum(t['shared']=='1' for t in read('overlaps'))==2
 audit_spacing()
 review=read('stress')
 assert Counter(t['result'] for t in review if t['mode'].startswith('one-'))=={'line':59,'band':648,'gap':2}
 assert Counter(t['result'] for t in review if t['mode'].startswith('control-'))=={'line':58,'band':662}
 for mode in ['eligible','all']:
  batch=[t for t in review if t['mode']==mode]
  assert sum(int(t['raw_edges'])for t in batch)==20 and not any(int(t['removed_edges'])for t in batch)
  assert all(t['result']==next(r['type']for r in table('Overprint-cases')if r['tag']==t['area'])for t in batch)
 assert all(t['result']=='band'for t in read('fits'))
 assert len({(r['area'],r['key'])for r in read('fits')})==58
 assert {t['code']for t in read('names')}=={t['key']for t in read('raw')}
 assert {t['key']for t in read('plans')}=={t['site']for t in mapped()}=={t['key']for t in read('water')}
 import istat,lombardy,pine
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')}|{'catalog':catalog,'doi':doi,'istat':istat.SOURCE,'lom':lombardy.REGISTER,'pior':pine.src})
 for k,n in (counts|linked).items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Sud.json',b)
 print('Sud',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Sud*')if p.suffix in ('.csv','.json')}==manifest['sud_audits']
 from study_pack import verify_register
 verify_register(root,'Sud')
 assert {k for k in rows if k.startswith('ITQ-')}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and not r[4],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
