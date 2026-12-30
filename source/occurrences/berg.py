"""Sweden · Keep working, ore area, specimen and publication identities separate.
SGU Mineral Resources and SCB RegSO 2025 v2. Run from source/occurrences.
"""
import sys,io,re,json,csv,zipfile,sqlite3,subprocess,math
from collections import Counter,defaultdict
from pathlib import Path
from yukon import table,sha,blob
d=Path('stripa92')
root=Path('../..')
api='https://api.sgu.se/oppnadata/mineralresurser/ogc/features/v1/collections/'
main='dal.pdf dal2.pdf dal3.pdf rm.html sw.zip sw0.json sw1.json sw2.json sw3.json sw4.json coll.json rf.json sw.html sw.pdf sglic.html regs.xml sclic.html scb.zip mun.html mun.pdf'.split()
def read(k):return table('Berg-'+k)
def save(k,rows):
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Berg-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def urls():
 if (d/'urls.json').is_file():return get('urls')
 return {Path(t['file']).name:t['url']for t in read('sources')}
def papers(k):
 return subprocess.check_output(['pdftotext','-layout',str(d/(k+'.pdf')),'-'],stderr=subprocess.DEVNULL).decode('utf8').split('\f')
def key(v):return {'ÖstraGöinge':'Östra Göinge','Upplands-Väsby':'Upplands Väsby','LillaEdet':'Lilla Edet','Malung':'Malung-Sälen'}.get(v,v)
def split(s):return [a.strip()for a in s.split(';')if a.strip()]
def xy(t):return t['e_sweref'],t['n_sweref']
symbol=dict(zip('Ag Al As Au Ba Be Bi Cd Co Cr Cs Cu Fe Ga Ge Hg In Li Mn Mo Nb Ni P Pb Pd Pt Re Sb Se Sn Ta Te Th Ti Tl U V W Y Zn Zr'.split(),
 'Silver Aluminium Arsenic Gold Barium Beryllium Bismuth Cadmium Cobalt Chromium Caesium Copper Iron Gallium Germanium Mercury Indium Lithium Manganese Molybdenum Niobium Nickel Phosphorus Lead Palladium Platinum Rhenium Antimony Selenium Tin Tantalum Tellurium Thorium Titanium Thallium Uranium Vanadium Tungsten Yttrium Zinc Zirconium'.split(),strict=True))
symbol.update(REE='Rare earth elements',HREE='Heavy rare earth elements',LREE='Light rare earth elements',PGE='Platinum group elements')
def labels(s):
 out=[]
 for z in split(s):
  if z not in symbol:assert z.lower()==z or z in ('Fe-sulphides','Mg-silicate'),z
  out.append(symbol.get(z,z[0].upper()+z[1:]))
 return ', '.join(out)
mine={5488,5500,5510,5515,5496,5484,5514}
quarry={4041,4011,4031,4020,4021,4010,4040}
operating={4020,4010,4040,5496,5484,5514}
def reason(t):
 s=t['symb_code']
 if s==4026:return 'Area average'
 if s==5524:return 'Petroleum well'
 if t['e_stat_cde']not in (1,3,8):return 'Activity not confirmed'
 if s not in mine|quarry:return 'Symbol does not confirm mine or quarry'
 return ''
def survey():
 import pyogrio,pyproj,shapely as sh,numpy as np
 from lxml import html
 z=zipfile.ZipFile(d/'sw.zip')
 with sqlite3.connect(':memory:')as db:
  db.deserialize(z.read('mineralresurser.gpkg'));db.row_factory=sqlite3.Row
  rows=[dict(t)for t in db.execute('select * from mineralresurser order by id')]
  references=[dict(t)for t in db.execute('select * from referenslista order by id')]
  assert db.execute("select srs_id from gpkg_contents where table_name='mineralresurser'").fetchone()[0]==3006
 data={}
 for i in range(5):
  page=get('sw'+str(i))
  assert page['numberMatched']==24262 and page['numberReturned']==len(page['features'])
  if i<4:assert [t['href']for t in page['links']if t['rel']=='next']==[urls()['sw'+str(i+1)+'.json']]
  for j,f in enumerate(page['features'],1):
   k=f['properties']['id_code']
   assert f['id']=='mineralresurser.'+k and f['geometry']['type']=='Point'
   assert k not in data
   data[k]=(i,j,f)
 assert len(data)==len(rows)==len({t['id_code']for t in rows})==24262
 ref=get('rf')
 assert ref['numberMatched']==len(references)==len(ref['features'])==3013
 by={v['properties']['r_ref_id']:v for v in ref['features']}
 assert len(by)==3013
 for r in references:
  f=by[r['r_ref_id']]
  assert f['properties']=={k:v for k,v in r.items()if k!='id'},r['r_ref_id']
 save('books',references)
 m,_,wkb,ar=pyogrio.raw.read('/vsizip/'+(d/'scb.zip').resolve().as_posix())
 assert m['crs']=='EPSG:3006'
 regions=sh.from_wkb(wkb)
 assert len(regions)==3363 and sh.is_valid(regions).all()
 a=dict(zip(m['fields'],ar));assert set(a['version'])=={'2025_v2'}
 grid=sh.STRtree(regions)
 h=html.fromstring((d/'mun.html').read_bytes().decode('utf8'))
 names=dict(s.strip().split(' ',1)for s in h.xpath('//text()')if re.fullmatch(r'\d{4} .+',s.strip()))
 code={v:k for k,v in names.items()}
 pdf=dict((x+y,v.strip())for x,y,v in re.findall(r'\b([0-9]{2}) (\d{2}) ([^\d\n]+?)(?=  |$)',papers('mun')[0],re.M))
 assert names==pdf and len(code)==290
 pts=sh.points([xy(t)for t in rows])
 ii,jj=grid.query(pts,predicate='within')
 hits=defaultdict(list)
 for i,j in zip(ii,jj):hits[i].append(j)
 tr=pyproj.Transformer.from_crs(3006,4326,always_xy=True)
 geod=pyproj.Geod(ellps='GRS80')
 out=[];disputed=[];docs=[];choices=Counter();terms=Counter()
 for i,t in enumerate(rows):
  k=t['id_code'];part,line,f=data[k];p=f['properties']
  assert p=={n:v for n,v in t.items()if n not in ('geom','id')},k
  w=t['geom']
  assert w[:4]==b'GP\x00\x03'and int.from_bytes(w[4:8],'little')==3006
  point=sh.from_wkb(w[40:])
  assert len(point.geoms)==1 and xy(t)==point.geoms[0].coords[0]
  pos=tr.transform(*xy(t))
  gap=geod.inv(*pos,*f['geometry']['coordinates'])[2]
  assert gap<.05,(k,gap)
  precision=int(re.search(r'(\d+)m',t['coord_qlt'])[1])
  why=reason(t)
  status=t['e_stat_cde'];s=t['symb_code']
  label=t['municipal'];group=key(label)
  j=hits[i][0]if len(hits[i])==1 else None
  reg=a['regsokod'][j]if j!=None else ''
  local=names[a['kommunkod'][j]]if j!=None else ''
  delta=''
  if not why:
   assert local and group in code
   if local!=group:
    v=np.where(a['kommunkod']==code[group])[0]
    dist=min(sh.distance(pts[i],regions[v]))
    delta=round(dist,3)
    if dist>=precision and k not in restored:why='Municipal discrepancy beyond stated precision'
    disputed.append(dict(id_code=k,name=t['name'],label=label,reported=code[group],regso=reg,containing=local,metres=delta,precision=precision,body_support=int(k in restored),held=int(bool(why))))
  site='' if why else 'SWR-'+k
  name=t['name']
  if name.lower().replace(' ','')=='name?':name='Unnamed · '+k
  # The operating symbol and status sometimes disagree. Keep the conflict.
  role='Mine'if s in mine else 'Quarry'if s in quarry else ''
  state=''
  if site:
   state=role+(' · status conflict'if (s in operating)!=(status==1)else ' · historical'if status==8 else ' · in operation at entry'if status==1 else ' · closed at entry')
   choices[state]+=1
   terms.update(split(t['main_commo'])+split(t['othr_commo']))
  out.append(dict(site=site,reason=why,id_code=k,fid=t['id'],part=part,feature=line,name=name,original=t['name'],alternative=t['alt_name'],second=t['alt_name2'],
    field=t['ore_field'],county=t['county'],municipality=label,regso=reg,containing=local,discrepancy_m=delta,east=xy(t)[0],north=xy(t)[1],
    longitude=round(pos[0],9),latitude=round(pos[1],9),precision=precision,service_mm=round(gap*1000,4),
    economic=t['econ_stat'],status_code=status,symbol=s,caption=t['symb_txt'],status=state,group=t['main_type'],main=t['main_commo'],other=t['othr_commo'],
    primary=labels(t['main_commo'])if site else '',secondary=labels(t['othr_commo'])if site else '',begin=t['prod_ini'],end=t['prod_compl'],revision=t['date_o_rev'],
    host=t['host_rock'],occurrence=t['mode_o_occ'],ore=t['dep_min'],minerals=t['other_min'],alteration=t['alteration'],length=t['length_m'],width=t['width_m'],depth=t['depth_m'],
    notes_sha=sha(t['comments'].encode())if t['comments']else '',ref_raw=t['ref_id_pge'],ref_label=t['ref_abbrev']))
 print('Screen',Counter(t['reason']for t in out),choices, 'service mm',max(t['service_mm']for t in out))
 save('records',out);save('border',disputed)
 save('terms',[dict(term=k,label=labels(k),mentions=terms[k])for k in sorted(terms)])
def feature(k):return api+'mineralresurser/items/mineralresurser.'+k+'?f=json'
restored={'ORED'+x for x in '08344 08675 22616 22617 22618 22643 22644 22796 22026'.split()}
def register(put,links):
 u=urls();links.update({'stripa92/'+name:u[name]for name in main})
 for t in read('records'):
  if not t['site']:continue
  note='Survey status at entry. Material association only. Positional precision class under '+t['precision']+' m.'
  if t['discrepancy_m']:note+=' Boundary caution. Current map unit is '+t['containing']+'.'
  if t['id_code']in restored:note+=' RM 139 field position agrees within the precision class.'
  if t['id_code']=='ORED08344':note+=' Dump survey found pyrite and did not see galena or sphalerite. No Pb or Zn production inferred.'
  if 'conflict'in t['status']:note+=' Operating status and symbol disagree.'
  put(t['site'],'SWR',float(t['longitude']),float(t['latitude']),'Sweden',t['municipality'],t['name'],t['status'],t['primary'],t['secondary'],t['group'],feature(t['id_code']),
      ' | '.join(filter(None,(t['main'],t['other']))),position=note,file='stripa92/sw.zip',locator='SGU · mineralresurser · row '+t['fid']+' · '+t['id_code'])


 for t in read('field'):
  k=t['site']
  if k:
   put(k,'SDR',float(t['longitude']),float(t['latitude']),'Sweden','Dalarna',t['name'],t['status']+' · field account',t['material'],'','RM 139',t['url'],t['material'],
      position=t['note'],file='stripa92/'+dal[int(t['part'])-1]+'.pdf',locator='RM 139 · p. '+t['printed']+' · '+t['no']+' · '+t['obs'])
# RM 139, part 3, printed p. 742 gives precedence to the site description.
# Only inspect manually checked sites for admission. The indexes mix trials,
# anomalies, occurrences, quarries, pit groups and points between workings.
dal='dal dal2 dal3'.split()
def rmurl(k,page):return urls()[k+'.pdf']+'#page='+str(page)
def cols(p,seq):
 lines=p.splitlines()
 typ='ID-nr.'if seq=='obs'else'Namn'
 begin=next(i for i,l in enumerate(lines)if l.count(typ)==2)
 half=lines[begin].rindex(typ)
 for side in [1,2]:
  for n,t in enumerate(lines[begin+1:],begin+2):
   l=t[:half]if side==1 else t[half:]
   v=' '.join(l.split())
   if v and 'MAGNUS RIPA'not in l and 'R & M 139'not in l:yield side,n,v
def indexes(b):
 a=[];buf=[]
 for i in range(112,182):
  kind='obs'if i<=145 else 'site'
  for s,n,v in cols(b[i-1],kind):
   m=re.fullmatch(r'(.*?)(\d{7}) (\d{6})(.*)',v)
   if not m:continue
   before,N,E,after=m.groups()
   before=before.strip();after=after.strip()
   if kind=='obs':
    m=re.fullmatch(r'(.+) (\d+[a-z]?) (.*)',before+' ') if i==112 and 'A Hall' in before else re.fullmatch(r'(.+) (\d+[a-z]?) ([^ ]+)',before)
    obs,num,geol=m.groups()if m else (before,'','')
    buf.append((i,s,n,N,E,obs,num,after))
   else:a.append((i,s,n,N,E,before,after))
 return buf,a

def fieldfiles():
 import pyogrio,shapely as sh,pyproj
 files={k:papers(k)for k in dal}
 assert [len(files[k])for k in dal]==[317,325,291]
 r,x=indexes(files['dal3'])
 for v,i,j in [(r,112,145),(x,146,181)]:
  assert len(v)==sum(len(re.findall(r'(?<!\d)\d{7} +\d{6}',files['dal3'][p-1]))for p in range(i,j+1))
 body=defaultdict(list)
 for k,pp in files.items():
  for j,text in enumerate(pp,1):
   if k=='dal3'and j>90:continue
   for m in re.finditer(r'(?<!\d)(\d{7})/(\d{6})(?!\d)',text):
    body[m.groups()].append((k,j))
 by,alpha=defaultdict(list),defaultdict(list)
 for t in r:by[t[3:5]].append(t)
 for t in x:alpha[t[3:5]].append(t)
 def pageid(t):return '.'.join(map(str,t[:3]))
 save('alphabet',[dict(key=pageid(t),pdf=t[0],column=t[1],line=t[2],north=t[3],east=t[4],left_text=t[5],right_text=t[6],
    matching_observation_lines=' '.join(pageid(v)for v in by.get(t[3:5],[])))for t in x])
 a=read('records')
 pt=sh.points([(float(t['east']),float(t['north']))for t in a])
 grid=sh.STRtree(pt)
 out=[];subset={};source={}
 for t in r:
  page,side,n,N,E,obs,no,raw=t
  k=N,E
  p=sh.Point(int(E),int(N))
  hits,dists=grid.query_nearest(p,return_distance=True)
  dist=dists[0]
  review=len(by[k])==len(alpha.get(k,[]))==len(body[k])==1 and raw in ('Järngruva','Sulfidgruva','Stenbrott','Ind.min.täkt')and dist>100
  if review:
   assert no not in subset
   subset[no]=t
  loc=' '.join(f'{f}/{i}'for f,i in body[k])
  source[no]=t
  out.append(dict(key=pageid(t),pdf=page,column=side,line=n,north=N,east=E,obs=obs,no=no,type_first_line=raw,
    matching_alpha_lines=' '.join(pageid(v)for v in alpha.get(k,[])),body_pages=loc,
    nearest_m=round(dist,3),resource_ids=' '.join(sorted(a[i]['id_code']for i in hits)),review=int(review)))
 save('index',out)
 assert (len(by),len(alpha),len(by.keys()&alpha.keys()),len(subset))==(4154,4251,4085,22)
 def where(t):
  k=t[3:5]
  f,j=body[k][0]
  return dict(no=t[6],obs=t[5],north=t[3],east=t[4],type_first_line=t[7],part=1+dal.index(f),pdf=j,printed=j+{'dal':-2,'dal2':310,'dal3':630}[f],
      obs_key=pageid(t),name_keys=' '.join(pageid(v)for v in alpha[k]),url=rmurl(f,j))
 # Pair by the named site and entry, never by an offset alone.
 notes="""08344|2023|Tältabogruvan|Field note TOB110242 agrees despite spelling. Pyrite on the dump. No galena or sphalerite seen there. Pb and Zn are database associations only.
08675|406|Sörskogsgruvan 1|Kronan, two openings. The 51,683 tonnes of iron ore in 1842–1873 apply to the group.
22616|407|Sörskogsgruvan 2|Two water-filled openings in one enclosure. Group output cannot be divided by site.
22617|408|Sörskogsgruvan 3|A fenced opening roughly 20 by 5 m. Group production only.
22618|409|Sörskogsgruvan 4|Water-filled working roughly 10 by 5 m. Group production only.
22643|425|Rällsjöbo 1|Fenced V-shaped opening. Observation ASG11210.
22644|426|Rällsjöbo 2|Water-filled excavation. Observation ASG11209.
22796|452|Västra Sågmyragruvan|The west mine. Its hand sample cannot supply a production grade.
22026|2655|Andreasgruvan|Timbered opening. Two trial workings west of it have no separate coordinates here.
10576|3289|Västersjö gruva 5|Same name and number but the body position falls beyond the precision class. Do not move the database point.
23402|3269|Bensåsgruvan 6|Two nearby openings. The alphabet line says 3268. Use the body coordinate and keep the numbering discrepancy."""
 db={t['id_code']:t for t in a}
 overrides=[];position=[]
 for l in notes.splitlines():
  code,no,name,note=l.split('|');k='ORED'+code;t=source[no];s=db[k];w=where(t)
  assert '2377'in s['ref_raw']and s['discrepancy_m']
  text=files[dal[w['part']-1]][w['pdf']-1]
  assert name in text,(name,w)
  gap=math.hypot(int(w['east'])-int(s['east']),int(w['north'])-int(s['north']))
  if gap<float(s['precision'])and float(s['discrepancy_m'])>=float(s['precision']):overrides.append(k)
  position.append(dict(id_code=k,original=s['name'],field=name,**w,gap_m=round(gap,3),note=note))
 assert set(overrides)==restored
 save('recheck',position)
 spec="""102|Enån|||Limestone blocks in a wall. A local source is conjectural.
711|Dalsberget|Iron|Mine|A partly collapsed mine about 5 m square. Field text reports sparse magnetite despite the industrial-mineral index.
951|Gamla Berget|||Blasted blocks. No secure working identified at the point.
989|Finnbo lead|||Possible excavation with uncertain association. The name index questions military use.
1029|Vargberget östra|Iron|Mine|Circular working about 8 m across. Magnetite in ultramafic rock.
1364|Röberget|Feldspar, Quartz|Trial quarry|The report describes trial extraction from a small flooded pegmatite quarry.
2137|Smörgruvorna|Iron|Mine group|The printed point lies between two openings about 10 m apart. Magnetite in carbonate rock.
2259|Gruvfallet|Copper|Mine group|Three small water-filled workings. The text reports copper and minor chalcopyrite despite the industrial-mineral index.
2597|Djuptjärnsgruvan|||The description leaves open whether this was a dug pit or a mine.
2623|Välkomman 2 (index)|Iron|Mine|Fenced working about 20 by 5 m. Hematite and magnetite in sparse waste.
2632|Gräsberg|||Soil excavation with no spoil rock seen.
3434|Saxbergsgruvan|||Strong overlap candidate. The Saxberget ore area SGU-20850312 is 37 m away. Preserve the field reference separately.
3619|Långblåmossen|||Five shallow soil cuts. No independent production evidence.
3620|Långblåmossen|||Four small prospecting cuts. Extraction history uncertain.
3627|Öster om björnberget|||Earthwork and ditch. No reported waste rock or outcrop.
3631|Örabäcken|Marble|Trial quarry|Marble trial about 5 by 3 m in the text. The index says iron mine.
3640|Karlshed 2|||Two flooded soil excavations. Bedrock working unresolved.
3644|Karlshed 1|||Five largely flooded soil cuts. Bedrock working unresolved.
3648|Norsen 4|||Circular flooded earthwork. Extraction uncertain.
3649|Norsen|||Earthwork with sparse magnetite-bearing material. Bedrock extraction uncertain.
3650|Norsen|Iron|Mine group|Two workings separated by a 5 m rib. A flooded timbered shaft is described in the southern one.
3658|Torsbovallen|Marble|Quarry|Marble quarry 25 m long in the text. The index says iron mine."""
 tr=pyproj.Transformer.from_crs(3006,4326,always_xy=True)
 m,_,wkb,ar=pyogrio.raw.read('/vsizip/'+(d/'scb.zip').resolve().as_posix())
 units=sh.STRtree(sh.from_wkb(wkb));reg=ar[list(m['fields']).index('regsokod')]
 fields=[]
 for l in spec.splitlines():
  no,name,material,status,note=l.split('|');t=subset.pop(no);w=where(t)
  e,n=int(w['east']),int(w['north'])
  i,=units.query(sh.Point(e,n),predicate='within')
  lon,lat=tr.transform(e,n)
  assert len(alpha[t[3:5]])==1
  fields.append(dict(name_index=alpha[t[3:5]][0][5],site='SDR-'+no if material else '',name=name,material=material,status=status,note=note,regso=reg[i],
      longitude=round(lon,9),latitude=round(lat,9),**w))
 assert not subset
 save('field',fields)

def citations():
 books={r['r_ref_id']:r for r in read('books')}
 out=[];mapped=set();strip=[]
 for t in read('records'):
  ids=split(t['ref_raw']);labels=split(t['ref_label'])
  for i,(token,lab)in enumerate(zip(ids,labels,strict=True),1):
   k=token.split()[0];b=books.get(k)
   expected=(b['r_id']+token[len(k):]).strip() if b else ''
   if b and expected==lab and lab!=token:
    link=k;state='Both fields match'
    if t['site']:mapped.add(t['site'])
   else:
    link='';state='Unresolved token' if token!=lab else 'Repeated token or continuation'
   out.append(dict(id_code=t['id_code'],site=t['site'],ordinal=i,token=token,label=lab,book=link,decision=state))
   if link=='2688':strip.append(dict(id_code=t['id_code'],site=t['site'],name=t['name'],east=t['east'],north=t['north'],state=t['economic'],step=i,reference=lab))
 print('Citation pairs',len(out),Counter(v['decision']for v in out),len(mapped),'sites. Stripa',len(strip),sum(bool(t['site'])for t in strip))
 save('references',out);save('strip',strip)
def ore():
 import shapely as sh
 import unicodedata
 def names(*args):
  return {unicodedata.normalize('NFC',' '.join(v.strip(' *').casefold().split()))for arg in args for v in arg.split(';') if v.strip(' *')and '?'not in v}
 a=[v for v in read('records')+read('field')if v['site']]
 points=sh.points([(int(t['east']),int(t['north']))for t in a])
 grid=sh.STRtree(points)
 out=[];pairs=[]
 for t in table('Sweden'):
  pt=sh.Point(float(t['e_sweref']),float(t['n_sweref']))
  fields=names(t['name_ore_area'],t['includes'])
  near,dd=grid.query_nearest(pt,return_distance=True)
  gaps=grid.query(pt,predicate='dwithin',distance=1000)
  hit=[];field=[];exact=[]
  for i in sorted(gaps,key=lambda k:(pt.distance(points[k]),a[k]['site'])):
   v=a[i];m=pt.distance(points[i])
   common=fields & names(v['name'],v.get('alternative',''),v.get('second',''))
   group=fields & names(v.get('field',''))
   if common:hit.append(v['site'])
   if group:field.append(v['site'])
   if m==0:exact.append(v['site'])
   pairs.append(dict(area=t['site_id'],site=v['site'],distance_m=round(m,3),area_name=t['name_ore_area'],working=v['name'],
     overlap=' | '.join(sorted(common)),field=' | '.join(sorted(group)),coincident=int(m==0)))
  out.append(dict(area=t['site_id'],name=t['name_ore_area'],nearest_m=round(dd[0],3),nearest=' '.join(sorted(a[i]['site']for i in near)),within1000=len(gaps),
    same_position=' '.join(exact),name_hits=' '.join(hit),field_hits=' '.join(field),start=t['mining_initiated'],end=t['mining_terminated'],
    period=t['when_mined'],production_mt=t['production_mt'],source=t['record_url']))
 save('ore',out);save('neighbours',pairs)
 print('Ore areas',len(pairs),*[sum(bool(t[k])for t in out)for k in ('within1000','same_position','name_hits','field_hits')])
def distances():
 import pyproj,orphan
 a=[v for v in read('records')+read('field')if v['site']]
 near=orphan.neighbours(a,pyproj.Geod(ellps='WGS84'))
 memo={};rows=[]
 for t in table('Overprint-records'):
  key=t['longitude'],t['latitude']
  if key not in memo:memo[key]=near(t)
  gap,sites,n25,n100,n500,n1,n5=memo[key]
  rows.append(dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'],
    distance_m=gap,ids=' '.join(v['site']for v in sites),within25=n25,within100=n100,within500=n500,within1000=n1,within5000=n5))
 save('nearest',rows)
def trials():
 import orphan
 orphan.tests(read,save)

doi='10.1016/0016-7037(89)90295-0'
mirror='https://www.academia.edu/12870851/Fluid_inclusions_in_the_Stripa_granite_and_their_possible_influence_on_the_groundwater_chemistry'
def evidence(original):
 rec={r['id_code']:r for r in read('records')}
 names={r['id_code']for r in read('strip')}
 # Manual transcription. Numbers on PDF 3 are legend keys, not SGU IDs.
 plan=[]
 for number,name,code,placement in [
  (1,'Sörgruvan','10090','Alternate name'),
  (5,'Långgruvan','25940','Also labelled on the surface plan, long opening left of centre'),
  (6,'Baers schakt','28232','Also labelled on the surface plan, above and right of Långgruvan'),
  (7,'Lundborgs schakt','28246','SGU prefixes the name with Stripa'),
  (8,'Ottesgruvan','09701','Also labelled on the surface plan below Långgruvan'),
  (9,'Smedjegruvan','28228','Name in legend')]:
  k='ORED'+code;t=rec[k]
  assert k in names and name in (t['alternative'],t['name'].removeprefix('Stripa '))
  plan.append(dict(number=number,name=name,id_code=k,site=t['site'],label=t['name'],page=3,surface=4 if number in(5,6,8)else '',note=placement))
 save('legend',plan)
 field={r['id_code']:r for r in read('recheck')}
 growth=[]
 for i,(code,openings,texture,after,limit)in enumerate([
  ('08675',2,'A shallowly dipping pegmatite about 7 m thick cuts magnetite mineralization near the surface.','Pegmatite after ore','The thickness belongs to the dyke at Kronan.'),
  ('22616',2,'Red pegmatite blocks and serpentine are described on the dump.','Order open','Loose blocks do not preserve a contact with the ore.'),
  ('22617',1,'Red to grey pegmatite cuts magnetite in amphibole, epidote and serpentine skarn.','Pegmatite after ore','No physical connection to the Kronan dyke established.'),
  ('22618',1,'The account compares this mineralization with number 3.','Order open','Similarity alone cannot transfer the cutting relationship.')],1):
  k='ORED'+code;t=rec[k];f=field[k]
  assert f['printed']==('111'if i==1 else '112')and int(f['no'])==405+i
  growth.append(dict(number=i,site=t['site'],name=t['name'],openings=openings,texture=texture,decision=after,caution=limit,no=f['no'],gap_m=f['gap_m'],pdf=f['pdf'],locator=f['url']))
 save('growth',growth)
 area=next(v for v in read('ore')if v['area']=='SGU-20801103')
 from decimal import Decimal as D
 assert area['period']=='1842' and 'SWR-ORED22616' in area['same_position'].split()
 assert D(area['production_mt'])*10**6==D('370.52')
 save('periods',[
  dict(scope='SGU-20801103 · ore area',period=area['period'],raw=area['production_mt'],unit='million t',iron_ore_t='370.52',locator='production_mt, when_mined',url=area['source']),
  dict(scope='Sörskogs gruvor · six openings',period='1842–1873',raw='51 683',unit='t',iron_ore_t='51683',locator='RM 139, part 1, p. 111, opening paragraph 406–409',url=urls()['dal.pdf']+'#page=113')])
 if original:
  assert get('gr')['message']['DOI']==doi
  assert next(v for v in read('books')if v['r_ref_id']=='2688')['url']==urls()['map.pdf']
  from unicodedata import normalize
  def check(k,rows):
   pp=papers(k)
   for i,targets in rows:
    text=' '.join(normalize('NFC',pp[i-1]).split()).replace('\xad','')
    for v in targets:assert v in text,(k,i,v)
  check('dal',[(113,['51 683','1842–1873','pegmatitgång skär','Kronan']),(114,['pegmatitstycken','genomslås','liknar den i Sörskogsgruvan 3'])])
  check('st',[(77,['at least three stages','fluorite and epidote']),(78,['25 %','10 %','melting point of ice'])])
  check('ie',[(13,['0.0101','0.0107','0.00347','leachates']),(14,['formation waters','isotopic','unequivocal'])])

 # Manual values from the primary article's methods and Fig. 12 discussion.
 # The Canadian report independently checks transcription, not replication.
 rows=[]
 for medium,ratio,plus_minus,n,scope,method,locator in [
  ('Granite leachate','0.0101','0.0015',15,'Determinations across nine granite samples','Water leaches of crushed cores, Cl and Br by ion chromatography. Bromide detected only in the first one or two leaches.','p. 1742 methods, p. 1751 leachate analyses and Fig. 12'),
  ('Deep groundwater','0.0107','0.0010',25,'Groundwater samples','Comparison population in the paper. No assignment to an individual inclusion.','p. 1751 leachate analyses and Fig. 12'),
  ('Seawater','0.00347','','','Reference value','Reference marker, separate from the distribution of saline wells.','p. 1751 Fig. 12')]:
  rows.append(dict(medium=medium,br_cl_mass=ratio,reported_plus_minus=plus_minus,n=n,count_basis=scope,method=method,locator=locator,doi=doi,mirror=mirror,check=urls()['ie.pdf']+'#page=13'))
 save('fluids',rows)
 a,b,c=[D(t['br_cl_mass'])for t in rows]
 m=D(rows[0]['reported_plus_minus']);n=D(rows[1]['reported_plus_minus'])
 # A fraction of CHLORIDE, never a fraction of the water mass.
 cases=[]
 for label,x,y in [('Reported means',a,b),('Higher leachate',a+m,b),('Lower groundwater',a,b-n),('Opposite limits',a-m,b+n)]:
  f=(y-c)/(x-c)
  cases.append(dict(case=label,leachate=x,groundwater=y,seawater=c,chloride_fraction=f.quantize(D('0.000001')),feasible=int(0<=f<=1)))
 assert [t['feasible']for t in cases]==[0,1,1,0]
 save('mixtures',cases)
 save('calcite',[dict(event=k,evidence=v,caution=w,pdf=p) for k,v,w,p in [
  ('Earlier fillings','Massive calcite in mostly closed fractures, commonly with dark chlorite and epidote.','The association gives no order between those three minerals.',77),
  ('Hydrothermal veins','Calcite with fluorite and epidote, often in prominent open fracture zones.','The synthesis interprets oxygen isotopes as indicating deposition below 150 °C.',77),
  ('Late history','Calcite in open fractures may record precipitation or recrystallization. The last stage produced many inclusions.','No specific analysis can be assigned to this stage from the summary.',77),
  ('Freezing and thawing','Ice melting in calcite inclusions. Reported 0–25 wt% NaCl scale, most between 2 and 10.','Calcium chloride also present. Do not convert to actual NaCl concentration or assign these values to the granite leachates.',78)]])

# Jonsson & Broman (2002), p. 49, Table 1, manual readings of the raster.
# Preserve joint row, uncertainty, leading zeros, parenthesized values and
# listed endpoint order. Endpoints from the same row need not be paired.
langdoi='10.2113/gscanmin.40.1.47'
def langban(original):
 if original:
  assert get('la')['message']['DOI']==langdoi
  p=papers('lanc')
  assert 'JONSSON'in p[0]and 'BROMAN'in p[0]and 'Chaixmeca'in p[4] and 'Sarkinite'in p[11]
  assert 'Hindenburg' in papers('c23')[22]
  assert len(papers('lpt'))==3
 values="""30806||Nad Ins Cal|phyllosilicate|barite,,,-2,-10,boiling
883575||Nad Arm Brt|carbonate|calcite,80,180,-3.5,-20,
25506||Rds|carbonate|calcite,78,110,,,
12412||All Car|tectonized carbonate|barite,,,-6.4,-9.4,partly boiling|calcite,103,130,-7.4,-11,
13635|Japan?|Brt Pb Pyc Cu|carbonate|allactite,97,120,-3,-6,extra dash after first Tm in print|calcite,90,140,-1.4,-30,partly boiling with halite
500585 + 500582|Japan|Brt Cal|carbonate|allactite,92,120,-0.4,-10,joint range
670497||All Brt|carbonate|calcite,78,110,-0.4,-18,
30309||All Pyc Pb|carbonate|barite,138,295,-10,-24,parenthesized Th during boiling with halite|calcite,,,-3,-32,boiling to single phase with halite
254957||Nas Bsl Pb|tectonized carbonate|calcite,72,140,-0.6,-10,
EJ 0313-1|Amerika|Nad|hematite ore|calcite,74,115,-4.2,-10.3,
27347|Collegii||silicate-rich carbonate|allactite,81,100,-7,-9,|barite,,,-0.5,-18,boiling|calcite,,,-7,-8.5,Th n.d.
883003|Irland|Cal D–H Hem Pya|hematite ore|tilasite,92,130,-6.5,-16.4,
08451|Japan?|All Cal|carbonate|tilasite,80,,-6.5,,|barite,,,-1.6,-11,boiling
35132||Kut|silicate-rich carbonate|sarkinite,97,115,-2,-5.5,euhedral
25163|Japan–Hindenburg|Brt Cal|carbonate|sarkinite,83,124,-8,-12,
24199|Japan–Hindenburg|Brt Cal|carbonate|sarkinite,90,110,-0.1,-1.7,
532137||Pyc Pb|carbonate|calcite,78,121,-9,-10,
338935||Car Lan|carbonate|calcite,150,,-6.4,-20.3,
16395||All Pyc Pb|carbonate|barite,,,-3.6,-8,boiling"""
 terms=dict(zip('All Arm Brt Bsl Cal Car Cu D–H Hem Ins Kut Lan Nad Nas Pb Pya Pyc Rds'.split(),
  'allactite|armangite|barite|barysilite|calcite|caryopilite|native copper|dixenite–hematolite|hematite|inesite|kutnohorite|lanarkite|nadorite|nasonite|native lead|pyroaurite|pyrochroite|rhodochrosite'.split('|'),strict=True))
 a=[]
 for i,line in enumerate(values.splitlines(),1):
  sample,place,assoc,rock,*cells=line.split('|')
  if not sample.startswith('EJ'):sample='SMNH '+sample
  for cell in cells:
   mineral,h1,h2,m1,m2,note=cell.split(',')
   assert not h2 or float(h1)<float(h2)
   assert not m2 or float(m1)>float(m2)
   a.append(dict(key='L'+str(len(a)+1),row=i,sample=sample,location=place,rock=rock,associated_codes=assoc,
    associated=', '.join(terms[k]for k in assoc.split()),host=mineral,th_first_c=h1,th_second_c=h2,tm_first_c=m1,tm_second_c=m2,
    note=note,doi=langdoi,pdf=3,printed=49,table=1))
 save('langban',a)
 assert Counter(t['host']for t in a)==dict(calcite=11,barite=6,sarkinite=3,allactite=3,tilasite=2)
 # Per-host summary from pp. 57–58. Test containment only. Do not assign
 # an individual temperature or model salinity to a particular inclusion.
 bands=[]
 for v in [
  ('allactite',-4.4,-0.4,0.5,8,'Two groups in separate crystals'),
  ('allactite',-10.1,-5.4,9,13,'Two groups in separate crystals'),
  ('sarkinite',-5.5,-0.1,0.2,9,'Separate crystals from different samples'),
  ('sarkinite',-14.4,-7,11,17,'Separate crystals from different samples'),
  ('tilasite',-16.4,-6.5,10,19,'Aggregate for this host')]:
  bands.append(dict(zip(['host','tm_min','tm_max','salt_min','salt_max','scope'],v),unit='eq. wt% (NaCl + CaCl2)',printed=58,pdf=12))
 save('bands',bands)
 tests=[]
 for t in a:
  if t['host']not in ('allactite','sarkinite','tilasite'):continue
  x,y=float(t['tm_second_c']or t['tm_first_c']),float(t['tm_first_c'])
  within=[i for i,v in enumerate(bands,1)if v['host']==t['host']and x>=v['tm_min']and y<=v['tm_max']]
  tests.append(dict(key=t['key'],sample=t['sample'],host=t['host'],tm_min=x,tm_max=y,contained_in=' '.join(map(str,within)),
   caution=''if within else 'Reported span crosses a gap between aggregate groups. No single assignment.'))
 save('containment',tests)
 assert [v['sample']for v in tests if not v['contained_in']]==['SMNH 13635','SMNH 500585 + 500582']
 pair=[t for t in a if t['location']=='Japan–Hindenburg']
 assert len(pair)==2 and all(t['host']=='sarkinite'and t['associated_codes']=='Brt Cal'and t['rock']=='carbonate'for t in pair)
 from decimal import Decimal as D
 comparison=[]
 for k,precision in [('tm','0.2'),('th','1')]:
  (x1,y1),(x2,y2)=[sorted(D(t[k+m+'_c'])for m in ('_first','_second'))for t in pair]
  s=min(y1,y2)-max(x1,x2)
  comparison.append(dict(parameter=k,left=pair[0]['sample'],right=pair[1]['sample'],left_min=x1,left_max=y1,right_min=x2,right_max=y2,
   gap=max(-s,0),overlap=max(s,0),reported_precision=precision,gap_after_expansion=max(-s-2*D(precision),0),units='°C',method_page=51))
 save('contrast',comparison)
 assert comparison[0]['gap_after_expansion']==D('5.9') and comparison[1]['overlap']==20

 # Historical controls and a separate production record. All manual
 # transcriptions bear a file locator, including image-only pages.
 save('workings',[dict(place=k,note=t,scope=s,file=f,pdf=i,locator=v)for k,t,s,f,i,v in [
 ('Japan–Hindenburg','Magnusson suggests two offset parts of one orebody, with about 30 m each of vertical and horizontal displacement.','A structural interpretation. Neither specimen label gives a fault side or elevation.','c23',22,'pp. 22–23, last and first paragraphs'),
 ('Amerika','Exploration at the 185 m level in 1920. The room eventually connected to Irland and Skottland.','This is a working level, not the sampling depth of EJ 0313-1.','c23',23,'Amerikaorten, lower half'),
 ('Irland','The account distinguishes iron and manganese and records northward exploration in 1923.','Connected rooms do not place SMNH 883003 relative to the calcite from Amerika.','c23',23,'Irlandsrummet, middle'),
 ('Collegii','Collegiigruvan in Filipstad is a name lead for SMNH 27347. The point carries a precision class under 50 m.','No chain from the underground specimen to the surface feature established.','lanc',3,'Table 1, row 11 and SGU ORED09467'),
 ('Japan','The historic survey describes the Japan orebody. The sample table gives Japan for one paired entry and Japan? twice.','The question marks belong to the publication. These are internal working names in Sweden.','c23',21,'Japanmalmen'),
 ('Långban','Ore extraction ended in 1957–58. Dolomite continued until 30 June 1972, when the mine closed and was flooded.','Retrospective account of cessation. No claim about water level today.','lpt',1,'G. Breitholtz, April 1982, opening paragraphs')]])
 rows=[]
 for material,tonnes in [('Iron ore',936000),('Manganese ore',513000),('Dolomite',871000)]:
  rows.append(dict(scope='Långban · retrospective account',material=material,period='Mine lifetime',tonnes=tonnes,locator='Breitholtz 1982 · first page',url=urls()['lpt.pdf']+'#page=1'))
 for t in table('Sweden'):
  if t['site_id']in ('SGU-17820104','SGU-17820121'):
   rows.append(dict(scope=t['site_id'],material='Production · main metals '+t['main_metals'],period=t['when_mined'],tonnes=D(t['production_mt'])*10**6,
      locator='production_mt · includes '+t['includes'],url=t['record_url']))
 save('output',rows)
 save('episodes',[dict(theme=k,observation=v,limit=c,pdf=p,locator=l)for k,v,c,p,l in [
  ('Sarkinite','The proposed sequence shows sarkinite twice, before and after barite 2.','Nothing assigns the two Japan–Hindenburg specimens to those episodes.',15,'p. 61 · Fig. 8, lower box'),
  ('Barite','The authors place barite 1 before allactite 1 and barite 2 between allactite 1 and 2.','These are interpreted intervals for fissures, not a sequence observed in every sample.',15,'p. 61 · Fig. 8, lower box'),
  ('Calcite','Two calcite intervals overlap parts of the first two allactite intervals.','Coincidence in a schematic does not order two crystals.',15,'p. 61 · Fig. 8, lower box'),
  ('Boiling','The study associates wide salinity variation in some calcite and barite populations with boiling. It reports roughly 9–15 eq. wt% NaCl + CaCl₂ before and between boiling episodes, within a total 0.5–25 range.','Trapped halite may be accidental. The authors exclude its dissolution temperature from the salinity estimate.',11,'p. 57, right column and p. 60, left column'),
  ('Allactite','The authors flag unusually high homogenization temperatures of 246–270 °C in some inclusions as affected by leakage or other change.','Excluded from their interpretation of formation conditions. Do not substitute those values for Table 1.',12,'p. 58 · left column')]])

def boundaries(original):
 # Distance to the edge of this statistical region is a conservative test,
 # not a distance to an international boundary or coastline.
 if not original:return
 import shapely as sh,pyogrio,pyproj,numpy as np
 m,_,wkb,ar=pyogrio.raw.read('/vsizip/'+(d/'scb.zip').resolve().as_posix())
 reg=dict(zip(dict(zip(m['fields'],ar))['regsokod'],sh.from_wkb(wkb)))
 assert len(reg)==3363
 rows={t['site']:t for t in read('records')+read('field')if t['site']}
 no=[t for t in table('NGU-records')if t['site']]
 lon,lat=(np.array([float(v[k])for v in no])for k in ('longitude','latitude'))
 geod=pyproj.Geod(ellps='WGS84')
 result=[]
 for t in table('point-review'):
  if t['id']not in rows:continue
  r=rows[t['id']]
  p=sh.Point(int(r['east']),int(r['north']))
  area=reg[r['regso']]
  assert p.within(area)
  assert abs(float(t['longitude'])-float(r['longitude']))<1e-6 and abs(float(t['latitude'])-float(r['latitude']))<1e-6
  edge=p.distance(area.boundary)
  precision=r.get('precision','')
  site=name=gap=''
  if t['point_code']=='NO':
   dist=geod.inv(lon,lat,np.full_like(lon,float(t['longitude'])),np.full_like(lat,float(t['latitude'])))[2]
   i=dist.argmin()
   gap=round(dist[i],2);site=no[i]['site'];name=no[i]['name']
  result.append(dict(site=r['site'],name=r['name'],point_code=t['point_code'],reason=t['reason'],municipality=r.get('municipality',''),regso=r['regso'],
   containing=r.get('containing',''),edge_m=round(edge,3),precision=precision,beyond_class=int(edge>=int(precision))if precision else '',
   neighbour=site,neighbour_name=name,separation_m=gap))
 save('regions',result)
 print('RegSO',Counter((v['point_code'],v['beyond_class'])for v in result))

def nasa(original):
 s=next(v for v in read('regions')if v['site']=='SWR-OREC02929')
 assert s['neighbour']=='NGM-2715' and s['separation_m']=='1648.86'
 assert sum(int(t['beyond_class'])for t in read('regions'))==530
 assert all(key(t['municipality'])==t['containing']for t in read('regions'))
 assert Counter(t['point_code']for t in read('regions'))=={'NO':6,'':526}
 if original:
  from lxml import html
  a=' '.join(html.fromstring((d/'na.html').read_bytes().decode('utf8',errors='replace')).text_content().split())
  v=' '.join(papers('np')[23].split());g=' '.join(papers('np')[24].split())
  for term in ('ligger i Sverige','280 tonn Pb','1 tonn Ag','skjerpet litt','1635','1810'):assert term in a,term
  for term in ('20 000 ton','500 ton bly','1000 kg silver','1637-1806','i Sverige'):assert term in v,term
  assert 'yngre glidsläppor' in g
 save('nasa',[dict(survey='SGAB PRAP 90008',year='1990',locator='§6.2.17 · pp. 24–25',period='1637–1806 in several periods',ore_t='about 20000',lead_t=500,silver_original='1000 kg',silver_t=1,url=urls()['np.pdf']+'#page=24'),
  dict(survey='NGU 2715',year='',locator='Beskrivelser · Fritekst',period='1635–1659 and 1770–1810, later attempts',ore_t='',lead_t=280,silver_original='1 t',silver_t=1,url=urls()['na.html'])])

def originals():
 survey();fieldfiles();citations();ore();distances()
 sources_table()
def sources_table():
 sources=[];u=urls()
 for k in main+'map.pdf st.pdf ie.pdf gr.json lanc.pdf la.json lp.pdf lp2.pdf lpl.html lpt.pdf c23.pdf np.pdf na.html'.split():
  b=(d/k).read_bytes()
  assert b and (not k.endswith('.pdf')or b.startswith(b'%PDF'))
  sources.append(dict(file='stripa92/'+k,url=u[k],bytes=len(b),sha256=sha(b)))
 save('sources',sources)
def build(original=False):
 if original:originals()
 trials();evidence(original);langban(original);boundaries(original);nasa(original)
 counts=dict(alphabet=4257,books=3013,border=24,field=22,index=4157,nearest=2851,neighbours=8613,ore=707,pairs=159,
    recheck=11,records=24262,references=88156,strip=31,terms=130,windows=54,legend=6,growth=4,periods=2,fluids=3,mixtures=4,calcite=4,sources=33,langban=25,bands=5,containment=8,contrast=2,workings=6,output=5,episodes=5,regions=532,nasa=2)
 for k,n in counts.items():assert len(read(k))==n,(k,n,len(read(k)))
 a=read('records')
 assert sum(bool(t['site'])for t in a)==16130
 assert all(bool(t['reason'])!=bool(t['site'])for t in a)
 assert sum(int(t['held'])for t in read('border'))==7
 assert {t['id_code']for t in read('border')if int(t['body_support'])}==restored
 assert sum(bool(t['site'])for t in read('field'))==9
 assert sum(bool(t['book'])for t in read('references'))==84868
 assert min(float(t['nearest_m'])for t in read('windows'))==54400.28
 payload={}
 pick={'records':'site reason id_code fid name alternative second field county municipality containing discrepancy_m east north precision economic symbol caption status main other begin end revision host occurrence ore minerals alteration ref_raw ref_label',
       'books':'r_ref_id r_author r_title r_publ r_year r_id url'}
 for k in counts:
  if k in ('alphabet','index','nearest','sources','terms','references','neighbours','pairs','ore'):continue
  a=read(k)
  fields=pick[k].split()if k in pick else list(a[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['links']={Path(t['file']).name:t['url']for t in read('sources')}
 payload['links'].update(api=api)
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Berg.json',b)
 print('Sweden',len(b),'bytes',len(counts),'tables')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Berg*')if p.suffix in ('.csv','.json')}==manifest['berg_audits']
 from study_pack import verify_register
 verify_register(root,'Berg')
 items=[t for t in read('records')+read('field')if t['site']]
 assert {k for k in rows if k.startswith(('SWR-','SDR-'))}=={t['site']for t in items}
 for t in items:
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'Sweden']==r[2:4]
  assert [t['primary'],t['secondary']]==r[4:6] if 'primary'in t else [t['material'],'']==r[4:6]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
