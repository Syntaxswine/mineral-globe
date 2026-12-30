"""Trace Bushveld and Great Dyke working outlines, parcels, and Copperbelt inclusions."""
from pathlib import Path
from collections import Counter,defaultdict
import re,io,csv,json,math,sys,zipfile
from yukon import blob,table,sha
d=Path('reef96')
root=Path('../..')
def read(k):return table('ReefMap-'+k)
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def urls():
 if '--write' in sys.argv and (d/'urls.json').exists():return get('urls')
 return {Path(t['file']).name:t['url']for t in read('sources')}
def save(k,rows):
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-ReefMap-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
PLACE={f'ZAF{i:04}':'SZU-'+str(n) for i,n in {41:3,126:5,130:37,213:12,214:5,216:8,217:18,218:13,298:37}.items()}
PLACE.update(ZWE0030='SZU-36',ZWE0031='SZU-41',ZWE0032='SZP-28')
def layer(k):
 import pyogrio,shapely as sh
 s='/vsizip/'+(d/'pg.zip').resolve().as_posix()+'/sir2010-5090-Q_gis/SEAF_'+k+'.shp'
 m,ids,g,cols=pyogrio.raw.read(s,return_fids=True)
 assert m['crs']=='EPSG:4326' and list(ids)==list(range(len(g)))
 return m,[dict(i=i+1,**dict(zip(m['fields'],v)))for i,v in enumerate(zip(*cols))],sh.from_wkb(g)
def wb(k):
 import openpyxl
 with zipfile.ZipFile(d/'pgc.zip')as z:
  return openpyxl.load_workbook(io.BytesIO(z.read(next(t for t in z.namelist()if t.endswith(k+'.xlsx')))),read_only=True,data_only=True)
def marker(s):
 import shapely as sh
 q=max(sh.get_parts(s),key=lambda p:p.area)
 p=sh.point_on_surface(q)
 assert s.contains(p)
 return p
def fixed(g):
 import shapely as sh
 h=sh.make_valid(g)
 alt=sh.make_valid(g,method='structure',keep_collapsed=False)
 assert all(sh.is_valid(h)) and all(sh.is_valid(alt))
 assert all(sh.equals(h,alt)) and max(abs(sh.area(h)/sh.area(g)-1))<1e-10
 return h
def survey():
 import veld,shapely as sh,pyproj
 za,provs=veld.geo()
 for s in [za,*provs.values()]:sh.prepare(s)
 geo=pyproj.Geod(ellps='WGS84')
 lease=layer('project_leases')
 geoms=fixed(lease[2]);tree=sh.STRtree(geoms)
 sites=[];joins=[];adj=[]
 for layerid,prefix in [('mine_workings','SZU'),('open_pits','SZP')]:
  m,a,g=layer(layerid)
  assert len(a)==(41 if prefix=='SZU' else 251)
  for t,raw,s in zip(a,g,fixed(g)):
   n=t['i'];key=prefix+'-'+str(n)
   p=marker(s)
   c='South Africa'if za.contains(s)else 'Zimbabwe'
   if c=='Zimbabwe':assert (prefix=='SZU'and n in (35,36,41))or(prefix=='SZP'and n in (28,29,30,31,230))
   sub=' | '.join(veld.which(p,provs)).replace('Nothern Cape','Northern Cape')
   area=abs(geo.geometry_area_perimeter(sh.orient_polygons(s))[0])
   note=sh.is_valid_reason(raw)
   title=t['Project'] or ''
   kind=t.get('Status','')
   ore=t.get('Orebody','')
   reason='';material='';name=title
   if ore:
    basis='Underground projection'
    name+=' · '+ore
    material='Platinum group elements'
   else:
    basis='Surface outline'
    if not title:name='Unnamed pit · USGS '+str(n)
    if kind.startswith('Area of overall reclamation -'):
     basis='Residual pit'
    elif not kind.startswith('Pit,'):
     reason='Residual pit uncertain'if '±'in kind else 'Reclaimed area only'if kind.startswith('Area')else 'Mine site only'
     name=title or 'USGS surface area '+str(n)
    if title=='Silica quarry':material='Silica'
   if not sh.is_valid(raw):assert note.startswith('Ring Self-intersection')
   source='SEAF_'+layerid+'.shp'
   sites.append(dict(key=key,site=''if reason else key,name=name,country=c,province=sub,basis=basis,commodity=material,
     project=title,orebody=ore,status=kind,hold=reason,reference=t['Short_ref'],file=source,ordinal=n,area_m2=t['Area_sq_m'],
     check_m2=round(area,2),raw=note,parts=sh.get_num_geometries(s),lon=p.x,lat=p.y))
   for j in sorted(tree.query(s,predicate='intersects')):
    v=lease[1][j]
    pct=100*s.intersection(geoms[j]).area/s.area
    if pct>0:
     joins.append(dict(key=key,lease=j+1,project=v['Project'],company=v['Company'],reference=v['Short_ref'],pct_xy=round(pct,6),inside=int(geoms[j].covers(p))))
   adj.append(s)
 save('areas',sites);save('leases',joins)
 cross=[]
 for i,s in enumerate(adj[:41]):
  for j,t in enumerate(adj[i+1:41],i+1):
   if not s.intersects(t):continue
   h=s.intersection(t)
   if h.area:
    cross.append(dict(a=sites[i]['key'],b=sites[j]['key'],reefA=sites[i]['orebody'],reefB=sites[j]['orebody'],
       same=int(sites[i]['project']==sites[j]['project']),xyA=round(100*h.area/s.area,6),xyB=round(100*h.area/t.area,6)))
 save('overlap',cross)
 print('areas',Counter((t['country'],t['basis'],t['hold'])for t in sites),len(joins),len(cross))
def portion(s):
 m=re.fullmatch(r'[^0-9]+?\s+\d+(?: (?!RE |OF |EN |PT |NO |TO )[A-Z]{2})?(?: PTN)? (\d+)',s)
 if m and 0<int(m[1])<100000:return int(m[1])
def parcels():
 import veld,shapely as sh,pyogrio,pyproj
 z={t['code']:t for t in table('Veld-land')if t['series']=='D1'and t['oid']}
 a=[r for r in table('Veld-directory')if r['kind']=='MINE OPENCAST'and r['decision']=='Land review'and r['matched']=='1'and ';'not in r['farms']]
 portions={r['code']:(z[r['code']]['key'][:-6],portion(r['farms'])) for r in a if portion(r['farms'])}
 keys=sorted(f'{k}{p:05}{v}' for k,p in set(portions.values())for v in (0,1))
 counts=Counter(portions.values());values=defaultdict(list)
 for i in range(0,len(keys),40):
  path=d/f'p{i}.json'
  data=get(f'p{i}')
  assert not data.get('exceededTransferLimit')
  info,_,gs,fields=pyogrio.raw.read(path)
  assert info['crs']=='EPSG:4326'and len(gs)==len(data['features'])
  shapes=dict(zip(fields[0],sh.from_wkb(gs)))
  assert len(shapes)==len(gs)
  for n,f in enumerate(data['features'],1):
   t=f['attributes'];k=t['PRCL_KEY'];geom=shapes.pop(t['OBJECTID'])
   assert k in keys[i:i+40]and int(k[-6:-1])==t['PORTION']
   values[k[:-6],t['PORTION']].append((path.name,n,t,geom))
 parents=veld.parceldata()
 za,_=veld.geo();sh.prepare(za)
 tran=pyproj.Transformer.from_crs(4326,6933,always_xy=True)
 box=tran.transform_bounds(16,-35,33,-22)
 _,fids,gs,_=pyogrio.raw.read('tmp/footprints.shp',return_fids=True,bbox=box)
 geoms=sh.from_wkb(gs);valid=sh.is_valid(geoms)
 geoms=geoms[valid];fids=fids[valid];tree=sh.STRtree(geoms)
 out=[];hits=[]
 for r in a:
  code=r['code']
  if code not in portions:continue
  p=portions[code];row=z[code];parent=parents.get(int(row['oid']))
  opts=values.get(p,[])
  note='';file=ordinal=lon=lat=area=inside=overlap='';t={}
  if len(opts)!=1:note='Multiple matching keys'if opts else 'Neither queried key returned'
  else:
   file,ordinal,t,g=opts[0]
   if t['WSTATUS']!='C':note='Other workflow code'
   elif not sh.is_valid(g) or parent is None:note='Unresolved geometry'
   else:
    poly=sh.transform(g,tran.transform,interleaved=False)
    area=round(poly.area/1e6,6);inside=round(100*g.intersection(parent).area/g.area,5)
    spans=[]
    for j in sorted(tree.query(poly,predicate='intersects')):
     h=poly.intersection(geoms[j])
     if h.area>=10000:
      hits.append(dict(code=code,footprint='TW-'+str(int(fids[j])+1),ha=round(h.area/10000,4)))
      spans.append(h)
    overlap=round(sh.union_all(spans).area/10000,5)
    if counts[p]>1:note='Directory codes share this portion'
    elif inside<99.9 or not za.covers(g):note='Parent or border check'
    elif g.geom_type!='Polygon'or g.interiors or area>40:note='Complex or broad portion'
    elif not spans:note='No individual footprint overlap of at least 1 ha'
    else:
     point=marker(g);lon,lat=point.x,point.y
     assert parent.covers(point)
  out.append(dict(code=code,site=''if note else 'ZAP-'+code,name=r['name'],commodity=r['commodity'],district=r['district_province'],row=r['row'],
   farms=r['farms'],parent=row['oid'],parent_key=row['key'],number=p[1],candidates=len(opts),oid=t.get('OBJECTID'),parcel_key=t.get('PRCL_KEY'),
   workflow=t.get('WSTATUS'),legal=t.get('LSTATUS'),file=file,ordinal=ordinal,km2=area,within_pct=inside,ha=overlap,hold=note,lon=lon,lat=lat,url=r['url']))
 print('portions',len(out),len(hits),Counter(t['hold']for t in out))
 save('portions',out);save('intersections',hits)
def register(put,links):
 u=urls()
 for t in read('areas'):
  if not t['site']:continue
  file='reef96/pg.zip';links[file]=u['pg.zip']
  note='USGS SIR 2010-5090-Q. Interior reference only. '
  note+=('Projection of mined ground, not a shaft.'if t['orebody']else t['status']+'. No pit contents inferred from a lease.')
  if t['raw']!='Valid Geometry':note+=' Original ring self-contact. Two validity repairs agree.'
  put(t['site'],t['key'].split('-')[0],float(t['lon']),float(t['lat']),t['country'],t['province'],t['name'],t['basis'],
   t['commodity'],'',t['orebody']or t['status'],u['us.html'],t['project']or t['status'],position=note,file=file,locator=t['file']+' · row '+t['ordinal']+' · '+t['reference'])
 for t in read('portions'):
  if not t['site']:continue
  file='reef96/'+t['file'];links[file]=u[t['file']]
  put(t['site'],'ZAP',float(t['lon']),float(t['lat']),'South Africa',t['district'],t['name'],'Farm portion',t['commodity'].replace('; ',' | ').title(),
   '','Opencast directory',t['url'],t['farms'],position='Cadastral label only. Mining land overlaps this portion. The operator of that footprint is unknown.',
   file=file,locator='D1 row '+t['row']+' · portion OBJECTID '+t['oid'])
# Section headers and continuations checked against the page images. Group codes
# are local to this review. An identical Flinc label can recur in another panel.
bands={
 232:[(0,'A','CBSqz3A','Lw')],
 233:[(0,'B','CBSqz3A','unlabelled'),(240,'C','NCGmq9d','Lc-w (±s)'),(298,'D','NCGmq9d','Lc'),(390,'E','NCGmq9e','Lc')],
 234:[(0,'F','Muf 7H-A','Lw±s±he-(n)')],
 235:[(0,'G','CBSqz7B-A','Lw-(n)'),(230,'H','CBSqz3A','Lw')],
 236:[(0,'I','NOP8B-A','Lw'),(235,'J','NS47b-A','Lw'),(320,'K','CBSqz3By','Lw-c'),(475,'L','CBSqz3A','Lw-c')],
 237:[(0,'L','CBSqz3A','Lw-c'),(164,'M','CHM7B-A','Lw-c'),(268,'N','CHM7B-A','+s'),(292,'O','NOP16A','Lw-c±s'),
      (324,'P','CBSqz3A','Lc-w (±s)'),(369,'Q','NOP16A','Lc-w (±s)'),(438,'R','CBSqz7B-A','Lm')],
 238:[(0,'R','CBSqz7B-A','Lm'),(160,'S','NOP8B-A','Vm'),(249,'T','NCGmq9d','Lc'),(420,'U','Muf 7H-A','Lw-s-(n)'),(490,'V','Muf 7H-A','he')],
 239:[(0,'V','Muf 7H-A','he'),(255,'W','NOP20A','Lw-s'),(299,'X','NOP16A','Lw-s-c'),(340,'Y','Muf 7D','Lw-s')]}
small='Na Ca Mn Fe Ba'.split()
wide='Na Mg K Co Cu Zn Sr Ag Pb Mn'.split()
def lines(pdf,n):
 words=pdf.pages[n-1].extract_words(x_tolerance=.65,y_tolerance=1.5)
 groups={}
 for t in sorted(words,key=lambda t:t['top']):
  y=round(t['top'],2)
  q=next((k for k in groups if abs(k-y)<1.6),y)
  groups.setdefault(q,[]).append(t)
 return [(k,sorted(v,key=lambda t:t['x0']))for k,v in groups.items()]
def elements(n):return small if n<235 else wide
def scan():
 import pdfplumber
 allrows=[];cells=[];summary=[]
 with pdfplumber.open(d/'zm.pdf')as pdf:
  for n,b in bands.items():
   narrow=n<235
   fields=elements(n)
   xs=[186,214,249,284,320,357,413,481,538,583,618,652,684,713]if narrow else [134,157,189,222,255,287,318,349,382,411,435,465,497,529,561,587,612,633,653,675,698,720,743,765]
   names=['r'+s for s in fields]+['sum','wt','salt','cations']+fields
   header=False
   for y,z in lines(pdf,n):
    if z[0]['text']=='Sample':
     assert [t['text']for t in z if t['text']in fields]==fields*2
     header=True
    tags=[t for t in z if 0<t['x0']-(146 if narrow else 98)<4 and re.fullmatch(r'\(\d+\)\w+',t['text'])]
    if not tags:continue
    assert header and len(tags)==1
    _,band,sample,kind=max(v for v in b if y>=v[0])
    site='Mufulira'if sample.startswith('Muf')else 'Chambishi'if sample.startswith('C')else 'Nkana'if sample.startswith('NS')else 'Nchanga'
    row=dict(id=len(allrows)+1,band=band,site=site,sample=sample,type=kind,flinc=tags[0]['text']+(' cont'if any(t['text']=='cont'for t in z)else ''),page=n,printed=n+45,top=y)
    fields_all=wide+['Ca','Fe','Ba']
    values=dict.fromkeys(['sum','wt','salt','cations']+['r'+s for s in fields_all]+fields_all,'')
    for t in z:
     if t['x0']<(170 if narrow else 128):continue
     x=(t['x0']+t['x1'])/2
     i=min(range(len(xs)),key=lambda j:abs(xs[j]-x))
     v=t['text'].replace(',','')
     assert not values[names[i]]and abs(xs[i]-x)<6 and re.fullmatch(r'\d+(?:\.\d+)?|vap',v),(n,y,x,names[i],t)
     values[names[i]]=v
     cells.append(dict(**row,field=names[i],raw=t['text'],left=round(t['x0'],3),right=round(t['x1'],3)))
    allrows.append(dict(**row,**values))
   assert header
  # Position in the printed summary. Restrict proposed comparisons to the
  # matching sample, panel and fluid class, retaining the author's original label.
  for n,codes in [(137,'LQXWB'),(144,'HJIGKLRSTA CDE'.replace(' ','')),(153,'UVYF')]:
   j=0
   for y,z in lines(pdf,n):
    words=[t['text']for t in z]
    if 'Mean'not in words:continue
    idx=words.index('Mean');s=words[idx+1:]
    band=codes[j];j+=1
    el=(small if band in 'ABCDEF'else wide[:-1]if n==153 else wide)
    keys=['r'+x for x in el]+['wt']+el
    if band=='F':keys.pop()
    assert len(s)==len(keys),(band,s,keys)
    for name,v,token in zip(keys,s,z[idx+1:]):
     summary.append(dict(page=n,table={137:'8.2',144:'8.3',153:'8.4'}[n],line=j,label=' '.join(words[:idx]),band=band,field=name,
       raw=v,top=y,left=round(token['x0'],3)))
   assert j==len(codes)
 print('flinc',len(allrows),len(cells),len(summary),Counter(t['band']for t in allrows))
 save('inclusions',allrows);save('cells',cells);save('summary',summary)
def sources():
 u=urls()
 files='pg.zip pgc.zip us.pdf us.html zm.pdf zm.json pt.json sa.json sa0.json terms.html lic.pdf meta.json'.split()
 files.extend(t[0]for t in searches())
 files.extend(f'p{i}.json'for i in range(0,281,40))
 out=[]
 for f in sorted(files):
  b=(d/f).read_bytes()
  out.append(dict(file='reef96/'+f,url=u[f],bytes=len(b),sha256=sha(b)))
 save('sources',out)
def delta(x):
 return 0.5*10**(-len(x.partition('.')[2]))
def chemistry():
 from statistics import mean
 a=read('inclusions');records=[];ratios=[];tests=[];labels=defaultdict(list)
 for t in a:labels[t['sample'],t['flinc']].append(t['id'])
 for t in a:
  weight=t['wt'];salt=t['salt'];cat=t['cations'];na=t['Na']
  numeric=bool(weight and weight!='vap')
  if numeric:
   assert abs(float(weight)*10000-float(salt))<1e-5 and abs(float(salt)*.394-float(cat))<1e-5,t
  else:assert all(not t[k]or not float(t[k]) for k in ('cations',*wide,'Ca','Ba','Fe'))
  el=elements(int(t['page']))
  ok=bool(numeric and na and t['rNa']and t['sum'])
  rsum=mass=back=gap=tol=lo=hi=''
  if ok:
   rw=[t['r'+k]for k in el if t['r'+k]]
   rsum=sum(map(float,rw))
   err=sum(delta(v)for v in rw[1:])
   lo=float(cat)/(rsum+err);hi=float(cat)/(rsum-err)
   mass=sum(float(t[k]or 0)for k in el)
   gap=round(mass-float(cat),6)
   tol=.5*sum(bool(t[k]and float(t[k]))for k in el)
   back=mass/(10000*.394)
   for k in el:
    v=t['r'+k];ppm=t[k]
    if not v or k=='Na':continue
    low=max(0,float(v)-delta(v))*(float(na)-.5)
    high=(float(v)+delta(v))*(float(na)+.5)
    verdict='missing ppm' if not ppm else 'consistent'if low<=float(ppm)+.5 and high>=float(ppm)-.5 else 'mismatch'
    ratios.append(dict(id=t['id'],element=k,ratio=v,ppm=ppm,low=low,high=high,verdict=verdict))
  status='unscaled'if not numeric else 'no ppm panel'if not ok else 'within rounding'if abs(gap)<=tol and lo<=float(na)+.5 and hi>=float(na)-.5 else 'check'
  records.append(dict(id=t['id'],state=status,duplicates=' '.join(k for k in labels[t['sample'],t['flinc']]if k!=t['id']),weight_sum=rsum,
    na_min=lo,na_max=hi,ppm_sum=mass,back_wt=back,difference_ppm=gap,rounding_ppm=tol))
 for s in read('summary'):
  field=s['field'];k=s['band'];x=s['raw'].replace(',','')
  rows=[t for t in a if t['band']==k]
  # L is the same visible label in two summaries. It is a lead only.
  def eligible(t):
   if not t[field] or t[field]=='vap':return False
   if field in small+wide:return float(t[field])>0 and float(t['cations']or 0)>0
   return True
  matched=[t for t in rows if eligible(t)]
  avg=mean(float(t[field])for t in matched)if matched else ''
  drift=allow=''
  if k=='L':verdict='ambiguous block'
  elif x=='-':verdict='no summary'
  elif not matched:verdict='no appendix values'
  else:
   drift=avg-float(x)
   allow=delta(x)+mean(delta(t[field]) for t in matched)
   verdict='within rounding'if abs(drift)<=allow+1e-10 else 'differs'
  tests.append(dict(**s,used=' '.join(t['id']for t in matched),n=len(matched),average=avg,drift=drift,allow=allow,verdict=verdict))
 save('balance',records);save('ratios',ratios);save('compare',tests)
 print('balance',Counter(t['state']for t in records),'ratios',len(ratios),Counter(t['verdict'] for t in ratios),'matches',Counter(t['verdict']for t in tests))
def maps():
 import shapely as sh
 out={}
 for k,b in (('mine_workings','SZU'),('open_pits','SZP')):
  _,aa,g=layer(k)
  # Render-only, ~12 m vertex tolerance. Never intersect these sketches.
  for t,f in zip(aa,sh.simplify(sh.make_valid(g),.00012)):
   out[b+'-'+str(t['i'])]=[[[round(x*1e5),round(y*1e5)] for x,y in ring.coords] for p in sh.get_parts(f)for ring in sh.get_rings(p)]
 blob(root/'Vugg-ReefMap-outlines.json',(json.dumps(out,separators=(',',':'))+'\n').encode())
def metal():
 w=wb('reserves')
 header,*rows=w.active.values
 assert len(rows)==96 and len(set(t[0]for t in rows))==96
 refs=list(wb('full_refs')['Full_refs'].values)[1:]
 # Limit to property and reef pairs. No assignment of reserves to a pit.
 keys={'UG2':'UG2 Chromitite','Merensky Reef':'Merensky Reef','Main Sulphide Zone (MSZ)':'Main Sulphide Zone'}
 aliases={'Kroondal Mine-Kroondal block':'Kroondal Project - Kroondal block Mine',
  'Kroondal Mine-Townlands block':'Kroondal Project - Townlands block Mine',
  'Mimosa Project-South Hill Mine':'Mimosa Project - South Hill Mine',
  'Crocodile River Project-Maroelabult Mine':'Crocodile River Project - Maroelabult Mine'}
 out=[]
 for i,r in enumerate(rows,2):
  v=dict(zip(header,r))
  short=v['CitationAbbrev'].strip()
  ref=[str(j)for j,t in enumerate(refs,2)if t[0]and t[0].strip()==short]
  matches=[t['key']for t in read('areas')if t['project']==aliases.get(r[2],r[2])and t['orebody']==keys.get(r[5])]
  out.append(dict(row=i,**v,full_rows=' '.join(ref),areas=' '.join(matches)))
 save('reserves',out)
 print('workbook',sum(bool(t['areas'])for t in out),sum(bool(t['full_rows'])for t in out))
def yearbook():
 flags={
 'ZAF0034':'Chromium working. A shared Kroondal name does not distinguish the chromite operation from the platinum blocks.',
 'ZAF0039':'Marikana has multiple project labels. Verify the operator and product rows before selecting a footprint.',
 'ZAF0040':'Pandora shares a polygon with part of Marikana. No partition of that area here.',
 'ZAF0125':'USGS gives Limpopo. The Kroondal block in the USGS geometry is in North West.',
 'ZAF0126':'Modikwa operation only. USGS also lists a PGM ID at the same operation.',
 'ZAF0214':'Modikwa PGM entry. Shared reference with the base-metal listing.',
 'ZAF0130':'Impala Rustenburg is represented by one of two mined reefs.',
 'ZAF0298':'Compare Impala Rustenburg at the same operation. This ID covers byproduct entries.',
 'ZAF0213':'The Kroondal block is one part of the platinum project. Townlands has a separate outline.',
 'ZAF0217':'An underground Union reference. A separate open pit and second reef also bear this name.',
 'ZWE0030':'Mimosa South Hill is a working within the operation.',
 'ZWE0031':'Unki East represents part of the Unki operation.',
 'ZWE0032':'One of four Ngezi pit outlines. It anchors the operation, not each product or pit.'}
 rows=[];sites={t['key']:t for t in read('areas')}
 for t in table('Yearbook'):
  f=t['facility']
  if f not in (PLACE.keys()|flags.keys()):continue
  s=PLACE.get(f,'')
  if s:assert sites[s]['site']and sites[s]['country']==t['country']
  rows.append(dict(entry=t['entry'],facility=f,row=t['record'],site=s,name=t['name'],place=t['place'],operator=t['operator'],commodity=t['commodity'],
   note=t['note'],review=flags.get(f,'Named operation and district fit. A single mapped reef represents the operation.'),url=t['source']))
 save('facilities',rows)
def sensitivity():
 from statistics import mean,median
 out=[]
 for k in 'UVY':
  for el in ['Cu','Co','K','Mg','Zn','Sr','Ag','Pb']:
   for field in [el,'r'+el]:
    a=[t for t in read('inclusions')if t['band']==k and t[field]!='']
    if not a:continue
    v=[float(t[field])for t in a]
    changes=[mean(v[:j]+v[j+1:])for j in range(len(v))]if len(v)>1 else []
    out.append(dict(band=k,sample=a[0]['sample'],label=a[0]['type'],field=field,n=len(v),ids=' '.join(t['id']for t in a),mean=mean(v),median=median(v),
     minimum=min(v),maximum=max(v),drop_low=min(changes)if changes else '',drop_high=max(changes)if changes else ''))
 save('sensitivity',out)
def growth():
 import pdfplumber
 # A caption and an Appendix II row can share a label even if a plot includes more than one ablation.
 points=[
 ('Chambishi',70,'Fig. 4.5a','', 'Pyrite → chalcopyrite and bornite','Fractured pyrite is replaced by two sulphides.','No relative order between the replacing minerals here.'),
 ('Chambishi',70,'Fig. 4.5a','', 'Bornite → covellite','Covellite rims surround bornite.','Local rim relation only.'),
 ('Chambishi',70,'CHM 8B · Fig. 4.5b','', 'Rounded pyrite → replacement','Both chalcopyrite and bornite occupy the earlier grains.','No bridge to a specific fluid trail.'),
 ('Chambishi',70,'Fig. 4.5c','', 'Broken pyrite → bornite infill','Bornite fills fractures in pyrite. Digenite occurs on the rim.','The panel gives no inclusion ID.'),
 ('Chambishi',70,'CHM 8ATS · Fig. 4.5d','', 'Intergrowth → digenite','Chalcopyrite and bornite appear coeval. Digenite borders the combined grain.','The first relationship is interpreted. The rim gives local order.'),
 ('Chambishi',140,'CBSqz3By(4)11 · Fig. 8.5','112','Quartz → secondary trail','Before and after images connect a secondary aqueous-carbonic inclusion in quartz to laser analysis.','Early orogenic interpretation in §8.3. Do not assign this fluid to the sulphide rims.'),
 ('Mufulira',92,'7 Shaft · sampling paragraph','','Contact → mineralized veins','Chalcopyrite, anhydrite and quartz veins cut the basement and contact. Two sampling levels are reported.','No single level assigned to a laser measurement.'),
 ('Mufulira',128,'§7.5.3','','Vein quartz → later fluid','Planes of inclusions are interpreted to postdate quartz. Very low melting temperatures permit more than one salt assemblage.','The regional description near 40 wt% cannot be assigned to every row.'),
 ('Mufulira',125,'MUF7H-A(1)1 · Fig. 7.16','35','Trapped hematite','Raman analysis identifies solid hematite in a quartz-hosted inclusion. The laser panel has no Fe/Na ratio and prints zero for Fe.','A solid may be trapped from outside. Neither its presence nor a blank ratio quantifies dissolved Fe.'),
 ('Mufulira',133,'Muf7D(1)5 · Fig. 8.2','204','Secondary planes · two openings','Ablation images and signals accompany the same label. The caption describes two openings in the trace.','Do not attribute both signal spikes to a single cavity.'),
 ('Mufulira',151,'§8.4 · lower C orebody','','Hematite and nitrogen','The author interprets hematite as trapped solids and identifies nitrogen in many vapour phases.','Table 8.1 calls this peak orogenic. Chapter 8.4 uses late orogenic.'),
 ('Nchanga',114,'NOP 16A-3 · Fig. 5.11','','Prismatic quartz and marginal trails','The author suggests primary inclusions in the centres and secondary inclusions at the edges.','Marginal inclusions were too small for reliable measurements. No individual row assignment.'),
 ('Konkola',118,'Fig. 5.14b–c','','Quartz → cracking and annealing','Trails cut a rounded quartz grain in conglomerate. Some inclusions leaked or changed shape.','No Konkola laser concentrations in this appendix.')]
 with pdfplumber.open(d/'zm.pdf')as pdf:
  out=[]
  for j,(site,page,locator,row,relation,note,caveat)in enumerate(points,1):
   t=pdf.pages[page-1].extract_text()
   if row:
    r=read('inclusions')[int(row)-1]
    norm=lambda s:re.sub(r'\s+','',s).lower()
    assert norm(r['sample']+r['flinc'])in norm(t)and r['site']==site
   out.append(dict(id=j,site=site,page=page,locator=locator,row=row,relation=relation,observation=note,limit=caveat,extracted_sha256=sha(t.encode())))
 save('growth',out)
def searches():
 return [(f'buk{k}'+(str(j)if j!=1 else '')+'.html',k,j,total)for k,total in [('place',68),('title',54),('name',31)]for j in range(1,math.ceil(total/20)+1)]
def catalogue():
 from lxml import html
 old={t['accession']:t for t in table('Namur-archive')}
 raw={};hits=[];trace=defaultdict(list)
 for file,part,page,total in searches():
  h=html.fromstring((d/file).read_bytes())
  assert f'Выбрано отчетов: {total}'in h.text_content()
  rows=h.xpath('//tr[count(td)>5]')
  assert len(rows)==min(20,total-20*(page-1))
  for j,tr in enumerate(rows,1):
   t=[' '.join(td.text_content().split())for td in tr.xpath('./td')]
   k,year=t[0].split('/',1)
   href=tr.xpath('.//a/@href')[0]
   v=dict(id=k,year=year,title=t[2],author=t[3],subject=t[4],mineral=t[5],place=t[6],url=href)
   assert k not in raw or raw[k]==v,(k,v)
   raw[k]=v;trace[k].append(part+' '+str(page)+' · '+str(j))
   hits.append(dict(id=k,file=file,page=page,ordinal=j,url=urls()[file],row_sha256=sha(json.dumps(t,ensure_ascii=False).encode())))
 assert all(sum(k0.startswith(key+' ')for k0 in marks)<=1 for marks in trace.values()for key in ('place','title','name'))
 notes={'300898':'D. O. Ontoev, IGEM. Preliminary work on selected Bukuka ore veins and vertical zoning from 1956 field material. Seek a sample list with 3/56. The suffix alone does not establish its date.',
 '146781':'Undated cartographic entry. Compare 146770 from the same organization before assigning a map date.',
 '146739':'Vein sampling results. No year or author here. Different district label. Seek a sample-to-working index.',
 '126407':'Explicit graphics, no year or author in this entry. Seek a key to numbered works.',
 '146770':'Maps for the reserves at 1 January 1931. Check later renumbering before applying a 1931 plan to 3/56.',
 '454528':'1937 survey bureau report, issued in 1938. Compare 147510 by Morozov. Check the annex lists before counting independent maps.',
 '147510':'Compare 454528. Same bureau year and author. Distinct accession numbers can represent related copies.',
 '305670':'1956 campaign. Compare 122104. Look for a survey tied to 3/56 and a working number.',
 '122104':'Compare 305670 before treating the two 1957 reports as independent evidence.',
 '309229':'1955 reserves. A plan here could constrain the later survey location, but cannot identify Buk-4.',
 '413952':'The catalogue year and the year in the title differ. Keep them separate.'}
 out=[]
 for k,t in sorted(raw.items(),key=lambda kv:int(kv[0])):
  linked=k in old
  out.append(dict(**t,hits=' | '.join(trace[k]),previous=old[k]['id']if linked else '',note=notes.get(k,old[k]['note']if linked else ''),
   status='Document request timed out'if k in ('126407','146770','454528','300898','146781','146739')else 'Catalogue only'))
 print('reports',len(hits),len(out),len(old.keys()&raw.keys()),old.keys()-raw.keys())
 save('archive',out);save('search',hits)
counts=dict(areas=292,archive=100,balance=212,cells=3013,compare=395,facilities=87,growth=13,inclusions=212,
 intersections=53,leases=180,overlap=18,portions=144,ratios=540,reserves=96,search=153,sensitivity=48,sources=29,summary=395)
def build(original=False):
 if original:
  sources();survey();parcels();maps();metal();yearbook();catalogue();scan();growth()
 chemistry();sensitivity()
 payload={}
 for k,n in counts.items():
  a=read(k);fields=list(a[0])
  assert len(a)==n,(k,n,len(a))
  if k not in ('cells','ratios','sources','summary'):
   payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 payload['outlines']=json.loads((root/'Vugg-ReefMap-outlines.json').read_bytes())
 assert set(payload['outlines'])=={t['key']for t in read('areas')}
 assert sum(bool(t['site']) for t in read('areas'))==255
 assert all(abs(float(t['area_m2'])/float(t['check_m2'])-1)<.00012 for t in read('areas'))
 assert sum(t['raw']!='Valid Geometry'for t in read('areas'))==21
 assert sum(bool(t['site'])for t in read('portions'))==32
 assert sum(bool(t['areas'])for t in read('reserves'))==54
 assert sum(bool(t['previous']) for t in read('archive'))==15
 assert next(t['author'] for t in read('archive')if t['id']=='300898').startswith('Онтоев')
 assert Counter(t['state']for t in read('balance'))=={'within rounding':129,'unscaled':74,'no ppm panel':9}
 assert all(t['verdict']=='consistent' for t in read('ratios'))
 assert Counter(t['verdict'] for t in read('compare'))=={'within rounding':243,'no appendix values':66,'ambiguous block':42,'no summary':33,'differs':11}
 a=read('inclusions')
 assert [(a[i-1]['flinc'],a[i-1]['sample'])for i in (35,112,204)]==[('(1)1','Muf 7H-A'),('(4)11','CBSqz3By'),('(1)5','Muf 7D')]
 assert a[34]['Fe']=='0'and not a[34]['rFe']and a[111]['Cu']=='82'and a[203]['Cu']=='181'
 assert [t['id']for t in a if t['band']=='V'and t['wt']!='24.00']==['189']and a[188]['wt']=='40.00'
 assert sum(bool(t['site'])for t in read('facilities'))==72 and {r['facility']:r['site'] for r in read('facilities')if r['site']}==PLACE
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-ReefMap.json',b)
 print('Southern African reefs and Copperbelt',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-ReefMap*')if p.suffix in ('.csv','.json')}==manifest['reefmap_audits']
 from study_pack import verify_register
 verify_register(root,'ReefMap')
 items=[t for t in read('areas')+read('portions')if t['site']]
 assert {k for k in rows if k.startswith(('SZU-','SZP-','ZAP-'))}=={t['site']for t in items}
 for t in items:
  r=rows[t['site']]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  com=t['commodity']if 'country'in t else t['commodity'].replace('; ',' | ').title()
  assert r[2:5]==[t['name'],t.get('country','South Africa'),com],(t['site'],r[2:5])
 book={t['entry']:t for t in table('Yearbook')}
 assert all(t['site']==book[t['entry']]['site']for t in read('facilities'))
def spatial_controls():
 """Test the 54 original windows independently of the atlas marker build."""
 import pyproj
 g=pyproj.Geod(ellps='WGS84')
 controls=[(t['site'],float(t['lon']),float(t['lat']))for t in read('areas')+read('portions') if t['site']]
 cases={t['tag']:(float(t['lon']),float(t['lat'])) for t in table('Overprint-cases')}
 listed={}
 for r in table('Overprint-records'):
  if r['evidence']!='listed':continue
  key=r['candidate'],r['position']
  pt=float(r['longitude']),float(r['latitude'])
  assert listed.setdefault(key,pt)==pt
 assert len(controls)==287 and len(cases)==54 and len(listed)==720 and len({p for k,p in listed})==575
 assert {k for k,p in listed}==set(cases)
 def closest(rows):
  return min((round(g.inv(x,y,a,b)[2]),k,site) for k,(x,y)in rows.items()for site,a,b in controls)
 center,point=closest(cases),closest(listed)
 assert center==(6279438,'L22','SZP-31')
 assert point==(6268381,('L22','82940'),'SZP-31')
 print('Nearest center and listed position in metres',center,point)

if __name__=='__main__':
 build('--sources'in sys.argv or '--write'in sys.argv)
 if '--distances'in sys.argv:spatial_controls()
