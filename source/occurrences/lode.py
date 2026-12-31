"""Ontario aggregate authorities, Binghi survey evidence and fluid records. See Vugg-Lode.md."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('lode111')
def read(k):return table('Lode-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Lode-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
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

import pyogrio
def gb(k):return '/vsizip/'+(d/(k+'.zip')).resolve().as_posix()+'/'+('MTO Aggregates 2025.gdb'if k=='transport'else 'Non_Sensitive.gdb')
def grab(k):
 keys=['OGF_ID','ALPS_ID','CURRENT_STATUS','OPERATION_TYPE','AUTH_TYPE_DESCR','UNLIMITED_TONNAGE_IND','MAX_TONNAGE','WATER_STATUS','LICENCED_AREA','LOCATION_NAME','LOCATION_ACCURACY']
 info,fids,geom,vals=pyogrio.raw.read(gb(k),columns=keys,return_fids=True)
 assert info['crs']=='EPSG:4269'
 return [(int(i),g,dict(zip(info['fields'],r))) for i,g,r in zip(fids,geom,zip(*vals))]
def attrs(i):
 if i==16:return [r['attributes']for k in ('attrs0','attrs1')for r in load(k)['features']]
 return [r['attributes']for r in [z for j in range(6 if i==17 else 1) for z in load(f'p{i}_{j}')['features']]]
def mto():
 c=gb('transport')
 m=[]
 for layer in ['MTO_Pits','MTO_Aggregates']:
  info,ids,geom,a=pyogrio.raw.read(c,layer=layer,return_fids=True,columns=['PermitNum','Map_Ref','Maidb','GeogTwp','Location','Op_Type','Lic_Area'])
  m.append([dict(fid=int(i),g=g,**dict(zip(info['fields'],r)))for i,g,r in zip(ids,sh.force_2d(sh.from_wkb(geom)),zip(*a))])
 return m
aggregate='https://data.ontario.ca/en/dataset/aggregate-site-authorized'
road='https://data.ontario.ca/en/dataset/ministry-of-transportation-aggregate-sites'
order={'active':17,'inactive':16,'parts':23}
trans=Transformer.from_crs(4269,3347,always_xy=True)
inv=Transformer.from_crs(3347,4269,always_xy=True)
def flat(g):return sh.transform(g,trans.transform,interleaved=False)
def area(g):return round(g.area,2)
def onref(n):return 'OAG-'+str(n)
def mref(n):return 'MTO-'+str(n)
def val(x):return '' if x is None or isinstance(x,float) and math.isnan(x) else int(x) if isinstance(x,float) and x.is_integer()else x
def pname(n):
 s=clean(n)
 if re.search(r'@|http|[0-9]{3}-[0-9]{4}',s):return ''
 return s
def province():
 f=load('pr2')
 assert f['crs']['properties']['name']=='EPSG:4269' and len(f['features'])==1 and f['features'][0]['properties']=={'PRUID':'35'}
 g=sh.from_geojson(json.dumps(f['features'][0]))
 assert g.is_valid
 sh.prepare(g);return g
def operations():
 groups=defaultdict(list);features=[];shapes={};orig={}
 for layer,i in order.items():
  live=attrs(i)
  assert sorted(r['OBJECTID']for r in live)==sorted(load('id'+str(i))['objectIds'])
  ref={t['OGF_ID']:t for t in live}
  copies=grab(layer)
  assert len(ref)==len(live)==len(copies)
  assert len({int(r['OGF_ID']) for _,g,r in copies})==len(copies)
  geo=sh.from_wkb([b for j,b,r in copies])
  assert sh.is_valid(geo).all()and not sh.is_empty(geo).any()
  for (j,blob,r),g,h in zip(copies,geo,flat(geo),strict=True):
   ogf=int(r['OGF_ID']);code=int(r['ALPS_ID']);t=ref[ogf]
   assert len(r)==11 and all(val(v)==val(t[k])for k,v in r.items()),(layer,j)
   if i==23:assert t['PARTIAL_SURRENDER_IND']=='Yes'
   site=onref(code);key='F'+str(ogf)
   assert key not in shapes
   shapes[key]=h;orig[key]=g
   obj=dict(key=key,site=site,layer=i,fid=j,ogf=ogf,oid=t['OBJECTID'],alps=code,status=t['CURRENT_STATUS'],kind=t['OPERATION_TYPE'],
     approval=t['AUTH_TYPE_DESCR'],water=t['WATER_STATUS'],unlimited=t['UNLIMITED_TONNAGE_IND'],limit=val(t['MAX_TONNAGE']),hectares=val(t['LICENCED_AREA']),
     label=pname(t['LOCATION_NAME']),accuracy=t['LOCATION_ACCURACY'],area=area(h),parts=len(h.geoms),effective_ms=t['EFFECTIVE_DATETIME'],system_ms=t['SYSTEM_DATETIME'],
     geometry_sha=sha(blob),fields_sha=fingerprint(t))
   features.append(obj);groups[site].append(obj)
 return groups,features,shapes,orig
def make_ontario():
 pr=province()
 rows=[];blocks=[];groups,features,shapes,orig=operations()
 for k,rows0 in sorted(groups.items(),key=lambda a:int(a[0][4:])):
  main=[r for r in rows0 if r['layer']!=23]
  parts=[r for r in rows0 if r['layer']==23]
  if not main:continue
  assert len({(r['status'],r['kind'],r['approval'],r['water'],r['unlimited'],r['limit'],r['hectares'],r['label'])for r in main})==1
  # Largest single source component. Retain every other part, including partial surrenders.
  choices=[(g.area,r['key'],i,g)for r in main for i,g in enumerate(shapes[r['key']].geoms)]
  _,key,j,g=max(choices,key=lambda t:t[:3]);p=g.representative_point()
  lon,lat=[round(z,7)for z in inv.transform(p.x,p.y)]
  native=sh.Point(lon,lat)
  assert orig[key].geoms[j].contains(native)
  r=next(t for t in main if t['key']==key)
  for size,a,b,h in choices:blocks.append(dict(key=a+'-'+str(b+1),feature=a,site=k,part=b+1,m2=round(size,2),chosen=int(a==key and b==j)))
  name=r['label']or 'Ontario '+r['kind'].lower()+' '+str(r['alps'])
  hold='Application only'if r['status']=='APPLICATION'else ''
  inside=pr.contains(native)
  if not inside:hold='Outside provincial test'
  rows.append(dict(key=k,name=name,alps=r['alps'],source='OAG',country='Canada',lon=lon,lat=lat,kind=r['kind'],water=r['water'],status=r['status'],authority=r['approval'],
   count=len(main),partial=len(parts),feature=r['key'],part=j+1,accuracy=r['accuracy'],inside=int(inside),hold=hold))
 save('features',features);save('blocks',blocks)
 pits,polys=mto();pts=[]
 def norm(r):return scr(r['PermitNum'])
 assert len(set(map(norm,pits)))==len(polys)==len(set(map(norm,polys)))==680
 for r in polys:
  idx=r['fid'];k=mref(idx);g=r['g']
  tests=[t for t in pits if norm(t)==norm(r)]
  assert all(t['Maidb']==r['Maidb']for t in tests)
  fixed=g if g.is_valid else sh.make_valid(g)
  accepted=[]
  for t in tests:
   pt=t['g']
   inside=pt.within(fixed)
   if inside:accepted.append(t)
   pts.append(dict(key='P'+str(t['fid']),site=k,fid=t['fid'],permit=t['PermitNum'],ref=t['Map_Ref'],inventory=t['Maidb']or'',town=t['GeogTwp']or'',kind=t['Op_Type']or'',licensed=val(t['Lic_Area']),
    lon=pt.x,lat=pt.y,part_area=round(flat(fixed).area,2),edge=round(flat(pt).distance(flat(fixed).boundary),2),inside=int(inside),
    exact=int(t['PermitNum']==r['PermitNum']),same_kind=int(t['Op_Type']==r['Op_Type']),valid=int(g.is_valid),poly_fid=idx,poly_permit=r['PermitNum'],poly_ref=r['Map_Ref'],
    poly_inventory=r['Maidb']or'',poly_town=r['GeogTwp']or'',poly_kind=r['Op_Type']or'',poly_licensed=val(r['Lic_Area']),point_sha=sha(pt.wkb),shape_sha=sha(g.wkb)))
  assert len(accepted)==1
  t=accepted[0];p=t['g'];kind=t['Op_Type']or'Aggregate site'
  if t['Op_Type']!=r['Op_Type']:kind='Operation type disputed'
  name=t['Map_Ref']+' · '+t['PermitNum']
  rows.append(dict(key=k,name=name,alps='',source='MTO',country='Canada',lon=round(p.x,8),lat=round(p.y,8),kind=kind,water='',status='MTO register',authority=t['PermitNum'],
   count=len(tests),partial='',feature='P'+str(t['fid']),part='',accuracy='',inside=int(pr.contains(p)),hold=''if pr.contains(p)else 'Outside provincial test'))
 save('roads',pts)
 # Compare coarse world and provincial tests separately.
 flags=spatial([dict(t,hold='')for t in rows])
 for r,f in zip(rows,flags,strict=True):
  r['screen']=f['hold']or'Canada'
  r['site']=r['key']if not r['hold']else''
 save('sites',rows)
 print('Holds',Counter((t['source'],t['hold']) for t in rows),'flags',Counter(t['screen']for t in rows if t['site']))
 print('No parent',sorted(k for k,v in groups.items()if all(t['layer']==23 for t in v)))
 print('Geometry',len(blocks),len(rows),len(pts),len(features))
def placed():return [r for r in read('sites')if r['site']]
def register(put,links):
 for s in ('on.json','mt.json','active.zip','inactive.zip','parts.zip','transport.zip','pr2.json'):
  links['lode111/'+s]=urls()[s]
 for r in placed():
  m=r['source']=='MTO'
  file='transport'if m else 'active'if r['status']=='ACTIVE'else 'inactive'
  put(r['site'],r['source'],float(r['lon']),float(r['lat']),'Canada','Ontario',r['name'],r['status'].title()if not m else r['status'],'','',r['kind'],road if m else aggregate,'',
   position='Source point inside permit outline' if m else 'Interior reference on largest component · '+r['accuracy'],
   file='lode111/'+file+'.zip',locator=('MTO · '+r['authority']if m else 'ALPS '+r['alps'])+' · '+r['feature'],dated='Ontario · MTO register' if m else 'Ontario · Aggregate Resources Act')

def check_coincident():
 # Re-evaluate all nine exact displayed-coordinate collisions against whole authorities.
 # Equality is topological in the source CRS. Project before area operations.
 pairs=defaultdict(list)
 for t in placed():pairs[t['lon'],t['lat']].append(t['key'])
 collisions=[tuple(p)for p in pairs.values()if len(p)>1]
 assert Counter(map(len,collisions))=={2:9}
 keys=set().union(*collisions)
 shapes=defaultdict(list)
 for layer in ('active','inactive'):
  for _,w,r in grab(layer):
   k=onref(int(r['ALPS_ID']))
   if k in keys:shapes[k].append(sh.from_wkb(w))
 for t in mto()[1]:
  k=mref(t['fid'])
  if k in keys:shapes[k].append(t['g'])
 assert set(shapes)==keys
 equal=[];other={}
 for x,y in collisions:
  a,b=[sh.union_all(shapes[k])for k in (x,y)]
  if a.equals(b):equal.append((x,y))
  else:
   a,b=flat(a),flat(b)
   other[x,y]=(area(a.symmetric_difference(b)),round(a.intersection(b).area/a.union(b).area,6))
 assert set(equal)=={('OAG-3130','OAG-6353'),('OAG-3260','OAG-626530'),('OAG-4363','OAG-4401'),
  ('OAG-5042','OAG-626216'),('OAG-6473','OAG-626716'),('OAG-610501','OAG-624912'),('MTO-68','MTO-297')}
 assert other=={('OAG-121249','OAG-626535'):(0.26,0.999986),('OAG-608961','OAG-608962'):(144336.25,0.61706)}
 print('Repeated positions · 7 equal footprints, two distinct',other)
def cleanpoly(g):
 if g.is_empty:return None
 if g.geom_type in ('Polygon','MultiPolygon'):return g
 parts=[cleanpoly(t)for t in g.geoms if t.geom_type in ('Polygon','MultiPolygon','GeometryCollection')]
 return sh.union_all(parts)if parts else None
def plans():
 from sud import sketch
 groups,features,shapes,orig=operations()
 pits,polys=mto()
 main={};out=[];common=[]
 pins={t['key']:flat(sh.Point(float(t['lon']),float(t['lat'])))for t in read('sites')}
 dots={mref(t['fid']):flat(t['g'])for t in polys}
 for k,rows in groups.items():
  a=[shapes[r['key']]for r in rows if r['layer']!=23]
  b=[shapes[r['key']]for r in rows if r['layer']==23]
  g,h=[sh.union_all(v)if v else None for v in (a,b)]
  if g is not None:main[k]=g
  out.append(dict(key=k,**sketch(g,h,pins.get(k)),alternate='',overlap=area(g.intersection(h))if a and b else''))
 # Compare independently keyed permitting systems. Intersections are not identity.
 keys=list(main);tree=sh.STRtree(list(main.values()))
 for t in polys:
  k=mref(t['fid']);g=cleanpoly(sh.make_valid(dots[k]));p=pins[k]
  assert g.contains(p)
  v=sketch(g,None,p)
  other=''
  if k=='MTO-59':
   q=flat(next(x['g'] for x in pits if x['fid']==61))
   x,y,u,w=sh.total_bounds([g,p,q]);scale=min(306/(u-x),177/(w-y))
   alt=sketch(g,sh.box(q.x-.01,q.y-.01,q.x+.01,q.y+.01),p)
   other=str(round(170+(q.x-(x+u)/2)*scale))+','+str(round(100-(q.y-(y+w)/2)*scale))
   v=dict(alt,other='')
  out.append(dict(key=k,**v,alternate=other,overlap=''))
  for j in sorted(tree.query(g,predicate='intersects')):
   ref=keys[j];h=main[ref];clip=g.intersection(h);size=area(clip)
   if size<=0:continue
   common.append(dict(key=k+'-'+ref,mto=k,oag=ref,m2=size,mto_pct=round(100*clip.area/g.area,3),oag_pct=round(100*clip.area/h.area,3),
    in_oag=int(h.contains(p)),in_mto=int(g.contains(pins[ref])),**sketch(g,h,p)))
 save('plans',out)
 print(len(out),len(common),sum(x['in_oag']for x in common),sum(x['in_mto']for x in common))
 if common:save('common',common)
def sources():
 files=[];pages=[]
 tags='on.json on0.json on1.json on2.json mt.json trans.json p17.xml meta16.xml p23.xml pr2.json active.zip inactive.zip parts.zip transport.zip ol.html id17.json id16.json id23.json l17.json l16.json l23.json p23_0.json attrs0.json attrs1.json'.split()
 tags+=[f'p17_{i}.json' for i in range(6)]+[f'p16_{i}.json' for i in range(3)]
 assert sum(len(load('p16_'+str(i))['features'])for i in range(3))==1353
 for name in tags:
  p=d/name;b=p.read_bytes()
  label='Rejected partial response' if name.startswith('p16_')else 'Statistics Canada provincial boundary'if name=='pr2.json'else 'Ontario · MTO' if name in ('mt.json','trans.json','transport.zip')else 'Ontario · aggregate authority'
  files.append(dict(file=p.as_posix(),url=urls()[name],bytes=len(b),sha256=sha(b),scope=label))
 p=Path('grove108/au.pdf')
 r=next(t for t in table('Grove-sources')if t['file']==p.as_posix())
 assert sha(p.read_bytes())==r['sha256']
 files.append(dict(r,scope='Audétat 1999 · ETH 13168 · doi:10.3929/ethz-a-002095022'))
 ss=pdftext(p)
 for j in [1,34,55,56,57,58,59,60,61,62,162,163,166,168,169,187,188,189,190]:
  t=ss[j-1]
  pages.append(dict(file='au.pdf',page=j,characters=len(t),sha256=sha(t.encode())))
 p=d/'ivel.pdf'
 b=p.read_bytes()
 files.append(dict(file=p.as_posix(),url=urls()['ivel.pdf'],bytes=len(b),sha256=sha(b),scope='Harald Bjørlykke · The granite pegmatites of Iveland · Norsk Geologisk Tidsskrift 14'))
 ss=pdftext(p)
 for j in (1,29,92,93,102):
  t=ss[j-1]
  pages.append(dict(file='ivel.pdf',page=j,characters=len(t),sha256=sha(t.encode())))
 save('sources',files);save('pages',pages)

# Audétat 1999. Transcribed visually, by analysis number. The scans' OCR confuses digits.
# Rows are printed left to right. Decimal places retained. A dot marks an absent row.
wolf="""Li7 501 364 - 1829 - - 140 115 - - - 1242 1347 1201
B11 179 123 - - - - 144 244 - - - 919 889 895
Na23 7.99 6.47 0.99 0.88 1.05 1.15 7.07 7.22 1.50 1.35 1.20 4.88 4.87 4.90
Mg24 27 79 506 - 186 423 12 9 - - 280 47 34 41
Cl35 25.18 16.51 - - - - 19.39 23.18 - - - 9.22 9.02 8.11
K39 4.51 4.61 0.34 0.41 0.31 0.59 5.65 6.36 0.21 0.42 0.37 1.91 2.09 1.87
Ti49 - - - - - - - - - - - - - -
Mn55 18396 20326 1392 1664 1086 1120 22866 26047 - 1809 1396 2679 4114 3716
Fe57 5.44 8.10 0.49 0.67 0.42 - 9.86 8.60 - - 0.41 1.11 1.05 1.20
Cu65 172 157 1261 1751 2771 4593 121 156 2732 6090 5026 163 - -
Zn66 4467 6018 519 739 442 - 7456 7285 - 914 440 1343 1587 1314
As75 125 209 38 84 48 115 139 78 14 62 30 - 233 209
Rb85 786 1450 89 110 69 113 1949 1846 64 171 94 622 709 499
Sr88 126 223 15 14 10 15 177 216 - 26 12 24 46 29
Zr90 - - - - - - - - - - - 6.8 1.1 -
Mo97 - - - - - - - - - - - - - -
Ag107 20 23 - - - - 34 36 - - 5 7 4 5
Sn118 - 53 - - - - - - - - - - - -
Sb121 150 149 24 50 34 88 45 72 31 34 28 85 61 73
Cs133 2533 1831 132 146 108 128 1782 1805 70 160 125 987 760 717
Ba137 177 161 13 16 7 - 202 220 - - 16 23 54 41
La139 - 55 528 427 178 1248 - - - - 196 63 60 252
Ce140 - - - - - - - 0.3 - - - - 0.7 -
W182 44 16 - - - - - 16 - - - 3.3 - 2.8
Tl205 - - - - - - - - - - - - - -
Pb208 4211 2676 175 227 168 204 3184 3635 106 282 175 766 886 984
Bi209 38.3 22.0 1.2 2.0 1.3 - 21.6 29.0 3.0 - 1.9 2.9 2.4 2.8
Th232 - - - - - - - - - - - 6.2 - -
U238 - - - - - - - - - - - 1.1 - -
Al27 166 154 - - - - 164 142 - - - 201 - 100
balance 1.07 1.71 - - - - 1.69 1.40 - - - 1.38 1.45 1.60"""
flag="""Li7 3661 - - - 5300 7873 - - - 1077 2305 - - - - 45 - - 3573 2828 2574 2589
B11 - 1160 - - - - 586 1867 1149 - 2250 2461 2330 687 806 121 - 16 863 1761 1413 1858
Na23 1.24 8.93 1.38 1.40 1.56 1.71 4.94 7.27 7.88 1.01 1.49 7.20 6.24 0.77 0.69 0.22 0.13 0.03 8.53 8.45 8.15 7.97
Mg24 - - - - - - - - - - - - - - - - - - - - - -
Cl35 - 23.50 - - - - 17.60 19.09 15.01 - - 15.02 12.09 - - - 4.38 - - 15.72 12.20 -
K39 0.44 5.42 0.77 0.32 0.40 - 8.69 5.20 4.39 0.42 0.91 3.38 3.75 0.30 0.51 0.07 0.02 0.00 2.04 2.56 3.06 2.63
Ti49 - - - - - - - - - - - - - - - - - - - - - -
Mn55 - 14779 917 - - - 16743 15258 13553 698 1414 5050 4112 - - 44 - - 5732 5627 8350 2274
Fe57 - 8.23 - - - - 6.88 6.55 5.21 1.73 0.59 1.58 1.20 - - 0.21 - - 1.68 1.63 2.10 -
Cu65 7927 - 6613 5835 6085 4244 470 52 210 2835 5980 122 - 142 148 71 14 - 40 41 106 -
Zn66 4148 5388 - - - - 8200 6887 5323 557 597 2309 1671 - - 70 24 - 3199 3694 3731 1479
As75 1895 400 - - - - - - - - - - - - - 26 - - - - - -
Rb85 80 2142 174 82 122 53 3816 2596 1708 56 137 977 822 44 104 13 0.8 - 1243 - 1240 678
Sr88 - 44 - - - 24 57 101 86 1 3 24 27 1.6 - 1.2 1.0 - 131 38 59 79
Zr90 - - - - - - - - - - - - - - - - - - - - - -
Mo97 - - - - - - 17 - - - - - - - - - - - - - - -
Ag107 31 24 23 - - - 48 37 34 4 - 17 18 - - - - - 24 21 14 24
Sn118 - 49 - - - - - - - - - - - - - - - - - - - -
Sb121 108 127 168 152 116 198 131 137 117 37 52 47 - 15 47 5 9.1 1.6 148 156 92 -
Cs133 122 2216 237 107 92 102 2252 2249 2281 86 165 1823 1316 105 145 22 0.6 4.0 1883 - 1345 949
Ba137 - 60 - - - - 38 45 40 1 - 27 29 - - - - - 37 25 20 -
La139 1029 295 1159 - - 3 1 1 1 328 763 30 36 167 711 42 72 - 63 - 32 -
Ce140 45.4 15.6 1.1 - - - 1.5 0.9 1.1 0.2 - 0.4 - - - 0.1 - - - 0.1 - 3.0
W182 - 180 - - - - 28 15 12 - - - 7 - - - - 1 - - - -
Tl205 - - - - - - - - - - - - - - - - - - - - - -
Pb208 998 2857 177 - - - 2729 2981 2233 137 28? 1882 1159 85 31 16 28 - 1259 - 1282 633
Bi209 6.6 74.3 - 7.5 - - 17.5 15.9 17.7 1.0 2.1 6.5 3.0 - 1.0 0.9 - - 5.3 6.9 6.6 2.1
Th232 - - 1.2 - - 3.0 - 0.2 - - - - - - - - - - - - - -
U238 - - 0.3 - - - - 0.2 - - - - - - - - - - - - 0.9 -
Al27 - - - - - - - - - - . . . . . . . . . . . .
balance - 1.40 - - - - 1.60 1.52 1.76 - - 1.31 1.46 - - - 0.05 - - 1.38 1.83 -"""
ef7="""Li7 2782 1081 526 490 497 1284 836 459 596 473 9 10 8
B11 1617 1100 506 629 524 1430 664 700 2182 - 11 8 6
Na23 7.69 8.06 7.06 8.07 7.93 7.66 8.71 7.62 1.96 0.17 0.03 0.03 0.03
Mg24 - - - - - - - - - - - - -
Cl35 12.66 21.65 18.63 19.02 17.13 19.77 23.52 26.18 2.80 - 0.04 - 0.04
K39 2.75 6.92 5.95 5.66 5.81 5.80 5.03 7.40 0.46 0.01 0.01 0.01 0.01
Ti49 - - - - - - - - - - - - -
Mn55 2818 17461 18379 14659 18179 17295 12136 17096 371 - 5.7 9.5 6.8
Fe57 0.22 6.65 9.63 7.98 7.81 8.52 7.32 7.80 - - 0.00 0.00 0.00
Cu65 105 - 62 119 79 67 71 152 259 - 0.3 1.1 0.2
Zn66 1496 5777 6918 5168 5152 6507 7772 7388 60 - 3.2 4.9 2.2
As75 - 168 134 161 119 325 419 300 42 198 - - -
Rb85 751 1919 2304 1913 2112 1770 1943 2277 98 3.3 1.7 1.9 1.6
Sr88 79 100 86 64 65 125 101 81 2 - 0.2 0.2 0.1
Zr90 - - - - - - - - - - - - -
Mo97 - - - - - - - - - - - - -
Ag107 29 40 32 42 40 39 41 44 1.3 - 0.03 0.03 0.03
Sn118 - - 92 181 164 58 48 241 - - - - -
Sb121 - - 103 105 118 102 - 116 159 137 1.6 2.0 0.5
Cs133 968 2788 2611 1832 2172 1934 - 3248 302 7.0 3.5 3.3 3.1
Ba137 18 129 53 35 45 98 - 92 - - 0.0 0.1 0.02
La139 1925 142 46 277 27 605 633 150 23 67 2.6 - -
Ce140 4.5 1.6 4.6 2.4 2.2 2.1 3.8 1.4 0.03 - - - -
W182 - 43 39 36 57 29 54 58 - - - - 0.01
Tl205 - - - - - - - - - - - - -
Pb208 633 5229 3843 2732 3585 3467 3523 9654 94 - 2.2 2.4 0.8
Bi209 2.1 29.5 31.1 28.1 27.5 24.7 26.2 42.8 0.2 - - - -
Th232 - - 0.1 - - - 0.1 - - 0.03 - - -
U238 - - - - 0.1 - - - - - - - -
Al27 . . . . . . . . . . . . .
balance 1.44 1.48 1.75 1.64 1.83 1.68 1.32 1.25 2.13 - 2.02 - 1.67"""
published="""Li7 433 1892 128 - 1264
B11 151 - 194 - 901
Na23 72321 10169 71430 13385 48829
Cl35 208456 - 212838 - 87816
K39 45609 4127 60041 3276 19579
Ti49 - - - - 46
Mn55 19361 1316 24457 1304 3503
Fe57 67705 5255 92326 4075 11192
Cu65 165 2594 139 4104 163
Zn66 5243 567 7370 677 1414
As75 167 - 108 - 669
Rb85 1118 95 1897 92 610
Sr88 174 14 196 19 33
Zr90 - - - - 4
Ag107 22 - 35 12 6
Sn118 53 - - - -
Sb121 149 49 59 31 73
Cs133 2182 128 1793 98 821
Ba137 169 12 211 16 39
La139 30 378 - 196 125
Ce140 - - 0.3 - 0.7
W182 30 - 9 - 3.0
Pb208 3443 194 3410 158 879
Bi209 30 1.5 25 2 2.7
Th232 - - - - 6
U238 - - - - 1.1"""
def matrix(s,n):
 a={k:r for k,*r in map(str.split,s.splitlines())}
 assert all(len(x)==n for x in a.values())
 return a
def details():
 # number, sample, trail, file, star, context
 for i,t in enumerate([2]*6+[3]*5+[1]*3):
  n=[1,2,3,4,5,6,5,6,2,3,4,1,2,3][i]
  yield 181+i,'Wolf 12',t,'Fluid inclusion '+str(n),'','Pseudosecondary'
 for n,s in enumerate('1-1* 2-2* 2-3* 2-4* 2-6* 2-7 7-1* 3-1* 3-2* 4-1* 4-2* 5-1* 5-2 6-1* 6-2* 14-1 10-1 9-1'.split(),195):
  yield n,'EFlag 2',int(s.split('-')[0]),'EFlag2-'+s.rstrip('*'),'*'if '*' in s else '',('Before beryl'if n<201 else 'Before quartz corrosion'if n<211 else 'After clear quartz')
 for n,s in enumerate('E-1* E-2 E-3* F-1* F-2* A-2-1* A-2-2* A-2-3 A-2-4* A-2-5 A-2-6 E-6* C-6* D-3* A-1-2 A-1-3* A-1-4'.split(),213):
  yield n,'EFlag 7'+s[0],'','EFlag7'+s.rstrip('*'),'*'if '*'in s else'',('With tourmaline'if n<=217 else 'Primary growth zone'if n<=224 else 'After brine zone'if n<=226 else 'Late in first zone')
def chemistry():
 from decimal import Decimal
 from statistics import mean
 out=[];cells=[];src={}
 for start,size,data,meta in [
  (181,14,wolf,[
   'bbvvvvbbvvvbbb','80 80 15 15 15 15 80 80 15 15 15 70 70 70',
   '400 400 400 400 400 400 365 365 365 365 365 390 390 390',
   '32.9 32.4 3.5 3.5 3.5 3.5 37.2 37.2 4.0 4.0 4.0 16.0 16.0 16.0']),
  (195,22,flag,[
   'vbvvvvbbbvvbbvvaaabbbb','20 80 20 20 20 20 80 80 80 45 45 70 70 45 45 80 95 95 70 70 70 70',
   '? 350 ? ? ? ? 395 445 455 ~520 ~520 445 460 400 400 343 172 151 435 440 445 434',
   '3.6 38.9 4.4 3.9 4.4 4.4 30.6 32.6 31.7 5.0 5.4 23.9 21.3 2.2 2.2 0.9 0.4 0.1 26.1 26.3 26.8 22.9']),
  (217,13,ef7,[
   'bbbbbbbbaaccc','70 80 80 80 80 80 80 80 80 50 50 50 50',
   '450 380 380 380 380 380 380 366 356 377 374 374 374',
   '22.6 36.7 36.7 36.7 36.7 36.7 36.7 36.9 5.4 0.4 0.1 0.1 0.1'])]:
  M=matrix(data,size)
  assert len(M)==31
  for i,(phase,F,th,salt) in enumerate(zip(meta[0],*[v.split() for v in meta[1:]],strict=True)):
   src[start+i]=(dict(b='brine',v='vapour',a='aqueous',c='critical')[phase],'0.'+F,th,salt,{k:x[i]for k,x in M.items()})
 assert set(src)==set(range(181,230))
 notes={205:'Last digit of Pb on scan uncertain. Excluded from arithmetic.',206:'File note “aufgeputzt”.',211:'Cl 4.38 wt% despite 0.4 wt% NaCl equivalent. Charge ratio 0.05. Hold for raw-file check.',
 227:'File note “geplatzt” (burst).',228:'File note “sehr tief, Na in qtz”.',229:'File note “tief”.'}
 for n,s,t,f,star,stage in details():
  phase,F,th,salt,row=src[n]
  page=187 if n<=192 else 188 if n<=216 else 189 if n<=228 else 190
  basis='halite'if n in (181,182,187,188,196,201,202,203,215)or 218<=n<=224 else 'ice'
  boiling='x'if n<=191 or 196<=n<=200 else ''
  trail=('A' if t==2 else 'B' if t==3 else 'C')if n<=194 else ''
  out.append(dict(key=n,mine='New Hope' if n<=194 else 'Eastern Flagstone',sample=s,trail=t,file=f,star=star,stage=stage,phase=phase,fill=F,th=th,salt=salt,basis=basis,boil=boiling,
   matrix='Li Na Al Ca As Sn Sb'if n<=194 else 'Sn',salt_corr='Fe Mn K',standard='Na',series='Ja28/98',page=page,ids=187 if n<=216 else 189,
   inferred=trail,group=trail+'-'+phase if trail else'',balance=row['balance'],note=notes.get(n,'')))
  for channel,v in row.items():
   if channel=='balance' or v=='.':continue
   unit='wt%'if channel in ('Cl35','Na23','K39','Fe57')else 'ppm'
   ppm=format((Decimal(v)*(10000 if unit=='wt%'else 1)).normalize(),'f')if v not in ('-','28?')else''
   cells.append(dict(key=str(n)+'-'+channel,analysis=n,channel=channel,source=v,unit=unit,ppm=ppm,page=page))
 save('analyses',out);save('cells',cells)
 # Comparison with Table 2. The appendix never supplies the letter key.
 gr=[];cmp=[];avgs=matrix(published,5)
 for j,k in enumerate(('A-brine','A-vapour','B-brine','B-vapour','C-brine')):
  group=[r for r in out if r['group']==k];ids=[r['key']for r in group]
  gr.append(dict(key=k,trail=group[0]['trail'],phase=group[0]['phase'],ids='|'.join(map(str,ids)),table_n=[2,4,2,4,3][j],found=len(ids),
   salinity=['32.7 ± 0.4','3.5 ± 0.7','37.2 ± 0.1','4.0 ± 1.2','18.4 ± 4.1'][j],salt='|'.join(r['salt']for r in group),table_th=[395,395,365,365,390][j],th=group[0]['th']))
  for ch,a in avgs.items():
   c=[r for r in cells if r['analysis']in ids and r['channel']==ch and r['ppm']!='']
   m=mean(float(r['ppm'])for r in c) if c else None
   cmp.append(dict(key=k+'-'+ch,group=k,channel=ch,printed=a[j],analysis_ids='|'.join(str(r['analysis'])for r in c),n=len(c),mean=round(m,3)if c else '',
    delta=round(m-float(a[j]),3)if c and a[j]!='-'else ''))
 save('groups',gr);save('means',cmp)
 print('analyses',len(out),'cells',len(cells),sum(t['ppm']!=''for t in cells),'means',len(cmp))
 print([(t['key'],t['printed'],t['mean'])for t in cmp if t['channel']in ('Cu65','Pb208')])

marker=['Quartz','Beryl','Muscovite','Ilmenite','Zircon']
def screen(original=False):
 a=table('Overprint-records')
 records={t['key']:t for t in table('Grove-flags')}
 if original:
  path=Path('MED_export.csv')
  assert sha(path.read_bytes())==next(t['sha256']for t in table('Overprint-inputs')if t['path'].endswith('/MED_export.csv'))
  rows=[]
  with path.open(encoding='utf-8-sig',newline='')as fh:
   for j,t in enumerate(csv.DictReader(fh,delimiter='\t'),2):
    k=t['mindat_id']
    if k not in records:continue
    s=set(t['MED_minerals_at_loc'].split(','))
    assert int(records[k]['row'])==j and records[k]['list_hash']==fingerprint(sorted(s))
    rows.append(dict(key=k,row=j,terms='|'.join(x for x in marker if x in s),n=len(s),list_hash=records[k]['list_hash']))
  save('flags',rows)
 db={t['key']:t for t in read('flags')}
 assert db.keys()==records.keys()
 windows=[];hits={};subsets=[]
 for area in table('Overprint-cases'):
  key=area['tag'];focus=area['mineral']
  rr=[r for r in a if r['candidate']==key]
  eligible=[t for t in rr if t['source']=='MED' and t['evidence']!='held']
  sets={r['code']:set(db[r['code']]['terms'].split('|'))-{''}for r in eligible}
  assert len(sets)==len(eligible)
  union=set().union(*sets.values());large=[];sides=Counter()
  for i in range(2,6):
   terms=set(marker[:i]);large.append(sum(terms<=s for s in sets.values()))
  ids=[]
  for r in eligible:
   k=r['code'];terms=sets[k]
   if set(marker[:3])<=terms:
    if k not in hits:hits[k]=dict(key=k,name=r['name'],row=db[k]['row'],position=r['position'],atlas=r['atlas_id'],lon=r['longitude'],lat=r['latitude'],n=db[k]['n'],terms=db[k]['terms'],areas='',full=int(len(terms)==5))
    hits[k]['areas']+=('|'if hits[k]['areas']else'')+key
    subsets.append(dict(key=key+'-'+k,area=key,record=k,listed=r['evidence'],target=focus,terms=db[k]['terms'],base='|'.join(x for x in marker if x!=focus and x in terms)))
    sides[r['evidence']]+=1
    if len(terms)==5:ids.append(k)
  # Drop the search mineral for the non-circular check. Require all four or five remaining names.
  reduced=set(marker)-{focus}
  independent=[r for r in eligible if reduced<=sets[r['code']]]
  windows.append(dict(key=key,place=area['region'],focus=focus,rows=len(rr),eligible=len(eligible),held=sum(r['source']=='MED'and r['evidence']=='held'for r in rr),
   pair=large[0],trio=large[1],four=large[2],five=large[3],listed=sides['listed'],unlisted=sides['unlisted'],ids='|'.join(ids),
   union='|'.join(x for x in marker if x in union),remaining=len(reduced),controls='|'.join(t['code']for t in independent),
   control_yes=sum(t['evidence']=='listed'for t in independent),control_no=sum(t['evidence']=='unlisted'for t in independent)))
 save('areas',windows);save('members',hits.values());save('links',subsets)
 print('five',[(t['key'],t['five'],t['control_yes'],t['control_no'])for t in windows if t['five']or t['controls']])
 print('pooled',sum(t['union'].count('|')==4 for t in windows),len(hits),len(subsets))
def growth():
 rows=[]
 for key,host,page,loc,prior,after,basis,limit in [
 ('F1','EFlag 2',55,'p. 46 · 1–2','Smoky quartz','Beryl on quartz','Surface growth','Qualifies relative order on this crystal.'),
 ('F2','EFlag 2',55,'p. 46 · 2–3','Smoky quartz and beryl','Partial dissolution of both','Corroded surfaces','Dissolution need not remove all earlier material.'),
 ('F3','EFlag 2',55,'p. 46 · 3–4','Corroded remnants','Colourless quartz','Overgrowth','New quartz records a new surface even if the species name repeats.'),
 ('F4','EFlag 2',55,'p. 46 · 4–5','Clear overgrowth','Muscovite, K-feldspar and tourmaline','First zone within clear quartz','No ordering among these three minerals.'),
 ('F5','EFlag 2',55,'p. 46 · 5–6','First clear growth zone','Second zone with K-feldspar, ilmenite, tourmaline, muscovite, zircon, helvite and allanite','Successive growth surfaces','The first three names in F4 recur. The source does not give an order within this set.'),
 ('F6','EFlag 2',56,'p. 47 · Fig. 26 and caption','Trails 1 and 2','Beryl','Petrographic constraint','Trail numbers are identifiers. The sequence in Fig. 27 uses a different order.'),
 ('F7','EFlag 2',58,'p. 49 · first paragraph','Beryl','Trails 8, 9 and 10','Petrographic constraint','No column explicitly marked trail 8 in analyses 195–212. Do not infer a missing analysis.'),
 ('F8','Other specimens',58,'pp. 47–49 · Fig. 26 and discussion','Beryl','Wolframite and monazite','Intergrowth · same stage inferred','No direction. The ore-stage bracket in EFlag 2 is interpretive. The proposed bismuth was not found here.'),
 ('F9','EFlag 7',55,'p. 46 · after Fig. 25','Fluid in other quartz crystals','Tourmaline, K-feldspar, albite and muscovite','Coexistence · no direction','Keep EFlag 7 and EFlag 2 separate. Only 213–217 explicitly say cogenetic with tourmaline here.'),
 ('W1','New Hope',59,'p. 50 · geology','Granite and overlying sediments','W-bearing quartz veins','Crosscutting veins','Does not locate the dump specimen within the open cut.'),
 ('W2','New Hope',59,'p. 50 · geology and Fig. 29','Main quartz–topaz greisenization','Interstitial wolframite','Inferred from texture','Do not use this to order the trails in Wolf 12.'),
 ('W3','Wolf 12',59,'p. 50 · Fluid Evolution','Brine','Vapour','Co-trapped phases on each of A and B','No direction within or between trails. Trail C has lower density and salinity than the brines. Its origin remains unresolved.')
 ]:
  rows.append(dict(key=key,host=host,page=page,locator=loc,first=prior,second=after,basis=basis,limit=limit))
 save('growth',rows)

def frik(original):
 ids=['2483','189414']
 if original:
  with Path('MED_export.csv').open(encoding='utf-8-sig',newline='')as fh:
   now={r['mindat_id']:set(r['MED_minerals_at_loc'].split(',')) for r in csv.DictReader(fh,delimiter='\t') if r['mindat_id']in ids}
 else:now={r['key']:set(r['names'].split('|'))for r in read('quarries')}
 rows=[]
 for i,k in enumerate(ids):
  t=next(r for r in read('members')if r['key']==k)
  assert fingerprint(sorted(now[k]))==next(r['list_hash']for r in read('flags')if r['key']==k)
  rows.append(dict(key=k,number=90+i,place=['Tuftane','Dauren'][i],x=[98,61][i],y=[270,240][i],row=t['row'],lat=t['lat'],lon=t['lon'],
   locator=['Three cuts west of Nedre Frikstad. Garnet noted.','Dyke on the hill north of Øvre Frikstad. No accessory minerals seen in this account.'][i],
   marks='1|2|3|5|6'+(''if i else '|8'),old='Microcline|Quartz|Plagioclase|Biotite|Muscovite'+(''if i else '|Garnet'),
   n=len(now[k]),names='|'.join(sorted(now[k])),shared='|'.join(sorted(set.intersection(*now.values()))),
   unique='|'.join(sorted(now[k]-now[ids[1-i]]))))
 save('quarries',rows)
 print('Frikstad',distance(rows[0]['lon'],rows[0]['lat'],rows[1]['lon'],rows[1]['lat']),math.hypot(37,30)*2000/279)
def grid():
 from pine import occ
 import gsnsw
 allrows=occ();points=[];comparisons=[];og={t['site']for t in table('NSW')if t['decision']=='mapped'}
 a=[r for r in table('Overprint-records')if r['candidate']=='L45']
 for code,match in [('162237','242916'),('162477','242944'),('162348','242915'),('160581',''),('200575',''),('160583',''),('161061',''),('160812','')]:
  row,t,(x,y)=allrows[code]
  r=next((r for r in a if r['code']==match),None)
  site='NSW-'+code
  points.append(dict(key=code,row=row,name=t['name'],commodity=t['commodity'],mine=t['mineName']or'',lon=x,lat=y,accuracy=t['positionalAccuracy'],method=t['observationMethod'],
    site=site if site in og else'',url=gsnsw.endpoint('occ',code),med=match,med_row=r['original_row']if match else'',med_name=r['name']if match else'',
    delta=distance(x,y,r['longitude'],r['latitude'])if match else'',med_lon=r['longitude']if match else'',med_lat=r['latitude']if match else''))
 for key,sample,page,e,n,checks,note in [
   ('Bingh','Bingh 1 and 2',166,365.1,6773.0,['162237','162348'],'The same grid is repeated for two stops roughly 200 m apart. No cassiterite or muscovite specified for these quartz specimens.'),
   ('Wolf','New Hope open cut',59,367.7,6762.8,['160581','200575','160583'],'Section 4.4.3 gives the open cut here. The occurrence groups multiple lodes. The separate NSW mine register uses James Mine.'),
   ('Wolf12','Wolf 12 · dump',169,376.7,6762.8,['160581','200575','160583'],'The specimen list reverses the last two digits before the decimal relative to p. 50. A likely transposition, uncorrected. Dump context precludes assigning a particular vein.'),
   ('EFlag','EFlag 2 · dump',168,364.5,6763.2,['161061','160812'],'The occurrence named Flagstone lodes east lies farther away than Flagstone lodes. Keep EFlag 2 separate from the tin samples prefixed Flag.')]:
  for epsg in (20256,20356,28356):
   tr=Transformer.from_crs(epsg,4326,always_xy=True)
   x,y=tr.transform(e*1000,n*1000)
   for ref in checks:
    r=next(t for t in points if t['key']==ref)
    comparisons.append(dict(key=key+'-'+str(epsg)+'-'+ref,sample=sample,group=key,page=page,e=e,n=n,epsg=epsg,lon=round(x,7),lat=round(y,7),ref=ref,metres=distance(x,y,r['lon'],r['lat']),note=note))
 save('survey',points);save('grid',comparisons)
def covers():
 # The fewest distinct MED lists needed to collect all five names.
 # A shortest witness is deterministic, not a proposed physical relationship.
 dpout=[]
 records=table('Overprint-records')
 db={t['key']:t for t in read('flags')}
 for win in read('areas'):
  if len(win['union'].split('|'))!=5:continue
  key=win['key']
  available={r['code']:r for r in records if r['candidate']==key and r['evidence']!='held'and r['source']=='MED'}
  best={frozenset():()}
  for code in sorted(available):
   s=frozenset(db[code]['terms'].split('|'))-{''}
   if not s:continue
   for prev,codes in list(best.items()):
    nxt=s|prev;q=codes+(code,)
    if nxt not in best or (len(q),q)<(len(best[nxt]),best[nxt]):best[nxt]=q
  needed=best[frozenset(marker)]
  assert (len(needed)==1)==(int(win['five'])>0)
  for code in needed:
   r=available[code]
   dpout.append(dict(key=key+'-'+code,area=key,minimum=len(needed),code=code,name=r['name'],row=r['original_row'],terms=db[code]['terms'],position=r['position'],atlas=r['atlas_id']))
 save('covers',dpout)
 print(Counter(t['area']for t in dpout))

counts={"areas":54,"members":104,"quarries":2,"survey":8,"growth":12,"groups":5,"analyses":49,"sites":8679,"common":108,"partial":69}
linked=dict(covers=20,links=249,grid=30,means=130,cells=1445,plans=8682,features=8462,roads=681)
def build(original=False):
 if original:make_ontario();check_coincident();plans();sources();grid()
 chemistry();growth();screen(original);frik(original);covers()
 assert len(read('pages'))==24 and len(read('sources'))==35
 assert len(placed())==8575 and len({(r['lon'],r['lat'])for r in placed()})==8566
 assert sum(r['ppm']!=''for r in read('cells'))==807 and len(read('blocks'))==8420
 assert sum(r['full']=='1'for r in read('members'))==9
 assert sum(r['in_mto']==r['in_oag']=='1'for r in read('common'))==20
 assert len({t['key']for t in read('plans')})==8682
 sites={r['key'] for r in read('sites')}
 parts=Counter(x['site']for x in read('features')if x['layer']=='23')
 assert set(parts)-sites=={'OAG-20578','OAG-603964','OAG-612781'}
 save('partial',[dict(key=k,count=n,parent=int(k in sites))for k,n in parts.items()])
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')}|{'aggregate':aggregate,'road':road})
 for k,n in (counts|linked).items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Lode.json',b)
 print('Lode',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Lode*')if p.suffix in ('.csv','.json')}==manifest['lode_audits']
 from study_pack import verify_register
 verify_register(root,'Lode')
 assert {k for k in rows if k.startswith(('OAG-','MTO-'))}=={t['site']for t in placed()}
 for t in placed():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and not r[4],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
