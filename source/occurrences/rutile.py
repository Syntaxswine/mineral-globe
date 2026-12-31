"""Atlas of Namibia, Uganda facility checks and mineral evidence. See Vugg-Rutile.md."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,io,json,hashlib,math,re,sys,zipfile,subprocess
from yukon import table,sha,blob
from ghat import distance
from rift import spatial
root=Path('../..')
d=Path('lode114')
def read(k):return table('Rutile-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Rutile-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return json.loads((d/'urls.json').read_bytes())if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join(str(s).split())if s is not None else ''
def fingerprint(a):return sha(json.dumps(a,separators=(',',':'),ensure_ascii=False,default=str).encode())
PLACE={'UGA0039':'AFR-UGA011','UGA0040':'AFR-UGA010','NAM0008':'AFR-NAM001','NAM0018':'AFR-NAM023','NAM0021':'AFR-NAM017','NAM0024':'AFR-NAM026'}
import pyogrio,shapely as sh
def reader(k,p):
 z=zipfile.ZipFile(d/(k+'.zip'))
 f=next(t for t in z.namelist()if t.endswith('.shp') and p in t)
 import pyogrio.raw as raw
 info,ids,geom,attrs=raw.read('/vsizip/'+str((d/(k+'.zip')).resolve()).replace(chr(92),'/')+'/'+f,return_fids=True)
 return info,ids,sh.from_wkb(geom),[dict(zip(info['fields'],r)) for r in zip(*attrs)]

from pyproj import Geod,Transformer
geod=Geod(ellps='WGS84')
def areas():
 i,ids,g,rows=reader('n22','mines.shp')
 assert 'WGS_1984'in i['crs']and list(ids)==list(range(67))and all(sh.is_valid(g))
 out=[]
 for fid,a,t in zip(ids,g,rows):
  assert t['AreaUnit']=='Hectares' and t['Name']=='ML-'+t['Code']and t['Type']=='Mining Licence' and t['StatusGrp']=='Active'
  pt=a.representative_point()
  x,y=round(pt.x,8),round(pt.y,8)
  assert a.contains(sh.Point(x,y))
  ha=abs(geod.geometry_area_perimeter(a)[0])/1e4
  party=clean(t['Parties_Ne'])
  flag=clean(t['active_l12'])
  label='Care and maintenance'if flag=='on care and maintenance'else 'Atlas mining area'
  out.append(dict(key='NMA-'+t['Code'],fid=fid,ml=t['Name'],name=party+' · '+t['Name'],country='Namibia',party=party,
   commodities=t['Commoditie'],codes=t['Commodit_1'],districts=clean(t['MapRef']),status=t['Status'],operation=flag,label=label,
   granted=t['DteGranted'],expires=t['DteExpires'],ha=t['AreaValue'],computed_ha=round(ha,3),ratio=round(ha/float(t['AreaValue']),5),
   lon=x,lat=y,hold=''if flag else 'Activity field blank',row_hash=fingerprint(t),wkb_sha256=sha(a.wkb)))
 spatial(out)
 print('Namibia',Counter(t['hold']for t in out),Counter(t['operation']for t in out if t['site']))
 save('sites',out)
def placed():return [t for t in read('sites')if t['site']]
def register(put,links):
 paths=urls()
 for key in ('mining.html','n22.zip','nd.html','nm.html'):
  links['lode114/'+key]=paths[key]
 for t in placed():
  put(t['site'],'NMA',float(t['lon']),float(t['lat']),t['country'],'',t['name'],t['label']+' · 2020',t['commodities'],'','Mining area',paths['mining.html'],t['commodities'],
      file='lode114/n22.zip',position='Licence polygon interior · working location unresolved',locator='Active mines.shp · FID '+t['fid']+' · '+t['ml'],dated='Atlas of Namibia · map 8.14 · compiled 2020')

def extract():
 import pdfplumber
 rows=[];bars=[]
 with pdfplumber.open(d/'otja.pdf',pages=[48,72,73,74,75]) as pdf:
  for pg in pdf.pages:
   p=pg.page_number
   if p==48:
    # Vector endpoints are page points from the left. No durations are given.
    minerals='Quartz Quartz Albite Chlorite Calcite Amphibole Biotite Garnet Magnetite Pyrrhotite Chalcopyrite Pyrite Gold'.split()
    lines=sorted(pg.lines,key=lambda x:(round(x['top']/3),x['x0']))
    assert len(lines)==len(minerals)
    for j,(k,line)in enumerate(zip(minerals,lines)):
     bars.append(dict(key=k+(str(j+1)if j<2 else ''),mineral=k,start=round(line['x0'],2),end=round(line['x1'],2),top=round(line['top'],2),page=p))
    assert bars[0]['end']<bars[1]['start'] and bars[0]['start']<bars[1]['start']
    continue
   fields={72:'setting um vap ice th mode halite nacl density',73:'um vap ice melt hom mode_co2 cla th mode',74:'setting um vap melt hom mode_co2 co2 ch4 density'}
   fields={k:'chip fi phase type '+v for k,v in fields.items()}
   f=fields[min(p,74)].split()
   cols=list(dict.fromkeys(' '.join(fields.values()).split()))
   for n,row in enumerate(pg.extract_tables()[0][int(p!=75):],1):
    assert len(row)==len(f)==13
    t={k:''for k in cols};t.update(zip(f,row))
    hidden=''
    if p==73:
     # PDF has clipped second lines in Petro. Rendered T7 shows blank rows 10,12,13,14.
     bits=t['type'].split()
     t['type']=bits.pop(0)if bits and bits[0].lower()in ('primary','secondary')else ''
     hidden=' '.join(bits)
     assert (not t['type'])==(n in [10,12,13,14])
    key=t['chip'].replace(' ','')+'-'+t['fi']
    limit={'OTC239a-11':'Conflict · Fig. 5-7F caption calls this a secondary trail. Table 7 says primary. Excluded from timing comparisons.',
           'OTU322b-5':'Fig. 5-8E also calls this LV inclusion secondary.',
           'OTC239d-32':'Table 8 reports LV and 10% vapour among mostly monophase rows. Keep the printed entry.',
           'OTC239f-50':'Th CO₂ −59.1 °C falls below the lower bound in the paragraph above Table 8. Check original log.',
           'OTC239f-49':'No size or Tm CO₂ reported.'}.get(key,'')
    if not t['type']:limit='Blank timing cell in rendered Table 7. No timing assigned.'
    if t['halite'] and t['th'] and float(t['halite'])>float(t['th']):
     limit='Halite dissolves above the listed Th. Do not treat Th alone as disappearance of the last phase.'
    if t['co2']:assert abs(float(t['co2'])+float(t['ch4'])-1)<1e-6
    rows.append(dict(key=key,page=p,table=min(p-66,8),row=n,family={72:'Aqueous',73:'Aqueous–carbonic',74:'Carbonic'}[min(p,74)],**t,clipped=hidden,limit=limit,cell_hash=fingerprint(row)))
 print('Inclusions',len(rows),len(set(r['key'] for r in rows)),Counter(r['family']for r in rows),Counter(r['type'].lower()for r in rows))
 save('inclusions',rows);save('growth',bars)
def salinity():
 out=[]
 for t in read('inclusions'):
  if t['table']!='6':continue
  ice=bool(t['ice'])
  theta=abs(float(t['ice']))if ice else float(t['halite'])/100
  coeff=[0,1.78,-.0442,.000557]if ice else [26.242,.4928,1.42,-.223,.04129,.006295,-.001967,.0001112]
  def calc(q):return sum(c*q**j for j,c in enumerate(coeff))
  result=calc(theta)
  shift=.05 if ice else .005
  val=t['nacl']
  diff=result-float(val)if val else None
  test='Source blank'if not val else 'Same tenth'if round(result,1)==float(val)else 'Rounding possible'if calc(theta-shift)-.05<=float(val)<=calc(theta+shift)+.05 else 'Check log'
  out.append(dict(key=t['key'],equation='3.1'if ice else '3.2',theta=theta,signed_result=round(calc(-theta),4)if ice else '',derived=round(result,4),published=val,delta=round(diff,4)if val else '',test=test))
 save('salinity',out)
 print('Salinity',Counter(t['test']for t in out))
def uganda():
 import pdfplumber
 rows=[]
 with pdfplumber.open(d/'ue23.pdf',pages=range(220,235))as pdf:
  for page in pdf.pages:
   y=sorted({e['top'] for e in page.horizontal_edges if e['x0']<71.9 and 26<e['width']<28})
   tab=page.extract_table({'horizontal_strategy':'explicit','vertical_strategy':'explicit','explicit_horizontal_lines':y,'explicit_vertical_lines':[71,98,171,260,362,421,482,795]})
   assert tab[0][0]=='#'
   for a in tab[1:]:
    n,code,owner,goods,start,end,area=map(clean,a)
    if not n:
     assert page.page_number==232 and goods=='PGM, Platinum, Precious Metals' and rows[-1]['code']=='RL00199'
     rows[-1]['goods']+=' '+goods
     rows[-1]['continuation_hash']=fingerprint(a)
     continue
    assert n==str(len(rows)+1),(n,len(rows),a,page.page_number)
    kind=re.match('[A-Z]+',code)[0]
    assert all(re.fullmatch(r'\d\d/\d\d/\d{4}',j)for j in (start,end)) and goods and area,(n,a)
    rows.append(dict(key='UG-'+n,serial=n,page=page.page_number,code=code,kind=kind,company=owner if kind=='ML'else '',goods=goods,grant=start,expiry=end,area=area,row_hash=fingerprint(a),continuation_hash=''))
 print('Uganda',Counter(r['kind']for r in rows),len(set(r['code']for r in rows)))
 save('uganda',rows)
def zones():
 info,ids,geoms,rows=reader('nm26','')
 assert info['crs']=='EPSG:32733' and len(rows)==16577
 by=defaultdict(list)
 for n,t,a in zip(ids,rows,geoms):by[t['Type'],t['Name']].append((n,t,a))
 project=Transformer.from_crs(4326,32733,always_xy=True).transform
 def transform(fn,geom):return sh.transform(geom,fn,interleaved=False)
 afr=[r for r in table('Kafubu-africa') if r['ref'].startswith('AFR-NAM')]
 refs={r['ref']:(r['name'],sh.Point(float(r['lon']),float(r['lat']))) for r in afr}
 for part,file in [('zones','mines.shp'),('claims','claims')]:
  out=[]
  info,ids,shapes,rows=reader('n22',file)
  for n,t,a in zip(ids,rows,shapes):
   key=t['Name']
   old=transform(project,a)
   matched=by[t['Type'],key]
   pts={k:transform(project,p)for k,(_,p)in refs.items() if a.covers(p)}
   union=sh.union_all([b for j,u,b in matched])if matched and part=='zones'else None
   for j,u,b in matched or [('',{},None)]:
    r=dict(key=key+'-'+str(j),code=key,fid=n,codes=clean(t['Commodit_1']),count=len(matched),later_fid=j,group=u.get('StatusGrp',''),status=u.get('Status',''),inside='',gap_m='',old_hash=fingerprint(t),later_hash=fingerprint(u)if u else '',later_shape=sha(b.wkb)if u else '')
    if u:
     assert b.is_valid and b.area>0
     r.update(inside=int(b.covers(old.representative_point())),gap_m=round(b.distance(old.representative_point()),2))
    if part=='zones':
     x,y,X,Y=old.bounds
     s=min(296/(X-x),162/(Y-y))
     def pos(xx,yy):return [round(162+s*(xx-(X+x)/2),1),round(93-s*(yy-(Y+y)/2),1)]
     def ring(q):return 'M'+' '.join(','.join(map(str,pos(*xy)))for xy in q.coords)+'Z'
     path=''.join(ring(q)for z in sh.get_parts(old.simplify(.18/s)) for q in [z.exterior,*z.interiors])
     dots='|'.join(','.join([k,*map(str,pos(p.x,p.y))])for k,p in pts.items())
     r.update(area='NMA-'+t['Code'],combined=round(100*old.intersection(union).area/old.union(union).area,4)if u else '',agreement=round(100*old.intersection(b).area/old.union(b).area,4)if u else '',
      older='|'.join(pts),retained='|'.join(k for k,p in pts.items()if u and b.covers(p)),lost='|'.join(k+' '+str(round(p.distance(union),1)) for k,p in pts.items()if u and not union.covers(p)),path=path,dots=dots,width_m=round(296/s))
    else:r.update(material=t['Commoditie'])
    out.append(r)
  save(part,out)
  print(part,Counter((t['group'],t['inside'])for t in out))
  if part=='zones':
   print('low',[(r['code'],r['agreement'])for r in out if r['agreement']<99])
   print('inside',[(r['code'],r['older'])for r in out if r['older']])
def certificate(edges):
 # Alternating paths from unmatched listed vertices give a minimum vertex cover.
 adj=defaultdict(dict)
 for a,b,k in edges:adj[a].setdefault(b,k)
 matched={}
 def insert(a,seen):
  for b in adj[a]:
   if b in seen:continue
   seen.add(b)
   if b not in matched or insert(matched[b],seen):
    matched[b]=a
    return True
  return False
 for a in adj:insert(a,set())
 left=set(adj)-set(matched.values())
 reach=set(left);other=set()
 while left:
  a=left.pop()
  for b in adj[a]:
   if b in other:continue
   other.add(b)
   if matched[b]not in reach:
    reach.add(matched[b]);left.add(matched[b])
 cover=(set(adj)-reach)|other
 proof=[adj[a][b]for b,a in matched.items()]
 assert len(proof)==len(cover)==len(set(matched.values())) and all(a in cover or b in cover for a,b,_ in edges)
 return proof,sorted(cover)
def contrasts():
 rec={(t['candidate'],t['code']):t for t in table('Overprint-records')if t['source']=='MED'}
 pair=table('Karoo-pairs')
 survey=[r for r in table('NGU-records')if r['layer'].startswith('Industrimineral')]
 assert len(survey)==2616
 cache={}
 def nearby(s):
  if s['code']not in cache:
   lon,lat=map(float,(s['longitude'],s['latitude']))
   # Only query local boxes vastly larger than 174.5 m for southern Norway.
   hits=[]
   for t in survey:
    if abs(float(t['longitude'])-lon)>.01 or abs(float(t['latitude'])-lat)>.01:continue
    gap=distance(lon,lat,t['longitude'],t['latitude'])
    if gap<=174.5:hits.append((gap,t['oid'],t['name'],t['layer'],t['site']))
   cache[s['code']]=sorted(hits)
  return cache[s['code']]
 out=[];checks=[];anchors={}
 for r in table('Karoo-windows'):
  k=r['key']
  rows=sorted([t for t in pair if t['area']==k and t['report']=='contrast'],key=lambda t:(float(t['metres']),t['key']))
  assert len(rows)==int(r['pins_diff'])
  edges=[];exact=[];hundred=[];families=[]
  for t in rows:
   a,b=[rec[k,t[h]]for h in ('first','second')]
   assert a['evidence']=='listed' and b['evidence']=='unlisted'
   def pos(a):return a['longitude']+','+a['latitude']
   e=(pos(a),pos(b),t['key'])
   edges.append(e)
   families.append((a['list_family'],b['list_family'],t['key']))
   if float(t['metres'])<=100:hundred.append(e)
   if int(t['a_only'])==int(t['b_only'])==0:exact.append(e)
   mode='Outside NGU check'
   choices=[];common=[];aids=[];bids=[]
   if r['place'].endswith('Norway'):
    u,v=nearby(a),nearby(b)
    aids=[i[1]for i in u];bids=[i[1]for i in v]
    for side,s,hits in [('listed',a,u),('unlisted',b,v)]:
     for gap,oid,name,layer,site in hits:
      id=s['code']+'-'+oid
      anchors[id]=dict(key=id,med=s['code'],oid=oid,name=name,layer=layer,site=site,metres=gap)
    choices=[x+'→'+y for x in aids for y in bids if x!=y]
    common=sorted(set(aids)&set(bids))
    mode='Missing side'if not u or not v else 'Shared only'if not choices else 'Shared or separate'if common else 'Separate only'
   checks.append(dict(key=t['key'],area=k,focus=r['focus'],listed=a['code'],unlisted=b['code'],name=a['name'],other=b['name'],metres=t['metres'],shared=t['common'],extra=int(t['a_only'])+int(t['b_only']),first=e[0],second=e[1],mode=mode,a='|'.join(aids),b='|'.join(bids),shared_ids='|'.join(common),assignments='|'.join(choices)))
  assert not {a for a,b,k0 in edges}&{b for a,b,k0 in edges}
  picked,cover=certificate(edges)
  few,small=certificate(hundred)
  unique,sets=certificate(families)
  lit,_=certificate(exact)
  out.append(dict(key=k,place=r['place'],focus=r['focus'],pairs=r['pins'],contrasts=len(rows),at100=len(few),positions=len(picked),families=len(unique),exact=len(lit),cover='|'.join(cover),family_cover='|'.join(sets),proof='|'.join(picked),family_proof='|'.join(unique),short_proof='|'.join(few),short_cover='|'.join(small),exact_proof='|'.join(lit)))
 save('windows',out);save('pairs',checks);save('anchors',anchors.values())
 print('Areas',[(t['key'],t['contrasts'],t['positions'],t['families'],t['exact'])for t in out if t['contrasts']])
 print('Assignment',len(anchors),Counter(t['mode']for t in checks))
 for r in checks:
  if not r['extra']: print(r['key'],r['mode'],r['a'],r['b'])
def hill():
 records=[t for t in table('Rutile-pairs')if t['area']=='L17']
 pts={r[col]:r[loc].split(',')for r in records for col,loc in [('listed','first'),('unlisted','second')]}
 assert len(pts)==6
 out=[]
 with zipfile.ZipFile('mrds.zip')as z:
  for n,r in enumerate(csv.DictReader(io.TextIOWrapper(z.open('mrds.csv'),encoding='utf-8-sig',newline='')),2):
   if r['county']!='Boulder' or r['state']!='Colorado' or not re.search(r'\b(American|White Crow|Tennessee|Golden Harp)\b',r['site_name']+', '+r['names'],re.I):continue
   if not r['longitude']or not r['latitude']:continue
   ds={k:distance(*v,r['longitude'],r['latitude'])for k,v in pts.items()}
   if min(ds.values())>500:continue
   out.append(dict(key=r['dep_id'],row=n,name=r['site_name'],aliases=r['names'],status=r['dev_stat'],lon=r['longitude'],lat=r['latitude'],ore=r['ore'],ref=r['ref'],url=r['url'],row_hash=fingerprint(r),**ds))
 print('Gold Hill',[(t['key'],t['109831'],t['110203'],t['110490'])for t in out])
 save('hill',out)
def links():
 book=defaultdict(list)
 for t in table('Yearbook'):book[t['facility']].append(t)
 afr={t['ref']:t for t in table('Kafubu-africa')}
 zones={t['area']:t for t in read('zones')}
 choices=[
 ('NAM0018','169','023','Same Otjikoto mine, gold and B2Gold. The 2018 position lies in the licence.','Do not assign the Wolfshag operation or either quartz sample to this coordinate.','emp',9,7),
 ('NAM0019','169','023','Wolfshag and Otjikoto share ML 169. The yearbook gives each its own mine row.','The earlier inventory point names Otjikoto. Seek the surveyed Wolfshag entrance.','emp',9,7),
 ('NAM0021','196','017','Graphite and Okanjande agree. The technical report connects the Imerys holding structure to Northern Graphite.','Care and maintenance in the atlas. Neither title status nor a resource estimate proves production.','ok',17,7),
 ('NAM0008','47','001','Atlantic 1 offshore field, licence number, Debmarine and diamond agree.','Use the earlier approximate offshore field position. No land pin for the polygon.','n18',5,6),
 ('NAM0024','39','026','Name, company and lead, zinc and silver agree. Three rows on each side.','One operation. Keep the commodity bases distinct. See also Table 2, PDF 8.','n18',5,7),
 ('NAM0012','45','003|004','Two earlier records fall in ML 45. One is onshore and one offshore. Both fall within the larger 2026 part.','The yearbook does not pick a component. Retain both older records.','n18',5,6),
 ('NAM0010','43','013|025','The earlier mining area 1 record also says 43. A sorting plant lies inside too.','The later yearbook separates area 1 and area 43. Seek the concession plans.','n18',5,6),
 ('NAM0011','43','013|025','Two area numbers in one older label. Same company and commodity in the two later entries.','No exclusive match for either entry. A sorting plant cannot substitute for the mine.','n18',5,6),
 ('UGA0040','4651','010','Namekara, company, vermiculite and Manafwa agree. The project description identifies ML4651 even though that code is absent from Annex 10.','The licence covers more than one pit. Keep the earlier approximate location. The 2024 facility type stays blank.','ue23',109,6),
 ('UGA0039','4478','011','Nyamurilo, KI3R, Rubanda and tungsten agree between inventories. ML4478 is a parallel licence lead.','USGS status changes. Annex 10 and payments point to Rubanda. The corporate table says Kitgum. No assignment of a lease boundary.','ue23',226,6),
 ('UGA0015','4647','019','Wampero and Wampewo, 3T, coltan and Wakiso. A seller associates Wampewo Hills with ML4647.','The corporate table says Busia. Obtain the original sheet 70/1 and cadastre ID before linking.','ue23',220,5)]
 out=[]
 for fid,num,nums,why,limit,src,page,new in choices:
  rows=book[fid]
  refs=['AFR-'+fid[:3]+x for x in nums.split('|')]
  if fid.startswith('NAM'):
   assert set(refs)==set(zones['NMA-'+num]['older'].split('|'))
  assert {r['site']for r in rows}=={PLACE.get(fid,'')}
  if fid in PLACE:assert refs==[PLACE[fid]]and afr[refs[0]]['site']==refs[0]
  out.append(dict(key=fid,name=rows[0]['name'],numbers=' | '.join(r['record']for r in rows),goods=' | '.join(r['commodity']for r in rows),reported=rows[0]['status'],operator=rows[0]['operator'],place=rows[0]['place'],site=PLACE.get(fid,''),ml=num,refs='|'.join(refs),why=why,limit=limit,src=src,page=page,yearbook='nyb'if fid.startswith('NAM')else 'u24',new=new))
 save('links',out)
 keep={r for t in out for r in t['refs'].split('|')}|{r for t in zones.values()for r in t['older'].split('|')if r}
 save('africa',[dict(key=k,**afr[k])for k in sorted(keep)])
 print('Links',len(keep))
def history():
 items=[
 ('Interocean','Quartz cut by ankerite','Crosscutting','Thin ankerite seams pass through horn quartz in parts of the Interocean vein.','Horn quartz precedes those seams. The authors qualify their suggestion that ankerite also postdates the ore.','Look for an ankerite seam cutting an identified telluride grain in a registered section.',259,'p. 247 · left · gangue'),
 ('Vugs','Galena and sphalerite in cavities','Association','Small galena and sphalerite crystals occur locally in cavities.','The account gives neither their relative order nor a tie to the ankerite seams.','Find a cavity wall section with preserved attachment points.',259,'p. 247 · left · gangue'),
 ('Brandt','The Brandt specimen','Association','Petzite, hessite and native gold occur with marcasite in a high-grade specimen.','A specimen association cannot date the phases or identify coloradoite.','Recover the specimen number and polished section before assigning a stage.',259,'p. 247 · left · donated specimen'),
 ('American','A junction seen only at surface','Structure','The authors suggest American joins Interocean at a surface bend. They could not see that junction in the tunnel.','A projected intersection cannot identify one fluid episode.','Register the tunnel plan against the surface map. Sample both sides at matched levels.',259,'p. 247 · first paragraph'),
 ('Crow','One vein, two shafts','Mine geometry','The Interocean vein crosses three claims. The account distinguishes the 600 ft Interocean and 350 ft White Crow shafts.','A claim, a shaft, a vein and an inventory row need separate identities.','Locate the surveyed collars and the Oceola workings.',258,'p. 246 · right · Interocean mine'),
 ('Poorman','Mercury on the preceding page','Different mine','A mercury observation at 200 ft was interpreted as possible coloradoite in the preceding Poorman discussion.','The OCR interleaves two columns. The mercury observation belongs to the left column, outside the Interocean account.','Check the Poorman material itself. Seek a separate American specimen.',258,'p. 246 · left · follow Poorman from p. 244'),
 ('Bukuka','Bukuka · an earlier citation','Bibliographic lead','Two Soviet-era and later references point to a 1960 study of silver and bismuth in Bukuka galena. The 1981 list gives three authors. The 2018 bibliography lists Ontoev alone.','Neither citation links the 2019 quartz sample Buk-4 to pit 18. Galena is a different phase.','Recover Geokhimiya 1960 issue 5 and original field labels. Keep accession 3/56 separate.',5,'1981 · reference 4')]
 save('history',[dict(key=k,title=l,kind=typ,observation=obs,limit=limit,next=test,page=pg,where=where,source='sv'if k=='Bukuka'else 'pp')for k,l,typ,obs,limit,test,pg,where in items])
def replay_cells(key,text):
 # Independent Poppler layout checks against the cell segmentation in pdfplumber.
 if key=='ue23':
  for r in read('uganda'):
   page=text[int(r['page'])-1]
   line,=[s for s in page.splitlines()if re.match(r'^ *'+r['serial']+r'\s+',s)]
   assert all(r[k] in line for k in ['code','grant','expiry']),r['key']
 if key!='otja':return
 offsets={72:[1,12,18,26,38,49,59,66,74,82,89,101,122],
          73:[1,14,20,29,41,52,59,67,75,83,90,99,107],
          74:[1,12,19,31,43,54,64,72,80,88,95,101,107],
          75:[1,14,21,35,48,59,65,72,81,90,98,105,112]}
 n=0
 for p,starts in offsets.items():
  rows=[]
  for line in text[p-1].splitlines():
   if re.match(r'^\s*OT[UC] ?\d+[a-z] ',line):rows.append([line])
   elif p==73 and rows and line.startswith(' '*29)and re.search(r'\d',line)and not line.strip().isdigit():rows[-1].append(line)
  audit=[r for r in read('inclusions')if int(r['page'])==p]
  assert len(audit)==len(rows)
  for r,lines in zip(audit,rows):
   cells=['\n'.join(t[i:j].strip()for t in lines if t[i:j].strip())for i,j in zip(starts,starts[1:]+[150])]
   assert fingerprint(cells)==r['cell_hash'],(p,r['key'],cells)
   n+=len(cells)
 assert n==1131
 print('PDF layout checked',n,'table cells including blanks')
def sources():
 paths=urls()
 records=[];pages=[]
 def put(path,url,scope):
  b=path.read_bytes()
  records.append(dict(file=path.as_posix(),url=url,bytes=len(b),sha256=sha(b),scope=scope))
 for key,scope in [('n22.zip','Map 8.14 GIS layers'),('nm26.zip','April 2026 register'),('nd.html','Data index'),('nm.html','Catalogue'),('mining.html','Map commentary'),('n0.html','Atlas attribution and licence'),('chamber.html','Chamber archive'),('sale.html','Seller claim only'),('uct.html','Thesis catalogue'),('pp.html','USGS catalogue')]:
  put(d/key,paths[key],scope)
 put(Path('mrds.zip'),'https://mrdata.usgs.gov/mrds/','MRDS archive · see mines.py and original metadata')
 assert records[-1]['sha256']=='31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477'
 for key,ns,scope in [
 ('pp',[1,250,256,258,259],'Lovering & Goddard · Plate 23 and printed pp. 244, 246–247'),
 ('otja',[1,32,33,48,68,69,70,71,72,73,74,75,101,102],'Negonga · Otjikoto'),
 ('ue20',[197],'Earlier grant rows'),('ue21',[216],'Three leases'),('ue23',[109,*range(220,235),248,353],'Projects, Annex 10, companies and payments'),('ue24b',[80,82],'Meeting pack'),
 ('u24',[5,6],'USGS Uganda'),('nyb',[6,7,8],'USGS Namibia'),('n18',[5],'USGS Namibia · earlier edition'),('emp',[9],'Otjikoto EMP'),('ok',[17],'Okanjande technical report'),
 ('sv',[5],'1981 · reference 4'),('gam',[165],'2018 bibliography')]:
  path=(Path('lode113')if key=='u24'else d)/(key+'.pdf')
  put(path,json.loads((path.parent/'urls.json').read_bytes())[path.name],scope)
  text=subprocess.check_output(['pdftotext','-layout',path,'-'],stderr=subprocess.DEVNULL).decode().split('\f')
  replay_cells(key,text)
  for n in ns:
   s=text[n-1];pages.append(dict(file=path.name,page=n,chars=len(s),sha256=sha(s.encode())))
 save('sources',records);save('pages',pages)
 print('Sources',len(records),len(pages))
counts={"windows":54,"pairs":89,"hill":4,"history":7,"inclusions":87,"growth":13,"sites":67,"links":11,"uganda":233}
linked=dict(africa=22,anchors=59,zones=68,salinity=15)
def build(original=False):
 if original:
  areas();zones();uganda();extract();hill();sources()
 history();contrasts();salinity();links()
 files={Path(t['file']).name:t for t in read('sources')}
 assert len(placed())==47 and len(read('claims'))==406
 assert Counter(t['group']for t in read('claims'))=={'Active':197,'Inactive':208,'':1}
 assert len({t['code']for t in read('uganda')})==233
 assert [t['code']for t in read('uganda') if t['serial']in ('1','107')]==['ML4647','ML4478']
 assert not any(t['code']=='ML4651'for t in read('uganda'))
 assert sum(float(t['positions'])for t in read('windows'))==54
 assert sum(int(t['positions'])>1 for t in read('windows'))==7
 assert sum(int(t['families'])for t in read('windows'))==52
 assert len({t['second']for t in read('pairs')if t['area']=='L17'})==2
 assert Counter(t['test']for t in read('salinity'))=={'Same tenth':9,'Check log':4,'Source blank':1,'Rounding possible':1}
 assert sum(t['co2']!='' for t in read('inclusions'))==46
 assert sum(t['type']==''for t in read('inclusions'))==4
 assert len(files)==24 and len(read('pages'))==51,(len(files),len(read('pages')))
 payload=dict(urls={name:t['url'] for name,t in files.items()})
 for k,n in (counts|linked).items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Rutile.json',b)
 print('Rutile',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Rutile*')if p.suffix in ('.csv','.json')}==manifest['rutile_audits']
 from study_pack import verify_register
 verify_register(root,'Rutile')
 assert {k for k in rows if k.startswith('NMA-')}=={t['site']for t in placed()}
 for t in placed():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4]
  v=data['regional'][k]
  assert v['source']=='NMA'and v['primary']==t['commodities']
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
