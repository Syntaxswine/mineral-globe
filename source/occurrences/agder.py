"""Riksantikvaren individual heritage features, not parent sites or protection zones."""
from pathlib import Path
import csv,io,sys,math,json,re,zipfile,hashlib
from collections import defaultdict,Counter
from yukon import sha,blob,table
import knipan
root=Path('../..')
d=Path('agder100')
db=d/'Kulturminner_0000_Norge_25833_Kulturminner_FGDB.gdb'
def read(k):return table('Agder-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Agder-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
material={2301:'Chert',2302:'Diabase',2303:'Granite',2304:'Greenstone',2305:'Jasper',2306:'Limestone',2307:'Chalcedony',
 2308:'Soapstone',2309:'Quartz',2310:'Quartzite',2311:'Millstone',2312:'Slate',2316:'Silica',2347:'Bog iron',2350:'Feldspar',
 2353:'',2354:'Coal',2356:'Sandstone',2357:'Rhyolite',2359:'Grorudite',2360:'Rock crystal',2361:'',2363:'',2367:'',2370:'Clay',
 2372:'Marble',2374:'',2377:'',20156:''}
filter0='enkeltminneart IN ('+','.join(map(str,material))+')'
def raw(source=db,local=False):
 import pyogrio,shapely as sh
 m,f,g,v=pyogrio.raw.read(source,layer='enkeltminne',where=filter0,return_fids=True)
 assert m['crs']==('EPSG:25832'if local else 'EPSG:25833')
 for i,fid in enumerate(f):
  a={k:knipan.clean(col[i])for k,col in zip(m['fields'],v)}
  yield int(fid),a,sh.from_wkb(g[i]),sha(g[i])
def load(k):return json.loads((d/k).read_bytes())
def codes():
 return {int(t['id'].split('/')[-1]):t['label']for t in load('art.json')['containeditems']if t['id'].split('/')[-1].isdigit()}
def select(a):
 # Require a positive working term. Generic class codes alone can also refer to infrastructure.
 code=int(a['enkeltminneart'])
 name=a['navn'].lower()
 desc=re.sub(r'^beskrivelse fra lokalitet:\s*','',a['informasjon'].lower())
 first=desc[:130]
 scope=name+' '+first
 if a['kulturminneid'] in ('139198-1','139199-1'):return 'Identical outline, name and note under two IDs',''
 if code==2361:return 'Prospect class',''
 if re.search(r'skjerp|skjærp|skj[äe]rp|prøve(?!n som bestemte)|testbrudd|prospekt|røsk|forsøks|undersøkelses|leitegruve',scope):return 'Trial or prospect language',''
 if re.search(r'mulig|mogleg|usikk|uviss|trolig|truleg|kanskje|\?|sagn|segn|planlagt|ikke gjort|naturlig brudd|ikke (?:et |en )?(?:gruve|brudd)|ingen spor',scope):return 'Uncertain wording',''
 if re.search(r'tipp|vogn|transport|stasjon|verksted|smie|tuft\b|fundament|ruin|lager|bygning|arbeidssone|skeidesal|heis|gruvevei|mur\b|ventilasjon|kanal|kirkegård|gruvegangsbru|sjaktbyg|asfaltverk|deponi|slagghaug|tårn|havneanlegg|taubane|avfalls|uslehaug|steinlegging|installasjon|brakke|gruveanlegg|daganlegg',name):return 'Associated structure or dump',''
 if re.match(r'(?:en |ei |et |to |stor |eldre |gammel |liten )*(?:(?:stein|kull|gruve|slagg)?tipp|ruin|lager|tuft\b|sjaktbygg|fundament|bygning|arbeidssone|transport|gruvevogn|ventilasjon|verksted|vinsj|trallebane|avfall|daganlegg|borested|trase|uslehaug|kalkstensrøys|steinlegging|ved gruveinngangen|kullhaug|smie\b)',first):return 'Associated structure or dump',''
 if re.search(r'ventilasjonssjakt|dynamittlager|skrottipp|uslehaug|vognstoll',first):return 'Associated structure or dump',''
 if first.startswith(('uttak av feltspat','produksjon av feltspat')):return '','note · '+first.split('feltspat')[0]+'feltspat'
 test=r'gruv(?:e|a|er|ene|or|en|an|anlegg|eopning\w*|einngang\w*|eåpning\w*|estoll\w*|edrift\w*)\b|grub(?:e|a|er|en)\b|stoll(?:en|er|innslag|inngang)?\b|grua\b|gruveåpning|synk(?:en|er)?\b|sjakt(?:en|er)?\b|dagåpning|brudd(?:et|a|flate\w*|områd\w*|stad\w*|pl[aæ]ss\w*|ene|felt\w*)?\b|(?:stein|dag|kvernsteins|klebersteins|skifer)brot\w*|steinuttak\w*|kvernsteinsberg\w*|leirtak\w*|myrmalmuttak'
 for f,v in [('name',name),('note',first)]:
  match=re.search(test,v)
  if match:return '',f+' · '+match[0]
 return 'No working term in name or opening note',''
def commodity(a):
 k=int(a['enkeltminneart'])
 if material[k]:return material[k],'class'
 s=(a['navn']+' '+a['informasjon'][:120]).lower()
 if a['informasjon'].lower().startswith(('uttak av feltspat','produksjon av feltspat')):return 'Feldspar','explicit extraction'
 for term,val in [('molybdenglans','Molybdenite'),('molybden','Molybdenum')]:
  if re.match(r'(stoll|dagbrot|dagbrudd|gruve) etter '+term+r'\b',a['informasjon'].lower()):return val,'etter '+term
 for stem,val in [('feltspat','Feldspar'),('molybdenglans','Molybdenite'),('molybden','Molybdenum'),('kobber','Copper'),('kopper','Copper'),('kopar','Copper'),('kobolt','Cobalt'),('jernmalm','Iron ore'),('jern','Iron'),('nikkel','Nickel'),('sølv','Silver'),('kull','Coal'),('marmor','Marble'),('kalkstein','Limestone'),('kleberstein','Soapstone'),('granitt','Granite'),('kvarts','Quartz')]:
  hit=re.search(r'\b'+stem+r'[- ]?(?:gruv[eaar]\w*|grube\w*|brudd\w*)',s)
  if hit:return val,hit[0]
 return '',''
def survey():
 import pyproj,shapely as sh,yearbook
 art=codes()
 mun,tree=knipan.municipal()
 pr=pyproj.Transformer.from_crs(25833,4326,always_xy=True).transform
 back=pyproj.Transformer.from_crs(4326,25833,always_xy=True).transform
 result=[];groups=defaultdict(list);ct=Counter()
 for fid,a,geom,h in raw():
  assert geom.is_valid and not geom.is_empty
  pt=geom.representative_point()
  lon,lat=[round(v,8)for v in pr(pt.x,pt.y)]
  code=int(a['enkeltminneart'])
  assert code in material
  item=a['kulturminneid'];assert re.fullmatch(r'\d+-\d+',item)
  parent=a['lokalitetid'];assert a['linkkulturminnesok']=='https://kulturminnesok.no/ra/lokalitet/'+parent
  comm=a['kommune'];sj=comm=='2100';country='SJ'if sj else'NO'
  why,cue=select(a)
  val,basis=commodity(a)
  p=sh.Point(back(lon,lat))
  ids=tree.query(p,predicate='within')
  area=str(mun['kommunenavn'][ids[0]])if len(ids)==1 else ''
  num=str(mun['kommunenummer'][ids[0]])if len(ids)==1 else ''
  if sj:
   assert 73<lat<82 and 8<lon<36
   area='Svalbard'
  elif num!=comm:why='Municipality mismatch'
  if not geom.contains(p):why='Outside after rounding'
  t=dict(fid=fid,item=item,local=a['lokalid'],parent=parent,site='',country=country,municipality=area,commune=comm,polygon_unit=num,
    name=a['navn'],art=code,label=art[code],material=val,basis=basis,cue=cue,reason=why,parts=0,
    east=round(pt.x,4),north=round(pt.y,4),lon=lon,lat=lat,map='',area_m2=round(geom.area,2),margin_m=round(geom.boundary.distance(pt),4),
    captured=a['datafangstdato'][:10],updated=a['oppdateringsdato'][:10],extracted=a['datauttaksdato'][:10],accuracy=a['noyaktighet'],method=a['malemetode'],
    period=a['datering'],source=a['linkkulturminnesok'],text_sha256=sha(a['informasjon'].encode()),attributes_sha256=knipan.digest(a),geometry_sha256=h)
  result.append(t);groups[item].append(t)
 _,maps,_=yearbook.spatial([[r['lon'],r['lat'],'','','','','',r['fid']]for r in result],table('country-coverage'))
 for k,rows in groups.items():
  eligible=[]
  for r in rows:
   r['parts']=len(rows);r['map']=maps.get(r['fid'],'')
   if not r['reason']:eligible.append(r)
  if not eligible:continue
  winner=max(eligible,key=lambda t:(t['area_m2'],-t['fid']))
  for t in eligible:
   if t==winner:t['site']='RAK-'+k
   else:t['reason']='Another polygon for the same heritage ID'
 save('records',result)
 selected=[t for t in result if t['site']]
 print('classes',Counter(t['reason']for t in result))
 print('included',len(selected),Counter((t['country'],t['map'])for t in selected),'materials',sum(bool(t['material'])for t in selected))
 print('ids',len(groups),len({t['parent']for t in selected}),'distinct',len({(r['lon'],r['lat'])for r in selected}))
 print('Svalbard',Counter(t['reason']for t in result if t['country']=='SJ'))
 print('Iveland',len([t for t in selected if t['commune']=='4218']))
def mapped():return [r for r in read('records')if r['site']]
def register(put,links):
 u=load('urls.json')if (d/'urls.json').exists()else {Path(t['file']).name:t['url']for t in read('sources')}
 for k in ['ra.json','rafeed.xml','raa.zip','ra.pdf','art.json','license.html']:links['agder100/'+k]=u[k]
 for t in mapped():
  pos='Within mapped heritage feature'
  if t['map']!=t['country']:pos+=' · coarse boundary differs'
  put(t['site'],'RAK',float(t['lon']),float(t['lat']),'Norway'if t['country']=='NO'else'Svalbard and Jan Mayen',t['municipality'],
   t['name']or t['municipality']+' · '+t['label']+' '+t['item'],'Heritage record',t['material'],'',t['label'],t['source'],t['label'],
   position=pos,file='agder100/raa.zip',locator='Riksantikvaren · enkeltminne '+t['item']+' · FID '+t['fid'],dated='National feed · 28 Dec 2026')

def sources():
 u=load('urls.json')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')if r['file'].startswith('agder100/')}
 keys='ra.json rafeed.xml raa.zip iv.zip ra.pdf art.json spec.html license.html 8152.html 8153.html 8154.html 8172.html 37223.html 8085.html iveland.html'.split()
 out=[dict(file=(d/k).as_posix(),url=u[k],locator='enkeltminne · national EPSG:25833 or Iveland EPSG:25832'if k.endswith('.zip')else '',
  bytes=(d/k).stat().st_size,sha256=sha((d/k).read_bytes()))for k in keys]
 for r in knipan.read('sources'):
  if Path(r['file']).name in ('b.pdf','bj.pdf','mega.pdf','peg.pdf','nmunicipal.zip','mmc1.xlsx'):out.append(r)
 for r in table('NGU-sources'):
  if r['file']in ('alpi91/f40280.html','alpi91/f40281.html'):out.append(dict(r,locator='Gilderdalen · NGU-gilder'))
 p=Path('alpi91/got.pdf')
 out.append(dict(file=p.as_posix(),url='https://repository.geologyscience.ru/server/api/core/bitstreams/ddaa24e6-15c0-4f0f-bf15-7135036d913b/content',
  locator='10.1016/j.gca.2004.01.003 · Fig 7 PDF 12, Tables 1, 5, 6, §§3.4.1–3',bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
 for t in out:assert sha(Path(t['file']).read_bytes())==t['sha256']
 save('sources',out)
 with zipfile.ZipFile(d/'raa.zip')as z:
  members={Path(x.filename).name:x for x in z.infolist()if not x.is_dir()}
  assert {p.name for p in db.glob('*.gdbtable')}=={k for k in members if k.endswith('.gdbtable')}
  for k,m in members.items():
   with z.open(m)as a,(db/k).open('rb')as b:
    assert hashlib.file_digest(a,'sha256').digest()==hashlib.file_digest(b,'sha256').digest(),k

# PDF page 12, index 0 in pdfimages -f 12 -l 12 -png. Coordinates refer to original stencil, white = ink.
fig={'a':(1229,138.6,[298,369,440,511,581,653,724,795],[1,4,6,4,5,1,3,3]),'b':(1228,74.8,[1678,1734,1790,1845,1901,2793,2848,3072,3127,3183,3239,3296,3351,3406,3463],[5,7,3,2,1,1,3,2,1,6,9,14,4,3,3]),'c':(2663,146.5,[232,294,356,417,479,541,602,662,725,787,848,911],[5,7,5,2,3,2,3,1,1,1,2,1]),'d':(2660,61.4,[2050,2120,2541,2613,2684,2754,2824,2966,3036,3177,3249,3389,3459],[1,1,1,3,3,2,7,3,3,2,1,2,17])}
axes={'a':(193,71,-36,2,'First melting of ice'),'b':(1595,55.8,-7.5,.5,'Final melting of solids'),
 'c':(202,61.7,-56.6,-.1,'CO₂ final melting'),'d':(2015,70.4,-10,2,'Carbonic phase homogenization')}
# Read bottom to top. R has a sparse white line, sometimes crossed. S has wider white gaps and B finer spacing.
fills={'a':'D FDDD FFSBDR SDDD SBDDR R BWR WRR','b':'DDDDD DDDDDDD VRR VR D F FFF SS S SSSSWW SSWWWVVVV WWWWVVVRRRRRRR BRRR BBB SSB',
 'c':'BWRRR WWWWRRR BBWRR RR SSB SS SVV V V V VV V','d':'S S S SBW SSW VV BWWWVVV WVV BVV BB W SW SSSSSBWRRRRRRRRRR'}
legend={'D':('7a','Drag','falling diagonal'),'F':('1b','Frikstadt','rising diagonal'),'W':('4a','Vanne','white'),
 'V':('4b','Vanne','solid'),'R':('15b','Rubicon mine','sparse dash or cross'),'B':('3a','Brattekleiv','fine horizontal'),'S':('2a','Skavdalen','broad horizontal')}
def bars():
 import subprocess,tempfile,numpy as np
 from PIL import Image
 with tempfile.TemporaryDirectory(dir=d)as td:
  subprocess.run(['pdfimages','-f','12','-l','12','-png','alpi91/got.pdf',td+'/s'],check=True)
  with Image.open(td+'/s-000.png')as im:bb=np.asarray(im.convert('L'))>128
 assert bb.shape==(2918,3568)
 rows=[];parts=[]
 q={t['sample']:t for t in table('NGU-quartz')}
 for k,(y,h,xs,counts)in fig.items():
  x0,pitch,t0,step,label=axes[k]
  # Count every printed interval, including empty ones, without using the entered bar centres.
  occupied=[]
  for j in range({'a':14,'b':35,'c':25,'d':21}[k]):
   cx=round(x0+pitch*(j+.5))
   band=bb[y-31:y-13,cx-20:cx+21]
   if band.all(axis=0).any():occupied.append(j)
   else:assert not band.any(),(k,j)
  assert occupied==[round((x-x0)/pitch-.5)for x in xs]
  for x,n,pattern in zip(xs,counts,fills[k].split(),strict=True):
   top=1+int(max(np.flatnonzero(~bb[:y,x-15:x+16].any(axis=1))))
   u=(y-top)/h
   i=round((x-x0)/pitch-.5)
   assert abs((x-x0)/pitch-i-.5)<.1 and abs(u-n)<.09 and n==len(pattern),(k,x,n,pattern,u)
   a,b=sorted(round(t0+step*j,2)for j in (i,i+1))
   key='7'+k+'-'+str(i)
   rows.append(dict(id=key,panel=k,measurement=label,low_C=a,high_C=b,frequency=n,fill_keys=pattern,
    x=x,top=top,axis_y=y,px_per_count=h,height_units=round(u,3),axis_x=x0,px_per_tick=pitch,first_tick_C=t0,step_C=step,
    page=3752,file='alpi91/got.pdf',doi='10.1016/j.gca.2004.01.003'))
   for key2,j in Counter(pattern).items():
    code,locality,symbol=legend[key2]
    s='Qz'+code;r=q[s]
    parts.append(dict(bar=key,panel=k,low_C=a,high_C=b,sample=s,locality=locality,host='smoky quartz'if code in ('1b','4b','15b')else 'quartz',
     symbol=symbol,key=key2,frequency=j,level=pattern.index(key2)+1,interpretation='visual · check sparse fill'if key2=='R'else 'visual legend',
     Na=r['Na'],Cl=r['Cl'],CO2=r['CO2'],CH4=r['CH4'],N2_plus=r['N2_plus'],chemistry='Vugg-NGU-cells.csv · sample × analyte · Tables 5 and 6, separate bulk mol%'))
 save('bars',rows);save('series',parts)
 print('bars',len(rows),'series',len(parts),Counter(v for z in fills.values()for v in z if v!=' '))

def census():
 import shapely as sh,pyproj,numpy as np
 a=mapped()
 by_fid={int(t['fid']):t for t in a}
 geoms={}
 for fid,r,g,h in raw():
  if fid in by_fid:
   t=by_fid[fid];assert t['geometry_sha256']==h
   geoms[t['site']]=g
 assert len(geoms)==len(a)
 sites=list(geoms);tree=sh.STRtree(list(geoms.values()))
 pr=pyproj.Transformer.from_crs(4326,25833,always_xy=True).transform
 xf=pyproj.Transformer.from_crs(25833,25832,always_xy=True).transform
 pt=lambda t:sh.Point(pr(float(t['longitude']),float(t['latitude'])))
 def matches(p,rad):
  return sorted((p.distance(geoms[sites[i]]),sites[i])for i in tree.query(p,predicate='dwithin',distance=rad))
 north=[]
 for t in table('Arctic'):
  if not t['site'].startswith('NPI-'):continue
  p=sh.Point(float(t['east']),float(t['north']))
  assert p.distance(pt(t))<.002
  hits=matches(p,250)
  i=tree.nearest(p);k=sites[i]
  for m,key in hits or [(p.distance(geoms[k]),k)]:
   z=next(t for t in a if t['site']==key);assert z['country']=='SJ'
   north.append(dict(polar=t['site'],mine=t['name'],quality=t['accuracy'],site=key,feature=z['name'],kind=z['label'],
    grid_m=round(m,3),inside=int(geoms[key].contains(p)),within250=int(m<=250),source=z['source']))
 save('north',north)
 print('polar',len(north),Counter(t['inside']for t in north),len({r['polar']for r in north if r['within250']}))
 ng=[]
 for t in table('NGU-records'):
  if not t['site']:continue
  p=pt(t)
  for m,key in matches(p,250):
   ng.append(dict(site=key,ngu=t['site'],source_row=t['key'],name=t['name'],material=t['material'],
    inside=int(geoms[key].contains(p)),grid_m=round(m,3)))
 save('neighbours',ng)
 print('NGU',len(ng),sum(r['inside']for r in ng),len({t['site']for t in ng}),len({t['ngu']for t in ng}))
 geod=pyproj.Geod(ellps='WGS84')
 xs=np.array([float(t['lon'])for t in a]);ys=np.array([float(t['lat'])for t in a])
 coords={};lists=defaultdict(dict)
 for t in table('Overprint-records'):
  k=t['position'];x,y=float(t['longitude']),float(t['latitude'])
  if k not in coords:
   ds=geod.inv(np.full_like(xs,x),np.full_like(ys,y),xs,ys)[2]
   dist=min(ds);near='|'.join(a[i]['site']for i in np.where(abs(ds-dist)<1e-6)[0])
   p=pt(t)if 3<=x<=36 and 57<=y<=82 else None
   hits=matches(p,5000)if p is not None else []
   coords[k]=dict(position=k,lon=x,lat=y,nearest=near,metres=round(dist,3),
     geometry=hits[0][1]if hits else '',grid_m=round(hits[0][0],3)if hits else '',
     within250='|'.join(key for m,key in hits if m<=250),inside='|'.join(key for m,key in hits if m==0 and geoms[key].contains(p)))
  assert (coords[k]['lon'],coords[k]['lat'])==(x,y)
  lists[t['candidate']][k]=t
 save('positions',coords.values())
 cases=[]
 for k,t in sorted(lists.items()):
  v=min((coords[j]for j in t),key=lambda r:r['metres'])
  cases.append(dict(candidate=k,mineral=t[v['position']]['mineral'],positions=len(t),closest=v['position'],nearest=v['nearest'],metres=v['metres'],
   km5=sum(coords[j]['metres']<=5000 for j in t),geometry250=sum(bool(coords[j]['within250'])for j in t),inside=sum(bool(coords[j]['inside'])for j in t)))
 save('cases',cases)
 print('local',[(r['candidate'],r['km5'],r['geometry250'],r['inside'])for r in cases if r['km5']])
 pairs=[];records={(t['candidate'],t['code']):t for t in table('Overprint-records')}
 for r in table('NGU-pairs'):
  def get(k):
   t=records[r['candidate'],r[k]]
   assert t['original_row']==r[k+'_row']
   return coords[t['position']]
  y,n=get('listed'),get('unlisted')
  def common(k):return '|'.join(sorted(set(y[k].split('|')) & set(n[k].split('|'))-{''}))
  pairs.append(dict(row=r['row'],candidate=r['candidate'],trial=r['trial'],listed=r['listed'],unlisted=r['unlisted'],
   y_site=y['geometry'],y_m=y['grid_m'],n_site=n['geometry'],n_m=n['grid_m'],shared250=common('within250'),shared_inside=common('inside')))
 save('pairs',pairs)
 print('shared',sum(bool(t['shared250'])for t in pairs),'same',sum(bool(t['shared_inside'])for t in pairs))
 iv=d/'iv.zip'
 src='/vsizip/'+iv.resolve().as_posix()+'/'+zipfile.ZipFile(iv).namelist()[0].strip('/')
 local={};editions=[]
 for fid,r,g,h in raw(src,True):
  k='RAK-'+r['kulturminneid']
  if k not in geoms:continue
  z=next(t for t in a if t['site']==k)
  assert z['commune']=='4218' and z['updated']==r['oppdateringsdato'][:10] and z['text_sha256']==sha(r['informasjon'].encode())
  diff=g.hausdorff_distance(sh.transform(geoms[k],xf,interleaved=False))
  local[k]=g
  editions.append(dict(site=k,name=z['name'],municipal_fid=fid,national_fid=z['fid'],hausdorff_m=round(diff,5),wkb_sha256=h))
 assert set(local)=={t['site']for t in a if t['commune']=='4218'}
 save('iv',editions)
 print('Iveland',len(editions),max(t['hausdorff_m']for t in editions))
 field(local)

def field(local):
 import shapely as sh,pyproj
 from shapely.affinity import translate
 from shapely.ops import nearest_points
 med=knipan.med();ngu={r['oid']:r for r in table('NGU-records')}
 xy=lambda t:sh.Point(knipan.xy32(t))
 other=next(t for t in table('NGU-gilder')if t['oid']=='40281')
 pts={'N40281':xy(dict(longitude=other['lon'],latitude=other['lat']))}
 n50=next(t for t in knipan.read('iv')if t['local']=='P1024')
 pts['P1024']=sh.Point(float(n50['east']),float(n50['north']))
 sites={
  '226649-1':'189638 189640 144232 189641 N40280 N40281',
  '226650-1':'189638 189640 144232 189641 N40280 N40281',
  '226651-1':'189638 189640 144232 189641 N40280 N40281',
  '226652-1':'189638 189640 144232 189641 N40280 N40281',
  '243757-0':'49725 189412 193277 299367 299368 299592 N8152 N8154 N8153',
  '243807-0':'32427 189645 189678 189679 49716 N37223 P1024',
  '243808-0':'32427 189645 189678 189679 49716 N37223 P1024',
  '243762-0':'189421 35597 32660 49637 299246',
  '243323-0':'47825 N8085','243725-0':'189394 299257'}
 field=[];rings=[]
 for k,s in sites.items():
  g=local['RAK-'+k]
  for part,poly in enumerate(g.geoms):
   assert not poly.interiors
   for j,(x,y,*_)in enumerate(poly.exterior.coords):
    rings.append(dict(item=k,part=part,vertex=j,east=round(x,4),north=round(y,4)))
  for code in s.split():
   name='N50 unnamed mine'if code=='P1024'else 'Gilderdalen child'if code=='N40281'else ngu[code[1:]]['name']if code.startswith('N')else med[code]['name']
   if code not in pts:pts[code]=xy(ngu[code[1:]]if code.startswith('N')else med[code])
   p=pts[code];margin=g.boundary.distance(p)*(1 if g.contains(p)else -1)
   field.append(dict(item=k,code=code,name=name,east=round(p.x,4),north=round(p.y,4),margin_m=round(margin,3),
    edge5='inside'if margin>5 else 'outside'if margin< -5 else 'sensitive',
    locator=('Knipan-iv'if code=='P1024'else 'NGU-gilder'if code=='N40281'else 'NGU-records'if code.startswith('N')else 'Overprint-records · L01')))
 save('points',field);save('rings',rings)
 # Feasible locations for the reference marker given rigid offsets and a buffered mask.
 # Difference vectors for true bearings projected at MED 144232. All sites remain fixed in atlas.
 r=med['144232'];geod=pyproj.Geod(ellps='WGS84');p=pts['144232']
 def shift(deg,m):
  x,y,_=geod.fwd(float(r['longitude']),float(r['latitude']),deg,m)
  return xy(dict(longitude=x,latitude=y))
 fit=[]
 for k,label,codes,ref in [
   ('226649-1','Catalogue 2–4',['189640','144232','189641'],'144232'),
   ('226649-1','Field 2–4',[shift(270,20),'144232',shift(0,100)],'144232'),
   ('243757-0','Amerika and Tunnelen',['49725','299592'],'49725'),
   ('243757-0','NGU 8152 and 8154',['N8152','N8154'],'N8152'),
   ('243808-0','Storsynken',['49716','N37223'],'49716')]:
  p=pts[ref];g=local['RAK-'+k]
  for edge in [-5,0,5]:
   z=g.buffer(edge,quad_segs=48)if edge else g
   allowed=z
   for c in codes:
    a=pts[c]if isinstance(c,str)else c
    allowed=allowed.intersection(translate(z,xoff=p.x-a.x,yoff=p.y-a.y))
   match=nearest_points(p,allowed)[1]if not allowed.is_empty else None
   fit.append(dict(item=k,test=label,ref=ref,buffer_m=edge,feasible_m2=round(allowed.area,3),
     least_shift_m=round(p.distance(match),3)if match is not None else '',
     dx=round(match.x-p.x,3)if match is not None else '',dy=round(match.y-p.y,3)if match is not None else ''))
 save('fit',fit)
 print('fit',[(t['test'],t['least_shift_m'])for t in fit if not t['buffer_m']])
 strips=[]
 for origin,o in [('MED 2471',xy(med['2471'])),('SM1 row 4',sh.Point(433449,6495851)),('Guide p87 PDF',sh.Point(433533,6495839))]:
  for end,b in [('MED 49716',pts['49716']),('NGM-37223',pts['N37223'])]:
   line=sh.LineString([o,b]);mask=line.buffer(125,cap_style='flat')
   for k,g in local.items():
    a=mask.intersection(g).area
    longest=max(line.distance(sh.Point(x,y))for x,y in sh.get_coordinates(g))
    projected=[(x-o.x)*(b.x-o.x)+(y-o.y)*(b.y-o.y)for x,y in sh.get_coordinates(g)]
    full=bool(min(projected)>=0 and max(projected)<=line.length**2)
    strips.append(dict(north=origin,south=end,site=k,area_m2=round(g.area,3),covered_m2=round(a,3),pct=round(100*a/g.area,4),
     width_m=round(longest*2,3)if full else '',coverage='all'if mask.covers(g)else 'partial'if a else 'none'))
 save('strips',strips)
 print('strips',[(r['site'],r['pct'])for r in strips if r['coverage']!='none'])
 print('rings',len(rings),'points',len(field))

# Historical statements are separate from modern features. No sample in Figure 7 has a cut-level join here.
observations=[
 ('Frøyså 3','bj.pdf',10,'220 · 11','Garnet in waste','Dump specimen','No position within the face'),
 ('Frøyså 4','bj.pdf',10,'220–221 · 12','Garnet → dark alteration products','Alteration','Product and original garnet species open'),
 ('Frøyså 4','bj.pdf',10,'220 · 12','Fine green perthite → coarser pink perthite','Author interpretation','Order relative to garnet change unknown'),
 ('Amerika','b.pdf',26,'136 · 13','Green feldspar and tourmaline columns. Graphic intergrowth at the amphibolite contact. Magnetite and pyrite near the margin.','Spatial association','No sequence from proximity'),
 ('North of Amerika','b.pdf',26,'136 · 14','Small trial north of the open cut','Possible continuation','Same dyke suggested only'),
 ('Amerika','bj.pdf',30,'240 · 99','Pegmatite veinlets cut amphibolite','Cross-cutting','No mapped trace of a later fracture'),
 ('Amerika','bj.pdf',31,'240–241 · 99','Fine green perthitic microcline → coarse reddish perthitic microcline','Author interpretation','Colour and texture alone cannot date a fluid event'),
 ('Amerika','raa.zip','','243757-0 · informasjon','Feldspar working. Siderite, thortveitite, ilmenite, gadolinite, pyrite, magnetite and aeschynite reported','Heritage description','No growth order or sampling position'),
 ('Birkeland 2','bj.pdf',31,'241 · 102','Cleavelandite–quartz dyke cuts microcline–quartz pegmatite','Cross-cutting','Keep separate from Birkeland 4'),
 ('Birkeland 2','bj.pdf',31,'241 · 102','Cleavelandite may partly replace microcline','Tentative interpretation','Lilac mica surrounding fractured topaz gives no timing by itself'),
 ('Birkeland 3','bj.pdf',31,'241 · 103','Small younger cleavelandite–quartz dyke cuts microcline–quartz body','Cross-cutting','No correlation established with the event at 2'),
 ('Birkeland 4','raa.zip','','243762-0 · informasjon','Smoky quartz in a feldspar working','Heritage description','Different number from the two documented intersections'),
 ('Pegmatite quartz','got.pdf',11,'3751 · Fig. 6','Later structures cut short type II trails. Type III trails cross earlier populations and grain boundaries.','Relative timing','No trail IDs in Fig. 7'),
 ('Frikstadt 1b','got.pdf',10,'3750 · §3.4.3','Positive final melting interpreted as trace CO₂','Phase interpretation','Table 6 reports bulk CO₂ below detection'),
 ('Vanne','got.pdf',10,'3750 · §3.4.1','Depressed CO₂ melting in smoky quartz suggests minor other volatiles','Author interpretation','Bulk gases cannot locate methane or nitrogen in a particular inclusion'),
 ('Steli','b.pdf',25,'135 · 7','Multiple cuts north of Vestre Frigstad','Name caution','Keep separate from Tveit 3 and from quartz labelled Steli near Dalane')]
def growth():
 save('growth',[dict(id=i,place=place,source=f,pdf=p,locator=l,observation=o,basis=b,limit=n)for i,(place,f,p,l,o,b,n)in enumerate(observations,1)])

counts=dict(sources=24,records=2950,iv=36,pairs=159,positions=1896,cases=54,points=56,rings=247,fit=15,strips=216,
 neighbours=424,north=42,growth=16,bars=48,series=87)
def build(original=False):
 if original:sources();survey();census();bars()
 growth()
 a=mapped()
 assert len({r['site']for r in a})==len({(r['lon'],r['lat'])for r in a})==len(a)==1079
 assert len({r['parent']for r in a})==794 and len({r['item']for r in read('records')})==2938
 assert Counter((r['country'],bool(r['material']))for r in a)=={('NO',True):522,('NO',False):458,('SJ',True):35,('SJ',False):64}
 assert sum(bool(t['inside'])for t in read('positions'))==13 and sum(bool(t['within250'])for t in read('positions'))==72
 assert [t['row']for t in read('pairs')if t['shared_inside']]==['95']
 assert [t['row']for t in read('pairs')if t['shared250']]==['10','11','95']
 assert len({t['polar']for t in read('north')})==27 and sum(int(t['inside'])for t in read('north'))==0
 assert [t['site']for t in read('strips')if t['coverage']=='all']==['RAK-243757-0']*6
 amerika=[t for t in read('strips')if t['site']=='RAK-243757-0']
 assert len({(r['north'],r['south'])for r in amerika})==6 and all(float(r['width_m'])<=250 for r in amerika)
 assert all(float(r['hausdorff_m'])<.001 for r in read('iv'))
 assert sum(int(t['inside'])for t in read('neighbours'))==79
 for k,n in zip('abcd',[27,64,33,46]):
  b=[t for t in read('bars')if t['panel']==k]
  assert sum(int(t['frequency'])for t in b)==n
  for t in b:
   assert sum(int(r['frequency'])for r in read('series')if r['bar']==t['id'])==int(t['frequency'])
 payload={}
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,n,len(rows))
  if k in ('sources','positions'):continue
  if k=='records':
   rows=a;fields='site name source municipality label material basis cue parent item fid area_m2 accuracy captured updated map country'.split()
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Agder.json',b)
 print('Heritage evidence',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Agder*')if p.suffix in ('.csv','.json')}==manifest['agder_audits']
 from study_pack import verify_register
 verify_register(root,'Agder')
 a=mapped()
 assert {k for k in rows if k.startswith('RAK-')}=={t['site']for t in a}
 for t in a:
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==('Norway'if t['country']=='NO'else 'Svalbard and Jan Mayen')and (r[4]or '')==t['material'],(k,r[3:5])
  assert data['regional'][k]['source']=='RAK'
 for t in read('neighbours'):assert t['site']in rows and t['ngu']in rows
 for t in read('north'):assert t['site']in rows and t['polar']in rows
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
