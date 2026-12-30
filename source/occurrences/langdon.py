"""Scheduled mining sites, BGS openings and evidence for the Pennine extracts."""
import csv, json, re, gzip, io, hashlib, sys, math
from collections import Counter, defaultdict
from pathlib import Path
root=Path('../..')
d=Path('fells87')
he='https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/ArcGIS/rest/services/National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer/6'
entry='https://historicengland.org.uk/listing/the-list/list-entry/'
north='https://webapps.bgs.ac.uk/Memoirs/docs/B01796.html'
credit='© Crown Copyright 2026. Contains Ordnance Survey data © Crown copyright and database right 2026. Released under OGL.'
def sha(b):return hashlib.sha256(b).hexdigest()
def table(name):
 with (root/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def read(name):return table('Langdon-'+name)
def save(name,rows):
 out=io.StringIO(newline='')
 w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 path=root/('Vugg-Langdon-'+name+'.csv')
 b=out.getvalue().encode('utf-8-sig')
 if '--write' in sys.argv:path.write_bytes(b)
 assert path.read_bytes()==b,path
def digest(path):return sha(Path(path).read_bytes())
def get(name):
 path=d/(name+'.json')
 if name=='urls' and not path.exists():
  return {Path(t['file']).name:t['url']for t in read('sources')if t['file'].startswith('fells87/')}
 return json.loads(path.read_bytes())
# Manually screened in ascending ListEntry order within the recorded 500, never apply a rank to a later service edition.
rx=r'\b(?:min(?:e|es|ing|eshafts?|eworkings?|epits?|ers?)|collier(?:y|ies)|quarr(?:y|ies|ying)|adits?|open ?cuts?|hush(?:es)?|shafts?|bell[ -]?pits?|rakes?|streamworks?|buddle[s]?|clay[ -]?pits?|tin[ -]?works?|iron[ -]?workings?|coal[ -]?pits?|lime[ -]?works?|chalk[ -]?pits?|open[ -]?works?|mine[ -]?works?|tinworkings?|hushing|stone[ -]?pits?|ore[ -]?works?|lead[ -]?works?|ore[ -]?dressing|mine[ -]?workings?|gravel[ -]?pits?|delves|wheal|tin|copper|lead|tinners?|ore|coal|ironstone|flint|china clay|zinc|arsenic|silver|slate|ochre|iron ore|barytes?|baryte|fluorspar|hushing|shaft mounds|sand[ -]?pits?|bauxite|stone working|stream[ -]works?|peat cuttings?|turf cuttings?|gold|quarried|salt works?|saltworks?|grimes graves|tin[ -]pits?|copperas|crown holes?|calamine|pitheads?|hushes|open[ -]pits?|levels?|day holes?|soughs?|quarrying|extraction|chert[ -]?pits?|coal[ -]?workings?)\b'
working='2 13 15 16 21 25 26 31 33 35 36 39 41 44 47 49 52 53 54 55 56 57 59 63 71 73 74 80 82 98 110 112 125 143 146 147 167 171 172 173 174 176 177 178 179 180 181 185 186 187 188 189 190 191 195 196 197 199 200 202 204 205 206 208 209 211 212 214 216 217 221 223 224 225 226 227 228 229 230 231 232 233 234 235 236 237 238 239 240 241 242 244 245 248 251 252 254 255 257 260 261 262 263 264 265 267 271 273 274 276 277 280 281 284 285 286 287 288 289 290 293 294 295 297 298 301 302 303 304 306 307 311 315 316 317 318 320 322 325 326 329 330 332 333 334 335 336 337 338 339 342 343 344 345 348 349 351 352 354 355 356 361 362 363 364 365 366 367 368 369 370 371 372 373 378 379 380 381 384 387 392 393 395 396 397 398 400 401 405 406 407 408 409 411 412 417 419 420 422 423 424 427 428 431 432 433 435 436 437 438 440 441 442 443 444 445 446 450 451 453 454 455 456 457 458 460 461 462 463 464 465 466 467 468 470 471 475 476 477 478 480 482 483 484 485 486 487 488 489 490 491 492 493 494 496 497 498'
context='4 9 17 18 19 20 28 29 43 48 61 67 72 75 76 77 78 79 81 115 128 136 137 138 139 140 141 169 170 175 194 201 207 215 218 219 220 222 246 247 253 256 269 270 272 278 279 291 292 299 300 305 310 312 313 319 321 323 324 327 331 340 341 353 357 358 359 375 376 382 385 388 389 390 394 399 402 404 410 413 414 415 416 426 429 430 434 439 447 448 449 452 459 472 473 474 481 500'
# Supplementary checks of the official narratives. Retain the section and attribution where HTML was only available through the web reader.
details={
 21:('Flint','English Heritage · History of Grime’s Graves · prehistoric mines','https://www.english-heritage.org.uk/visit/places/grimes-graves-prehistoric-flint-mine/history/'),
 48:('','Details · drainage portal serving lead mines, no face assigned',''),
 290:('Lead','Details · surviving narrow cuts in limestone',''),
 294:('Coal','Details · mine access and surface work',''),
 298:('Coal','Details · planned shaft grid, historical bell pit interpretation questioned',''),
 305:('','Details · dimensions favour a drainage tunnel. Processing stone nearby.',''),
 306:('Coal','Details · colliery shafts and transport remains in two areas',''),
 466:('Copper, Tin','Details · also named Chacewater or Great Wheal Busy',''),
 488:('Lead','Details · underground entrances at Booth Lee Pipes',''),
 491:('Lead','Summary · former lead workings. The site name alone could suggest coal.',''),
 492:('Lead','Summary · linear lead workings','')}
def goods(i,title):
 if i in details:return details[i][0]
 special={35:'Quern stone',44:'Quern stone',143:'Stone',202:'Coal',329:'Lead',362:'',387:'',409:'',437:'Lead'}
 if i in special:return special[i]
 terms=re.findall(r'\b(lead|haematite|copper|ironstone|iron|tin|arsenic|wolfram|tungsten|coal|fluorspar|gypsum|alabaster|graphite|calamine|hearthstone|flint|granite|limestone|alum)(?=\b|mines?\b|works?\b|workings?\b)',title.lower())
 return ', '.join(dict.fromkeys(k.capitalize()for k in terms))
# Use the original narrative grid only. Skip pre-existing exact cells and sites mentioned as unlocated or doubtful.
picks={
 135:('Groverake East Quarry','','Quarry section. Its name alone cannot locate a vein.'),
 894:('Trial cut east of North Grain','','Unsuccessful vein test near the ironstone quarry.'),
 895:('Bashamere North Level','','Only narrow fluorite strings reported.'),
 898:('Greencleugh dip shaft','','A trial with reported widening at depth.'),
 899:('Rookhopehead Mine','','Later level from the burn. Retain separately from the incline.'),
 900:('Frazer’s Hush incline','','Same 100 m square as the three AL96-10 rows. No specimen-level tie.'),
 903:('Groverake · Wallace’s Level','Ironstone','An earlier ironstone working at a higher level.'),
 904:('Groverake · Rake Level','','Adit from the yard.'),
 905:('Groverake · Drawing Shaft','','No. 1. The author places this in the hanging wall.'),
 906:('Groverake · Whimsey Shaft','','No. 2. Deeper than the Drawing Shaft in this account.'),
 1226:('Langdon Head · western adit','','Two adits reach three veins. Minerals on dumps cannot be assigned to either adit.'),
 1227:('Langdon Head · eastern adit','','Northward from the stream. Keep separate from Langdon Shop.'),
 1228:('Langdon · West End workings','Baryte','Small-scale baryte extraction reported with qualification. Opencuts and short levels.'),
 1229:('Langdon Shop Level','Lead','Access to several galena veins. Lead output is reported for the mine group.'),
 1232:('Harthope Burn · lower trial','','Vein test below the Great Limestone.'),
 1233:('Harthope Burn · upper trial','','Vein test above the Great Limestone.'),
 1430:('Settlingstones · Ellen pumping shaft','','Pumping access. Also called Old Pump Shaft in the structural discussion.'),
 1431:('Settlingstones · Winter’s Shaft','','Filled shaft near the end of the lead shoot.'),
 1432:('Grindon Hill · Dodsworth Shaft','','Older trial southwest of Frederick Shaft.'),
 1438:('Stonecroft shafts','','Group reference at the pumping shaft.'),
 1841:('Langdon Moss opencut','','Table 64, column 3. Loose iron ore at a cut beside the vein. Mineral recovery unknown.')}
def working_sources():
 urls=get('urls')
 f=['monuments','ids']+['page'+str(n)for n in range(11)]+['edition']+['geom'+str(n)for n in range(10)]+['last']
 return {**{'fells87/'+k+'.json':urls[k+'.json'] for k in f},'fells86/north.html':north}
def originals():
 import pyogrio,shapely as sh
 from britpits import grid
 info=get('monuments')
 assert info['copyrightText']==credit and info['editingInfo']==get('edition')['editingInfo']==get('last')['editingInfo']
 rows=[]
 for j in range(11):
  part=get('page'+str(j))
  assert bool(part.get('exceededTransferLimit'))==(j<10)
  rows.extend(r['attributes']for r in part['features'])
 assert len(rows)==len({r['ListEntry']for r in rows})==20007
 assert [r['OBJECTID']for r in rows]==sorted(get('ids')['objectIds'])
 matches={t['ListEntry']:t for t in rows if re.search(rx,t['Name'],re.I)}
 shapes={};pages={}
 for j in range(10):
  file='geom'+str(j)
  raw=get(file)
  assert raw['spatialReference']['wkid']==27700 and not raw.get('exceededTransferLimit')
  for ft in raw['features']:
   t=ft['attributes'];key=t['ListEntry']
   assert t==matches[key]and key not in pages
   pages[key]=file
  meta,_,wkb,fields=pyogrio.raw.read(d/(file+'.json'))
  assert meta['crs']=='EPSG:27700'
  for key,s in zip(fields[list(meta['fields']).index('ListEntry')],sh.from_wkb(wkb),strict=True):
   assert s.is_valid and s.area>0 and abs(s.area/(matches[key]['area_ha']*10000)-1)<.002
   shapes[key]=s
 assert len(matches)==len(shapes)==len(pages)==500
 # Decisions below are tied to reviewed titles in this exact order.
 roster=json.dumps([(int(k),matches[k]['Name'])for k in sorted(matches)],separators=(',',':')).encode()
 assert sha(roster)=='91990fc52604b364f5cbf581de55505dc3bdecbbf11b6041da47d25f0b29b10b'
 yes=set(map(int,working.split()));others=set(map(int,context.split()))
 assert not yes&others and len(yes)==257
 audit=[]
 for j,k in enumerate(sorted(matches),1):
  t=matches[k];s=shapes[k]
  e,n=t['Easting'],t['Northing']
  refs=re.findall(r'([A-Z]{2})\s*(\d{5})\s*(\d{5})',t['NGR'])
  assert refs and t['hyperlink'].rstrip('/')==entry+str(k)
  offsets=[math.hypot(e-x,n-y) for x,y in [grid(*r)for r in refs]]
  mapped=j in yes
  valid=s.contains(sh.Point(e,n))
  assert valid or j==481 and not mapped
  word=re.search(rx,t['Name'],re.I)[0]
  note=details.get(j,('','',''))
  audit.append(dict(rank=j,number=k,object_id=t['OBJECTID'],name=t['Name'],word=word,
    decision='Working'if mapped else 'Context'if j in others else 'Unrelated or landmark',
    site='HEM-'+str(k)if mapped else '',material=goods(j,t['Name'])if mapped else '',
    basis=note[1]or ('Designation title'if mapped else ''),source=note[2] or t['hyperlink'],
    references=t['NGR'],e=e,n=n,offset_m=round(min(offsets),3),inside=int(valid),parts=sh.get_num_geometries(s),
    published_ha=t['area_ha'],grid_area_m2=round(s.area,4),file=pages[k]+'.json'))
 save('monuments',audit)
 return shapes
def make_points():
 import pyproj
 to_geo=pyproj.Transformer.from_crs(27700,4326,always_xy=True)
 to_grid=pyproj.Transformer.from_crs(4326,27700,always_xy=True)
 points=[]
 def add(site,title,material,e,n,width,basis,locator,url,file):
  lon,lat=[round(v,7)for v in to_geo.transform(e,n)]
  a,b=to_grid.transform(lon,lat)
  assert math.hypot(a-e,b-n)<.1
  points.append(dict(site=site,name=title,material=material,e=e,n=n,grid_m=width,longitude=lon,latitude=lat,
                     basis=basis,locator=locator,url=url,file=file))
 for t in read('monuments'):
  if not t['site']:continue
  assert t['inside']=='1'
  k=t['number']
  add(t['site'],t['name'],t['material'],int(t['e']),int(t['n']),'',
      'Official point within a scheduled area. The area may span multiple workings and unrelated remains.',
      'Historic England · NHLE '+k+' · OBJECTID '+t['object_id'],entry+k,'fells87/'+t['file'])
 marks=table('Fells-memoirs')
 for j,(name,material,note) in picks.items():
  t=marks[j-1]
  assert t['number']==str(j) and t['volume']=='north' and not t['sites']
  w=int(t['width'])
  add('NPM-'+str(j),name,material,int(t['e'])+w//2,int(t['n'])+w//2,w,
      'Centre of '+str(w)+' m reference cell. '+note,'Dunham · northern memoir · mention '+str(j)+' · '+t['grid'],
      north+'#:~:text='+t['grid'].replace(' ','%20'),'fells86/north.html')
 assert len(points)==len({(r['e'],r['n'])for r in points})==278
 save('workings',points)
def register(put,links):
 links.update(working_sources())
 make_points()
 for t in read('workings'):
  site=t['site'];src=site[:3]
  products=t['material'].split(', ')
  put(site,src,float(t['longitude']),float(t['latitude']),'United Kingdom','England',t['name'],
      'Historic evidence',products[0],', '.join(products[1:]),
      'Scheduled area' if src=='HEM'else 'Historical survey',t['url'],t['material'],locator=t['locator'],
      file=t['file'],position=t['basis'])
from fractions import Fraction as F
from itertools import combinations
def ratios(t):
 return [F(t[k])/F(t['Na'])for k in ('Cl','K','Li','Br')]
def endpoints(vals,cx=F(5,2),ky=F(3,16)):
 q={i:ratios(r)for i,r in vals.items()}
 b={}
 for i,j in combinations(q,2):
  x,y=q[i][:2];u,v=q[j][:2]
  assert not (x==u==cx)
  if min(x,u)<=cx<=max(x,u):
   w=(u-cx)/(u-x);b[i,j]=w*y+(1-w)*v
 if not b:return ('no crossing',)
 return (min(b.values()),max(b.values()),min(b.values())<=ky<=max(b.values()),max(b,key=b.get))
def triples(v,cx,ky):
 q={i:ratios(r)for i,r in v.items()}
 def cross(x,y,u,v):return x*v-y*u
 for i,j,k in combinations(q,3):
  x,y=q[i][:2];p,r=q[j][:2];u,z=q[k][:2]
  det=cross(p-x,r-y,u-x,z-y)
  if not det:continue
  a=cross(cx-x,ky-y,u-x,z-y)/det
  b=cross(p-x,r-y,cx-x,ky-y)/det
  weights=1-a-b,a,b
  if min(weights)<0:continue
  keys=(i,j,k)
  got=[sum(q[m][n]*w for m,w in zip(keys,weights))for n in range(4)]
  assert got[:2]==[cx,ky]
  yield (got[2],got[3],keys,weights)
def chain(points):
 o=[]
 for v in points:
  while len(o)>1:
   (x,y),(u,w)=o[-2][:2],o[-1][:2]
   if (u-x)*(v[1]-y)>(w-y)*(v[0]-x):break
   o.pop()
  o.append(v)
 return o[:-1]
def boundary(a):
 b=sorted(a)
 return chain(b)+chain(reversed(b))
from itertools import product
def corners(v,kind):
 q={}
 for i,t in v.items():
  r=[t[k]for k in ('Cl','K','Na')]
  for j,signs in enumerate(product((-1,1),repeat=3)):
   def adjust(s):
    return F(1,2)*F(1,10)**(len(s.split('.')[1])if '.'in s else 0)if kind=='print' else F(s)*kind
   cl,k,na=[F(s)+sign*adjust(s)for s,sign in zip(r,signs)]
   q[i,j]=[cl/na,k/na]
 return q
def hull(q,target=F(5,2)):
 s=sorted((x,y,i)for i,(x,y)in q.items())
 def upper(s):
  h=[]
  for x,y,i in s:
   while len(h)>1:
    (a,b,_),(u,v,_)=h[-2:]
    if (u-a)*(y-b)<(v-b)*(x-a):break
    h.pop()
   h.append((x,y,i))
  return h
 h=upper(s)
 return max((y+(v-y)*(target-x)/(u-x),i,j)for (x,y,i),(u,v,j)in zip(h,h[1:])if x<=target<=u and x!=u)

# Test a closed section through the ratio cloud. Starting values belong to the pinned recipe.
def sample_sets():
 pts={i:t for i,t in enumerate(table('Pennines')[:47],1)}
 assert {t['study']for t in pts.values()}=={'PennineAlston'}
 audit={int(t['id']) for t in table('Fells-ratios')if t['eligible']=='1'}
 assert set(pts)-audit==set(range(23,36))
 al={k for k,t in pts.items() if t['sample'].upper().startswith('AL96')}
 assert set(pts)-al==set(range(31,36))
 full=set(pts);no_ba=set(range(38,48))
 for name,keys in [
  ('original',audit),('clean',audit-{45}),('cut',audit-{39,45}),
  ('al',al-{45}),('alCut',al-{39,45}),('alRaw',al-{39}),
  ('all',full-{45}),('other',full-{39,45}),('hold',full-{24,39,45}),
  ('noDorth',full-{31,32,39,45}),('without31',full-{31,39,45}),('without32',full-{32,39,45}),
  ('noBarite',full-no_ba),('quartz',full-audit),('pair',{31,32})]:
  yield name,{i:pts[i]for i in sorted(keys)}
def code(v):return ' '.join(str(x)for x in v)
def textval(v):return round(float(v),11)
def residual(p,a,b):
 return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def weights_for(p,ring):
 # Triangulate a convex ring. Produce an exact witness from at most three vertices.
 for i in range(1,len(ring)-1):
  a,b,c=ring[0],ring[i],ring[i+1]
  w=[residual(p,x,y)/residual(z,x,y)for x,y,z in ((b,c,a),(c,a,b),(a,b,c))]
  if min(w)<0:continue
  out=defaultdict(F)
  for point,l in zip([a,b,c],w):
   for key,t in zip(point[2],point[3]):out[key]+=t*l
  return {i:v for i,v in sorted(out.items()) if v}
 return {}
def sections():
 import fells_study as fs
 cx,ky=fs.model()
 assert (cx,ky)==(F(5,2),F(3,16))
 tests=[];vertices=[];witness=[]
 rings={}
 for mode,v in sample_sets():
  low,high,ok,span=endpoints(v,cx,ky)
  # An independent bound at displayed precision. Each row contributes the
  # corners of its concentration box, sharing one Na value in both ratios.
  possible=hull(corners(v,'print'),cx)[0]
  wider=hull(corners(v,F(1,100)),cx)[0]
  assert high<=possible and high<=wider
  pp=[];ring=[]
  if mode in ('clean','other','hold','al','quartz','noBarite'):
   pp=list(triples(v,cx,ky))
   ring=boundary(pp)
   rings[mode]=ring
   for num,(li,br,ids,ws) in enumerate(ring,1):
    assert min(residual(z,(li,br),ring[num%len(ring)])for z in pp)>=0
    vertices.append(dict(mode=mode,vertex=num,LiNa=textval(li),BrNa=textval(br),samples=code(ids),
                         sodium_weights=code(ws),exact_LiNa=str(li),exact_BrNa=str(br)))
  focus={39}if mode in ('clean','al')else {31,32}
  shares=[sum(w for k,w in zip(q[2],q[3])if k in focus)for q in pp]
  tests.append(dict(mode=mode,n=len(v),ids=code(v),low=textval(low),high=textval(high),reaches=int(ok),
                    at_high=code(span),print_upper=textval(possible),one_pct_upper=textval(wider),
                    triples=len(pp)if pp else '',vertices=len(ring)if ring else '',
                    share_ids=code(sorted(focus))if pp else '',minimum=textval(min(shares))if pp else '',
                    maximum=textval(max(shares))if pp else ''))
 assert [r['mode']for r in tests if not r['reaches']]==['cut','alCut','alRaw','noDorth','pair']
 assert tests[5]['print_upper']<float(ky)<tests[5]['one_pct_upper']
 assert tests[1]['triples']==252 and tests[7]['triples']==867
 # An exact separating edge in the withheld-West-Rigg comparison.
 def separate(u,v):
  for x,y in zip(u,u[1:]+u[:1]):
   if max(residual(z,x,y)for z in v)<0:return True
  return False
 assert separate(rings['clean'],rings['hold'])or separate(rings['hold'],rings['clean'])
 # Each marginal interval overlaps. A simple joint contrast separates the
 # printed-value sections only when the West Rigg quartz row is withheld.
 for j in (0,1):
  ranges=[(min(z[j]for z in rings[r]),max(z[j]for z in rings[r]))for r in ('clean','hold')]
  assert max(lo for lo,hi in ranges)<min(hi for lo,hi in ranges)
 def score(mode):
  return [(x-F(3,10)*y,j)for j,(x,y,*_)in enumerate(rings[mode],1)]
 lo=min(score('clean'))
 hi=max(score('hold'))
 assert lo==(F(132344767691,19337686496000),10)
 assert hi==(F(369524077,58982336000),8)
 assert hi[0]<F('0.00655')<lo[0]<max(score('other'))[0]

 for mode,v in sample_sets():
  if mode not in ('clean','other','hold'):continue
  for label,li,br,expected in [('common','0.0115','0.015',('clean','other')),
      ('langdon','0.016','0.011',('clean',)),('dorth','0.006','0.012',('other','hold')),('outside','0.005','0.005',())]:
   p=(F(li),F(br))
   w=weights_for(p,rings[mode])
   assert bool(w)==(mode in expected)
   if w:
    assert sum(w.values())==1
    assert tuple(sum(ratios(v[i])[j]*val for i,val in w.items())for j in range(4))==(cx,ky,*p)
   witness.append(dict(example=label,mode=mode,LiNa=li,BrNa=br,inside=int(bool(w)),samples=code(w),
       sodium_weights=code(w.values()),decimal_weights=code(map(textval,w.values()))))
 save('tests',tests);save('vertices',vertices);save('witness',witness)
 print(len(tests),'sets,',len(vertices),'mixing vertices and',len(witness),'witness checks')
def limits():
 limits={'Na':20,'K':20,'Li':.1,'Cl':25,'Br':1,'SO4':10}
 out=[]
 for i,r in enumerate(table('Pennines'),1):
  for key,limit in limits.items():
   if not r[key]:continue
   value=F(r[key])
   out.append(dict(id=i,locator=r['locator'],sample=r['sample'],host=r['host'],analyte=key,
     method='AES'if key in ('K','Na','Li')else 'IC',reported=r[key],unit='µg/kg',approx_ppb=limit,
     below=int(value<F(str(limit)))))
 assert len(out)==443 and [(r['id'],r['analyte'])for r in out if r['below']]==[(45,'K'),(45,'Br'),(67,'Br'),(68,'Br'),(72,'Br'),(73,'Br'),(80,'Br')]
 save('limits',out)
def ink(obs):
 import numpy as np
 for key,a,b in zip('Pb Cu Ag Sb Te Be Sn Mo Cd Mn Ti W Zn'.split(),
                 [191,240,294,345,397,446,496,549,600,702,808,859,908],
                 [190,237,292,340,390,441,491,544,594,698,799,847,897]):
  count=[]
  for i in range(14):
   x=172+int(161+96.5*i)
   y=214+round(a+(b-a)*i/13)
   roi=obs[y-32:y+6,x-32:x+32]<117
   active=roi.any(axis=0)
   count.append(int(active.sum()))
  yield key,count
def spectra(raw):
 # Visual reading of Fig. 2 with separate cross-check of interior ink. Unmarked means no stroke resolved.
 seen=['Pb Cu Ag Sb Te Be Sn Mo Mn Zn','Pb Cu Ag Sb Te Sn Mo Mn Zn','Pb Cu Ag Sb Te Sn Mo Cd Mn Zn',
       'Pb Cu Ag Sb Te Sn Cd Mn Ti','Pb Cu Ag Sb Te Be Sn Mo Mn Zn','Pb Cu Ag Sb Te Sn Mo Cd Mn Ti Zn',
       'Pb Cu Ag Sb Sn Mn','Pb Cu Ag Sb Te Be Sn Mn Ti W','Pb Cu Ag Sb Te Be Sn Mn Ti',
       'Pb Cu Ag Sb Te Sn Mo Mn Zn','Pb Cu Ag Sb Sn Cd Mn','Pb Cu Ag Sb Te Sn Mo',
       'Pb Cu Ag Sb Te Be Mo Mn Ti W Zn','Pb Cu Ag Sb Te Sn Mo Mn Ti Zn']
 trace=table('Bukuka-trace')[1:15]
 if raw:
  import numpy as np,subprocess,pypdfium2 as pdf
  from PIL import Image
  path='literature/kukulbey/ontoev64.pdf'
  assert {r['pdf_sha256']for r in trace}=={digest(path)}
  ppm=subprocess.check_output(['pdftoppm','-f','4','-l','4','-singlefile','-r','300','-gray',path],stderr=subprocess.DEVNULL)
  p=np.asarray(Image.open(io.BytesIO(ppm)))
  with pdf.PdfDocument(path)as book:
   q=np.asarray(book[3].render(scale=300/72,grayscale=True).to_pil())
  assert p.shape==q.shape==(3032,1962)
  cells=[]
  for (k,left),(l,right)in zip(ink(p),ink(q),strict=True):
   assert k==l
   for i,t in enumerate(trace):
    flag=k in seen[i].split()
    assert (left[i]>=20)==(right[i]>=20)==flag
    assert max(left[i],right[i])==0 or min(left[i],right[i])>=25
    cells.append(dict(column=i+1,sample=t['item'],group=t['evidence'],row=k,mark=int(flag),
        poppler_columns=left[i],pdfium_columns=right[i]))
  save('spectrum',cells)
 cells=read('spectrum')
 assert len(cells)==182 and sum(int(t['mark'])for t in cells)==128
 diffs=[]
 for i,(bits,t)in enumerate(zip(seen,trace,strict=True),1):
  col=[r for r in cells if r['column']==str(i)]
  assert len(col)==13 and {r['sample']for r in col}=={t['item']}
  assert ' '.join(r['row']for r in col if r['mark']=='1')==bits
  diff=[k for k in 'Pb Cu Ag Sb Te Be Sn Mo Cd Mn Ti W Zn'.split() if (k in bits.split())!=(k in seen[10].split())]
  diffs.append(dict(column=i,sample=t['item'],group=t['evidence'],marked=bits,vs11=code(diff),differences=len(diff)))
 assert [t['column']for t in diffs if t['differences']<=1]==[7,11]
 assert diffs[6]['vs11']=='Cd' and diffs[10]['sample']=='3/56'
 assert [r['table_row']for r in table('Kukulbey')if r['sample']=='Buk-4']==['13','14','15']
 save('pit',diffs)
def grid_check(shapes):
 import shapely as sh
 from britpits import grid
 # Direct intersection uses the full polygons, including multipart sections and holes.
 targets={int(t['number']):t for t in read('monuments')if t['site']}
 index=[]
 with gzip.open(root/'Vugg-BritPits.csv.gz','rt',encoding='utf-8-sig')as f:
  for r in csv.DictReader(f):
   if r['test_epsg']=='27700'and r['site']:index.append(r)
 pts=sh.points([(int(t['easting']),int(t['northing']))for t in index])
 tree=sh.STRtree(pts)
 overlaps=[]
 for k,t in targets.items():
  s=shapes[k]
  assert s.contains(sh.Point(int(t['e']),int(t['n'])))
  for j in sorted(tree.query(s,predicate='contains')):
   v=index[j]
   overlaps.append(dict(site=t['site'],reference=v['site'],name=v['name'],e=v['easting'],n=v['northing'],
                       margin_m=round(s.boundary.distance(pts[j]),4)))
 save('interiors',overlaps)
 sqs=[];diagrams={}
 import pyproj
 back=pyproj.Transformer.from_crs(4326,27700,always_xy=True)
 for r in read('workings'):
  if r['site'].startswith('HEM'):
   assert shapes[int(r['site'][4:])].contains(sh.Point(*back.transform(float(r['longitude']),float(r['latitude']))))
 for r in table('Fells-positions'):
  e,n=grid(*r['grid'].split())
  cell=sh.box(e,n,e+100,n+100)
  distance,k=min((shapes[key].distance(cell),key)for key in targets)
  hits=[key for key in targets if shapes[key].intersects(cell)]
  assert len(hits)<=1
  area=shapes[k].intersection(cell).area
  sqs.append(dict(id=r['id'],grid=r['grid'],e=e,n=n,nearest=targets[k]['site'],distance_m=round(distance,3),area_m2=round(area,3)))
  if distance<1000:
   # Diagram only. Intersect an 800 m window, simplify below one display pixel.
   local=shapes[k].intersection(sh.box(e-350,n-350,e+450,n+450)).simplify(1)
   polygons=[local] if local.geom_type=='Polygon'else list(getattr(local,'geoms',[]))
   coords=[]
   for poly in polygons:
    if poly.geom_type!='Polygon'or poly.is_empty:continue
    for ring in [poly.exterior,*poly.interiors]:
     coords.append([[round(x-e,1),round(y-n,1)]for x,y in ring.coords])
   if coords:diagrams[r['id']]=coords
 save('cells',sqs)
 print(len(overlaps),'interior pairs',len({r['site']for r in overlaps}),'areas,',sum(t['area_m2']>0 for t in sqs),'shared samples')
 assert {k:len(v)for k,v in diagrams.items()}
 return diagrams
# Cann & Banks (2001), printed p.190, Table 2. Public reader text only.
# Index by suffix, grid digits, host initials F Q C B S, optional salinity host and value.
transcript="""1 940292 F
2 953293 FQ
3 904313 F
4 901316 F
5 908393 FQC C 21-23
6 949466 FQ Q 16.5-18
7 895406 F
8 858411 FQ F 21.5-23.5
9 895442 FQ F 20-23
10 890443 F F 22-23
11 808456 F
12 810311 QB B 19-21
13 851336 FB
14 830322 B B 1.5-22
15 806342 B
16 815352 B
17 778418 FQ
19 787436 FQSBC
20 840227 B B 16-19
21 842682 B B 0.5-1.5
23 816317 B
24 934385 F
26 763225 F
27 995355 F
28 926389 F"""
def earlier():
 out=[]
 by=defaultdict(list)
 for j,t in enumerate(table('Pennines')[:47],1):
  by[t['sample'].upper().rstrip('*').split('/')[0]].append((j,t))
 for row in transcript.splitlines():
  num,xy,hosts,*sa=row.split()
  key='AL96-'+num
  ref='NY '+xy[:3]+' '+xy[3:]
  pairs=by[key]
  assert all(r['host'][0].upper()in hosts for _,r in pairs)
  note={'5':'The salinity column names calcite. The later quartz row prints a different easting.',
        '10':'No split into /p or /g. No band or inclusion assignment.',
        '13':'Two hosts, one label. Contact and relative timing unknown.',
        '14':'Check scan before using the lower endpoint. Text layer reads 1.5.',
        '21':'Grid disagreement. Low salinity is a lead, separate from the regional barite summary.',
        '24':'Later prose reverses the mine names on two pages.',
        '26':'Compare 2019 pages 17, 18 and 27.'}.get(num,'')
  out.append(dict(sample=key,grid=ref,hosts=hosts,salinity_host=sa[0]if sa else '',wt_pct=sa[1]if sa else '',
    ids=code(i for i,r in pairs),different_grid=code(i for i,r in pairs if r['grid']!=ref),note=note))
 assert len(out)==25 and [r['different_grid']for r in out if r['different_grid']]==['24','45']
 save('earlier',out)
def solid_data():
 import zipfile,xml.etree.ElementTree as ET
 tabs=ET.fromstring(zipfile.ZipFile('literature/orege1.docx').read('word/document.xml')).findall('.//{*}tbl')
 def cells(k):return [[''.join(x.text or ''for x in v.findall('.//{*}t'))for v in r.findall('./{*}tc')]for r in tabs[k-1].findall('./{*}tr')]
 pts=table('Pennines')
 for i,count in ((1,47),(2,38)):
  a=cells(i)
  for t in pts[:47] if i==1 else pts[47:]:
   row=a[int(t['locator'].split()[-1])-1]
   assert [r.strip()for r in row[3:8]]==[t[k]for k in ('Na','K','Li','Cl','Br')]
   if i==2:assert row[8].strip()==t['SO4']
 def find(k):
  return code(i for i,t in enumerate(pts,1)if t['host']=='fluorite' and t['sample'].upper().rstrip('*')==k.upper().replace(' ',''))
 rows=[]
 for k,number in ((5,4),(7,5)):
  a=cells(k)
  for j,label in enumerate(a[0][1:],1):
   for row,t in enumerate(a[1:],2):
    rows.append(dict(table=number,xml=k,tr=row,tc=j+1,sample=label,id_matches=find(label),field=t[0],
                     printed=t[j],unit='ratio' if row>=19 else 'mg/kg'))
 save('solids',rows)
 a=cells(9)
 save('isotopes',[dict(tr=j,sample=r[0],id_matches=find(r[0]),Nd=r[1],Sr=r[2],Nd143_144=r[3],Nd2s=r[4],
                 Sr87_86=r[5],Sr2s=r[6])for j,r in enumerate(a[2:12],3)])
def passages():
 from lxml import html
 import pypdfium2 as pdf
 tree=html.fromstring(Path('fells86/north.html').read_bytes())
 ps=[' '.join(t.text_content().split())for t in tree.xpath('//p')]
 a=[
 ('north',1659,'Langdon · access','A crosscut connects Shop Level to the intersection of West End and North Slit. That engineering connection cannot establish mineral contact.'),
 ('north',1659,'Langdon · lateral variation','Baryte is reported in West End and south of Moss. The central galena veins have purple and amber fluorite. There is no dated host sequence for AL96-13.'),
 ('north',1659,'Langdon · possible replacement','The author infers earlier carbonate replacement of limestone from limonite at the Moss outcrop. This interpretation has no sample key.'),
 ('north',1659,'Langdon · plan only','The memoir could not locate the planned portal NY 8506 3327 and questions whether the level was driven. Neither the portal nor the intended connection becomes a point.'),
 ('north',1832,'Settlingstones · replacement','Platy pseudomorphs and surviving sulphide bands support baryte before witherite near the cross vein. No link to the dissolved contents of AL96-21.'),
 ('north',1832,'Settlingstones · fault motion','Dragged mineralization and slickensides indicate movement after at least part of the fill. This statement concerns the Grindon cross vein.'),
 ('north',971,'Great Sulphur Vein · replacement','Dunham describes widespread quartz replacement of several rock types. This is regional context for the GSV labels.'),
 ('north',978,'Sir John’s Mine · fractures','Fractures cut a silicified replacement breccia. A separate bedded zone is interpreted as replaced limestone. Neither observation identifies Dorth growth bands.'),
 ('penn',10,'Bulk extraction · precision','Approximate K and Br limits are 20 and 1 ppb. The precision statement concerns repeat readings of the same extracts. It supplies no error model for geological mixtures.'),
 ('penn',13,'Barite · stretching','The authors flag stretching in barite. The individual extract has no measured trapping age.'),
 ('penn',15,'Alston · different groups','Similar halogen ratios in quartz and barite do not establish a single fluid parcel or a trapping sequence.'),
 ('penn',17,'Conflicting names · first passage','This passage labels AL96-24 Hilton and AL96-26 Cambokeels, reversing the assignments in ESM 1.'),
 ('penn',18,'Conflicting names · second passage','The two names remain reversed against ESM 1. Keep the Eu anomalies attached to the column labels.'),
 ('penn',27,'Conflicting names · third passage','The discussion pairs the shortened codes AL-24 and AL-26 with Cambokeels and Hilton, consistent with the supplement.'),
 ('ont',4,'Bukuka · mineral sequence','Ontoev places third-generation bismuthinite after pyrrhotite and before chalcopyrite. This sequence is not assigned to column 11.')]
 out=[]
 for source,j,title,note in a:
  if source=='north':t=ps[j-1]
  else:
   with pdf.PdfDocument('literature/'+('pennine19.pdf'if source=='penn'else 'kukulbey/ontoev64.pdf'))as book:
    t=' '.join(book[j-1].get_textpage().get_text_range().split())
  out.append(dict(source=source,locator=j,title=title,reading=note,sha256=sha(t.encode())))
 save('passages',out)
 # The third column of Table 64 describes loose iron ore beside the vein.
 tables=tree.xpath('//table')
 target=next(t for t in tables if '62.91'in t.text_content())
 assert 'Langdon Moss Vein' in ' '.join(target.xpath('following-sibling::ul')[0].text_content().split())
 assay=[]
 for i,r in enumerate(target.xpath('.//tr'),1):
  cols=[' '.join(c.text_content().split())for c in r.xpath('./th|./td')]
  if len(cols)==4 and cols[1] not in ('1',''):assay.append(dict(tr=i,field=cols[0],head=cols[1],botany=cols[2],moss=cols[3]))
 assert len(assay)==9 and assay[0]['moss']=='62.91',assay
 save('iron',assay)
def files():
 urls=working_sources()
 a=get('urls')
 for name in ('cann.json','buk19.pdf','tyne.pdf'):urls['fells87/'+name]=a[name]
 urls.update({t['file']:t['url']for t in table('Fells-sources') if t['file']in ('literature/pennine19.pdf','literature/orege1.docx')})
 urls['literature/kukulbey/ontoev64.pdf']=table('Bukuka-trace')[0]['page_url'].split('#')[0]
 assert digest('fells87/buk19.pdf')==table('Moldova-bukuka')[0]['alternate']
 assert get('cann')['message']['DOI'].lower()=='10.1144/pygs.53.3.187'
 save('sources',[dict(file=f,bytes=Path(f).stat().st_size,sha256=digest(f),url=url)for f,url in urls.items()])
def build(raw=False):
 if raw:
  files();make=originals();solid_data();passages()
  windows=grid_check(make)
  p=root/'Vugg-Langdon-windows.json'
  b=(json.dumps(windows,separators=(',',':'))+'\n').encode()
  if '--write'in sys.argv:p.write_bytes(b)
  assert b==p.read_bytes()
 else:windows=json.loads((root/'Vugg-Langdon-windows.json').read_bytes())
 make_points();limits();earlier();spectra(raw);sections()
 pts=read('workings')
 mons=read('monuments')
 assert Counter(t['decision']for t in mons)=={'Working':257,'Context':98,'Unrelated or landmark':145}
 assert {t['site']for t in mons if t['site']}=={t['site']for t in pts if t['site'].startswith('HEM')}
 assert sum(int(t['inside'])for t in mons)==499
 cells=read('cells')
 assert len(cells)==85 and sum(float(r['area_m2'])>0 for r in cells)==14
 assert len(read('interiors'))==663
 assert len(read('solids'))==480 and len(read('isotopes'))==10
 assert len(read('passages'))==15 and len(read('iron'))==9
 assert len(read('limits'))==443
 data={k:read(k) for k in ('tests','witness','vertices','cells','earlier','passages','pit','iron','isotopes')}
 def cut(r,keys):return {k:r[k]for k in keys.split()}
 data.update(windows=windows,credit=credit,earlierURL='https://doi.org/10.1144/pygs.53.3.187',north=north,
  he=he,entry=entry,ont=table('Bukuka-trace')[1]['page_url'],
  redina=next(t['table_url']for t in table('Kukulbey')if t['sample']=='Buk-4'),
  buk=[cut(r,'table_row timing phase wt_pct_NaCl_eq Th_C Raman_gas')for r in table('Kukulbey')if r['sample']=='Buk-4'],
  limits=[t for t in read('limits')if t['below']=='1'],li=[t['Li']for t in table('Pennines')],
  workings=[t for t in pts if t['site'].startswith('NPM')],
  solids=[cut(r,'table tr tc sample id_matches field printed unit') for r in read('solids')],
  interior=[cut(r,'site reference name margin_m') for r in read('interiors')],
  monuments=[cut(t,'number name decision site material basis source references e n offset_m inside parts published_ha')for t in mons])
 target=root/'Vugg-Langdon.json'
 b=(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 if '--write'in sys.argv:target.write_bytes(b)
 assert target.read_bytes()==b
 print('Checked',len(pts),'working records,',len(windows),'cell diagrams, 182 plate cells and',len(b),'reader bytes')
 return data
def verify(data,rows,manifest,original):
 result=build(original)
 assert {p.name:digest(p) for p in root.glob('Vugg-Langdon*')if p.suffix in ('.csv','.json')}==manifest['langdon_audits']
 assert (root/'index.html').read_bytes().count((root/'Vugg-Langdon.json').read_bytes().strip())==1
 mapped={k for k in rows if k.startswith(('HEM-','NPM-'))}
 assert mapped=={t['site']for t in read('workings')}
 for t in read('workings'):
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'United Kingdom']==r[2:4]
  assert t['material']==', '.join(v for v in r[4:6]if v)
 assert all(t['site']in rows and t['reference']in rows for t in result['interior'])
 assert {t['site']for t in result['monuments'] if t['site']}=={k for k in mapped if k.startswith('HEM-')}
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
