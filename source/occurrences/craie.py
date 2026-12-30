"""BRGM underground quarries and Paris Basin porewater studies."""
from pathlib import Path
import csv,io,sys,math,json,re,gzip,unicodedata
from collections import defaultdict,Counter
from yukon import sha,blob,table
root=Path('../..')
d=Path('craie98')
def read(k):return table('Craie-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Craie-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def digest(t):
 return sha(json.dumps(t,ensure_ascii=False,separators=(',',':'),default=str).encode())
def norm(t):
 return ''.join(x for x in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(x))
def boxes(file):
 import pyogrio,shapely as sh
 meta,_,wkb,cols=pyogrio.raw.read('/vsigzip/'+(d/file).resolve().as_posix(),columns=['code','nom'])
 assert meta['crs']=='EPSG:4326'
 geom=sh.from_wkb(wkb)
 bad=~sh.is_valid(geom)
 geom[bad]=sh.make_valid(geom[bad])
 return list(zip(*cols)),sh.STRtree(geom)
def backgrounds(queries):
 import shapely as sh, yearbook
 pts=sh.points([[t['lon'],t['lat']]for t in queries])
 for f,k in [('communes.gz','commune'),('delegates.gz','delegate'),('dept.gz','department')]:
  codes,index=boxes(f)
  hits=defaultdict(list)
  for i,j in zip(*index.query(pts,predicate='within')):hits[i].append(codes[j])
  for i,t in enumerate(queries):
   group=hits[i]
   t[k]='|'.join(str(v)for v,n in group);t[k+'_name']='|'.join(str(n)for v,n in group)
 world=table('country-coverage')
 _,codes,_=yearbook.spatial([[t['lon'],t['lat'],'','','','','',t['key']]for t in queries],world)
 for t in queries:t['map']=codes.get(t['key'],'')
TYPES={'1':27571,'2':27572,'3':27573,'4':27574,'5':27572,'6':4326,'7':2154,'8':27561}
DEP={'971':'GP','974':'RE'}
SKIP='75 78 91 92 93 94 95'.split()
def unit(k):return DEP.get(k,'FR')
def loadfile(k):
 with (d/(k+'.csv')).open(encoding='utf-8-sig',newline='')as f:
  for i,r in enumerate(csv.DictReader(f,delimiter=';'),2):yield i,r
def prepare(partial=False):
 from pyproj import Transformer
 tr={k:Transformer.from_crs(v,4326,always_xy=True)for k,v in TYPES.items()}
 check={k:Transformer.from_crs(v,27572,always_xy=True)for k,v in TYPES.items()}
 raw=[];groups=[];lookups=[];short={}
 info=json.loads((d/'meta.json').read_bytes())['departemental']
 for key,val in sorted(info.items()):
  dep=key.split()[0]
  link=val['lien']if val and dep not in SKIP else ''
  f=d/(dep+'.csv')
  state='Excluded by portal'if dep in SKIP else 'No file offered'if not link else 'Downloaded' if f.is_file()else 'Unavailable'
  item=dict(dep=dep,name=key.split(' - ',1)[1],state=state,rows=0,quarries=0,private=0,public=0,mapped=0,held=0,materials=0,updated='',link=link)
  groups.append(item)
  if state!='Downloaded':continue
  for i,r in loadfile(dep):
   item['rows']+=1
   if r['typeCaviteAppauvri']!='carriere':continue
   item['quarries']+=1
   if r['confidentialite']!='public':
    item['private']+=1;continue
   item['public']+=1
   item['updated']=max(item['updated'],r['dateMajCavite'])
   code=r['lambertOuvrage'];x=r['xOuvrage'];y=r['yOuvrage']
   a=r['xouvl2e'];b=r['youvl2e']
   key=r['numCavite']
   t=dict(key=key,dep=dep,row=i,number=r['id'],site='',insee=r['numInsee'],bss=r['indiceBSS'],method=r['natureCavite'],status=r['statut'],
    associated=r['caviteAssociee'].strip(','),position=r['positionnementAppauvri'],precision=r['precisionXY'],source=r['sourceCoordonnees'],
    code=code,epsg=TYPES.get(code,''),x=x,y=y,east2=a,north2=b,error_m='',lon='',lat='',updated=r['dateMajCavite'],valid=r['dateValidite'],
    commune='',commune_name='',delegate='',delegate_name='',department='',department_name='',map='',material='',term='',hold='',sha256=digest(r))
   if code in tr and x and y:
    lon,lat=tr[code].transform(float(x),float(y))
    if abs(lon)<=180 and abs(lat)<=90 and (lon or lat):
     t.update(lon=round(lon,8),lat=round(lat,8))
     if a and b:
      t['error_m']=round(math.dist(check[code].transform(float(x),float(y)),(float(a),float(b))),3)
     lookups.append(t)
   raw.append(t)
   short[key]=r['nomCavite']
 print('QUARRIES',len(raw),'unique',len(short),'CRS',Counter(r['code']for r in raw),'candidates',len(lookups),flush=True)
 backgrounds(lookups)
 return raw,groups,short

# Evidence phrases must describe extraction. A rock in the place name alone is insufficient.
LEX=[
 ('Lead | Barite',r'mines? de plomb-barytine'),
 ('Barite',r'(?:mines?|carrieres?)(?: souterraines?)? de baryt(?:e|ine)'),
 ('Gypsum',r'(?:(?:carrieres?|exploitation|extraction|mines?)(?: souterraines?)? de |car_)gypse'),
 ('Slate',r'^(?:anciennes? )?ardoisieres?'),
 ('Chalk',r'carrieres?(?: souterraines?)? de craie'),
 ('Clay',r"(?:puits|carrieres?|galeries|extraction)(?: souterraines?)? (?:d[ '’])?argiles?"),
 ('Limestone',r'carrieres?(?: souterraines?)? de calcaire'),
 ('Marble',r'carrieres?(?: souterraines?)? de marbre'),
 ('Sandstone',r'carrieres? de gres'),
 ('Flint',r'extraction de (?:mines de )?silex'),
 ('Sand',r'^(?:anciennes? )?sablieres?'),
 ('Stone',r'(?:carrieres?|extraction)(?: souterraines?)? de pierre(?:s? a batir)?')]
def identify(label):
 text=norm(label)
 if re.search(r'\?|suppos|presum|probable|possible|suspect|incertain|doute|peut.etre',text):return '',''
 for material,phrase in LEX:
  m=re.search(phrase+r'\b',text)
  if m:return material,m[0]
 return '',''
def reason(t):
 if not t['lon']:return 'Unresolved grid or missing point'
 if t['position'] not in ('precis','approche'):return 'Location class · '+t['position']
 if not t['precision'] or not 0<=float(t['precision'])<=250:return 'Unspecified or over 250 m'
 if t['error_m']!='' and t['error_m']>2:return 'Grid mismatch'
 if t['department']!=t['dep']:return 'Outside departmental interior'
 if not t['insee']or t['insee']not in (t['commune'],t['delegate']):return 'Commune not confirmed'
 if '|'in t['commune']or not t['commune']:return 'Unresolved current commune'
 if t['code']not in ('6','8')and t['error_m']=='':return 'No second grid'
 return ''
def classify(raw,groups,short):
 by={r['dep']:r for r in groups}
 assert len(raw)==len(short)
 kept={}
 for t in raw:
  k=t['key']
  assert re.fullmatch('[A-Z0-9]{10,15}',k),k
  t['material'],t['term']=identify(short[k])
  t['hold']=reason(t)
  item=by[t['dep']]
  if t['hold']:item['held']+=1
  else:
   item['mapped']+=1
   item['materials']+=int(bool(t['material']))
   t['site']='FQC-'+k
   kept[k]=t
 coord=Counter((t['lon'],t['lat'])for t in kept.values())
 for t in raw:t['same_xy']=coord[(t['lon'],t['lat'])]if t['site']else ''
 print('mapped',len(kept),'blank',sum(not t['material']for t in kept.values()),'distinct',len(coord),'linked',sum(bool(t['associated'])for t in kept.values()))
 print('reasons',Counter(t['hold']for t in raw))
 print('materials',Counter(t['material']for t in kept.values()))
 print('coords',Counter(t['map'] for t in kept.values()),'status',Counter(t['status'] for t in kept.values()),'areas',Counter(unit(t['dep'])for t in kept.values()))
 save('decisions',raw);save('departments',groups)
def urls():
 if '--write'in sys.argv:return json.loads((d/'urls.json').read_bytes())
 return {Path(t['file']).name:t['url']for t in read('sources')}
def extract():
 raw,groups,short=prepare()
 classify(raw,groups,short)
def register(put,links):
 world={r['code']:r['source_label']for r in table('country-coverage')}
 for dep in read('departments'):
  if dep['state']=='Downloaded':links['craie98/'+dep['dep']+'.csv']=dep['link']
 for t in read('decisions'):
  if not t['site']:continue
  k=t['key'];dep=t['dep'];label=t['commune_name'];product=t['material']
  title=label+' · '+(product.lower()+' 'if product else '')+'quarry '+k
  state={'abandon':'Abandoned','activit\u00e9 priv\u00e9e':'Private use','activit\u00e9 pro.':'Professional use'}.get(t['status'],'Undetermined')
  m=t['precision']
  detail=('Precise' if t['position']=='precis'else 'Approximate')+' in survey · '+(m+' m' if float(m)>0 else 'accuracy 0 unspecified')+' · '+t['source']
  if int(t['same_xy'])>1:detail+=' · '+t['same_xy']+' entries at this position'
  if t['commune']!=t['insee']:detail+=' · delegated or associated commune'
  if t['map']!=unit(dep):detail+=' · coarse map differs from detailed commune'
  put(t['site'],'FQC',float(t['lon']),float(t['lat']),world[unit(dep)],t['department_name'],title,state,product,'','Underground quarry',
   'https://fiches-risques.brgm.fr/georisques/cavite/'+k,t['term'],position=detail,file='craie98/'+dep+'.csv',
   locator='BRGM · record '+t['row']+' · '+t['insee']+' · '+t['method'],dated='Updated '+t['updated'])

def sources():
 u=urls()
 fs='inv.html terms.html license.html meta.json formats.json base.js services.json dept.json etalab.html communes.gz delegates.gz dept.gz groix.pdf bl.pdf orage.pdf se.html se.pdf se21.pdf s23.gz s26d.gz t26d.gz caddir.html'.split()
 reg={t['file']:t for t in table('regional-sources')}
 items=[]
 for k in fs:
  b=(d/k).read_bytes()
  assert not k.endswith('.pdf')or b.startswith(b'%PDF-')
  items.append(dict(file='craie98/'+k,url=u[k],sha256=sha(b),bytes=len(b)))
 for k in ['grand-est.zip','literature/ign/lots.json.gz','literature/ign/sites.json','literature/ign/sites2.json']+['craie98/'+t['dep']+'.csv'for t in read('departments')if t['state']=='Downloaded']:
  r=reg[k]
  assert sha(Path(k).read_bytes())==r['sha256']
  items.append(dict(file=k,url=r['input_or_query'],sha256=r['sha256'],bytes=r['bytes']))
 save('sources',items)

def assays():
 import subprocess
 b=subprocess.check_output(['pdftotext','-f','195','-l','195','-layout','-enc','UTF-8',str(d/'bl.pdf'),'-'])
 lines=[' '.join(s.split())for s in b.decode('utf8').splitlines()if s.strip()]
 hosts=[];samples=[];pops=[]
 def block(first,n):
  j=next(i for i,t in enumerate(lines)if t.startswith(first))
  assert lines[j+n].startswith('Table V-')
  return lines[j:j+n]
 for k,part in enumerate([block('PPA 134',24),block('PAX 324',4)],1):
  for i,s in enumerate(part,1):
   m=re.fullmatch(r'(.+?) (Calcite|id\.|Quartz|Celestite) (.+?) (Vug|Hydraulic breccia|Compaction crack|Moldic porosity) (.+)',s)
   name,host,unit,texture,tail=m.groups()
   ref='V-'+str(k)+'/'+str(i)
   host='Calcite' if host=='id.' else host
   a=dict(id=ref.replace('/','-'),locator=ref,sample=name,host=host,unit=unit,texture=texture,mg='',umol='',dD='',O18_solid='',O18_water35='',Cl_cell='',group='',line_sha256=sha(s.encode()))
   if k==1:
    mass,water,dd,oxygen,model,tail=tail.split(' ',5)
    a.update(mg=mass,umol=water,dD=dd,O18_solid=oxygen,O18_water35=model)
   if tail!='id.':
    code='R'+str(len(pops)+1)
    r=re.fullmatch(r'(\d+)(?: - (\d+))? \((\d+)\)',tail)
    if r:lo,hi,n=r.groups();hi=hi or lo
    else:assert tail=='unknown (Fe-calcite)';lo=hi=n=''
    pops.append(dict(id=code,locator=ref,sample=name,host=host,unit=unit,texture=texture,Cl_mmol_L=tail,low=lo,high=hi,n=n,rows=0))
   else:assert (a['host'],a['unit'],a['texture'])==tuple(pops[-1][h]for h in ('host','unit','texture'))
   a.update(Cl_cell=tail,group=code)
   pops[-1]['rows']+=1
   samples.append(a)
 for i,s in enumerate(block('PAX 380 m Calcite',9),1):
  m=re.fullmatch(r'(\S+) (\d+ m|id\.) (.+?) (Vug|id\.|Compaction crack|Moldic infilling) (id\.|.+? Oxfordian|Bajocian) (\S+) (\S+) (\S+) (\S+)',s)
  a,b,c,e,f,g,h,j,k=m.groups()
  row=dict(id='I'+str(i),locator='V-3/'+str(i),hole=a,depth=b,host=c,texture=e,unit=f,d13C=g,O18_solid=h,O18_water35=j,Sr87_86=k,line_sha256=sha(s.encode()))
  row['inherited']='|'.join(h for h,v in row.items()if v=='id.')
  for key in row['inherited'].split('|'):
   if key:row[key]=hosts[-1][key]
  hosts.append(row)
 save('isotopes',hosts);save('assays',samples);save('fluids',pops)
 print('Raman',[(t['id'],t['sample'],t['n'])for t in pops],sum(int(t['n']or 0)for t in pops))
def contrasts():
 from itertools import combinations
 out=[]
 a=[t for t in read('fluids')if t['n']]
 for i,(r,s) in enumerate(combinations(a,2),1):
  def gap(l,h):
   return round(max(float(z['low'])for z in (r,s))*l-min(float(z['high'])for z in (r,s))*h,3)
  out.append(dict(id=i,a=r['id'],b=s['id'],gap_mmol_L=gap(1,1),expanded_gap=gap(.9,1.1),
    same_unit=int(r['unit']==s['unit']),same_host=int(r['host']==s['host']),same_core_depth=int(r['sample'].removesuffix(' -1')==s['sample'])))
 print('ranges',len(out),sum(t['gap_mmol_L']>0 for t in out),sum(t['expanded_gap']>0 for t in out),[r for r in out if r['same_core_depth']])
 save('contrasts',out)
def textures():
 a=[
 ('PAX 324 m','A–B','Spar 1','Chalcedony','Fringes over the first calcite lining','Sequence'),
 ('PAX 324 m','A–B','Chalcedony','Microquartz','A gradual transition is possible. No hiatus required.','Sequence'),
 ('PAX 324 m','A–B','Microquartz','Celestite','Sulfate occupies the remaining space.','Infill'),
 ('EST205','C','Lamellar precursor','Silica','Crystal outlines remain. Gypsum or anhydrite proposed on PDF 200.','Interpretation'),
 ('EST205','D','Calcite core','Calcite rim','Stain changes across the crystal. The author infers increasing Fe/Mg.','Zoning'),
 ('EST205','D','First calcite','Chalcedony','Silica cuts the early spar fringe.','Cut'),
 ('EST205','D','Chalcedony','Euhedral quartz','Sequence follows PDF 196. Caption D alone is ambiguous about the quartz.','Text'),
 ('PAX 380 m','E','Quartz','Calcite spar','Calcite sits on a quartz face. The caption does not name a spar generation.','Overgrowth'),
 ('EST413 376 m','F','Celestite','Spar 2','A younger calcite vein cuts the sulfate.','Cut'),
 ('EST413 376 m','F','Chalcedony','Spar 2','The same vein crosses the silica.','Cut')]
 save('growth',[dict(id=i,site=s,figure='V-2'+f,earlier=x,later=y,evidence=e,kind=k,page=197,caption=198 if f in ('E','F')else 197)for i,(s,f,x,y,e,k)in enumerate(a,1)])

def project():
 from pyproj import Transformer
 return Transformer.from_crs(4326,2154,always_xy=True).transform
def detailed():
 import workings
 m,gs,props=workings.features('grand-est.zip','/dataset/carr_s_r44.shp')
 assert m['crs']=='EPSG:2154'
 return {'FGE-'+v:g for v,g in zip(props['Cd_AIOT'],gs)}
def mapped():return [t for t in read('decisions')if t['site']]
def census():
 import ign,shapely as sh
 from pyproj import Geod
 pr=project()
 geod=Geod(ellps='WGS84')
 pts=mapped()
 xs=[float(t['lon'])for t in pts];ys=[float(t['lat'])for t in pts]
 xy=sh.points(*pr(xs,ys))
 ig={r['site']:g for r,_,g in ign.features()if r['site']and not r['fictif']and r['code']=='FR'}
 fg=detailed()
 ids=list(ig)+list(fg)
 polys=list(ig.values())+list(fg.values())
 inside=[]
 for i,j in sorted(zip(*sh.STRtree(polys).query(xy,predicate='within'))):
  t=pts[i];distance=xy[i].distance(polys[j].boundary)
  inside.append(dict(site=t['site'],outline=ids[j],lon=t['lon'],lat=t['lat'],same_xy=t['same_xy'],edge_m=round(distance,3),precision=t['precision'],
     margin='unspecified'if not float(t['precision'])else 'exceeds'if distance>float(t['precision'])else 'within'))
 print('outlines',len(ig),len(fg),len(inside),len({r['site']for r in inside}),len({r['outline']for r in inside}),Counter(r['margin']for r in inside))
 if inside:save('inside',inside)
 # Use all ellipsoidal distances for the final nearest. A latitude filter is unnecessary for 1,896 positions.
 coords={}
 lists=defaultdict(dict)
 for t in table('Overprint-records'):
  x,y=float(t['longitude']),float(t['latitude'])
  k=t['position']
  if k in coords:assert coords[k][:2]==(x,y)
  else:
   ds=geod.inv([x]*len(xs),[y]*len(ys),xs,ys)[2]
   m=min(ds);near=[pts[i]['site']for i,v in enumerate(ds)if abs(v-m)<1e-6]
   coords[k]=x,y,round(m,3),'|'.join(near)
  lists[t['candidate']][k]=t
 save('positions',[dict(position=k,lon=x,lat=y,metres=m,nearest=near)for k,(x,y,m,near)in coords.items()])
 cases=[]
 for k,a in sorted(lists.items()):
  m,p=min((coords[key][2],key)for key in a)
  cases.append(dict(candidate=k,mineral=a[p]['mineral'],positions=len(a),closest=p,nearest=coords[p][3],metres=m,
    km1=sum(coords[i][2]<=1000 for i in a),km5=sum(coords[i][2]<=5000 for i in a)))
 save('cases',cases)
 print('screens',len(coords),sorted((r['metres'],r['candidate'])for r in cases)[:5])
 ira=[t for t in table('Overprint-records')if t['candidate']in ('L38','L39')]
 group=defaultdict(dict)
 for t in ira:group[t['code']][t['candidate']]=t
 quarries=[r for r in table('IGN')if r['insee']=='56162'and r['site']]
 icpe={r['site']:sh.Point(float(r['x_2154']),float(r['y_2154']))for r in table('ICPE')if r['insee']=='56162'}
 rows=[];tests=[]
 def compare(key,point):
  for r in quarries:
   g=ig[r['site']]
   tests.append(dict(key=key,outline=r['site'],name=r['name'],east=round(point.x,2),north=round(point.y,2),inside=int(point.within(g)),edge_m=round(point.distance(g.boundary),2)))
 for key,ab in group.items():
  a,b=ab['L38'],ab['L39']
  for h in ('longitude','latitude','name','position','original_row','strict_mapped_list'):assert a[h]==b[h]
  x,y,m,near=coords[a['position']]
  compare(key,sh.Point(pr(x,y)))
  setting='Beach'if 'Beach Alluvials'in a['name']else 'Creek'if 'Creek Alluvials'in a['name']else 'Groix'if 'Groix Island'in a['name']else 'Quarry'if 'Quarry'in a['name']else 'Other'
  rows.append(dict(med=key,position=a['position'],row=a['original_row'],name=a['name'],lon=x,lat=y,setting=setting,
   staurolite=a['evidence'],kyanite=b['evidence'],strict=a['strict_mapped_list'],nearest=near,metres=m))
 for s,p in icpe.items():compare(s,p)
 print('settings',Counter((r['setting'],r['staurolite'])for r in rows),'in',[(r['key'],r['outline'],r['edge_m'])for r in tests if r['inside']])
 save('lists',rows);save('quarries',tests)

def stations():
 # Manual cells. Printed p.79, table 5, analyses by H. Chevance. Dash=trace, dot=empty.
 headers='station heavy_sand epidote rutile staurolite kyanite garnet magnetite ilmenite'.split()
 vals=[
 '1 38.4 51.8 - . - 8.0 12.0 16.0','6 72.7 1.8 0.3 - . 80.0 13.4 1.1',
 '10 52.2 19.5 1.7 . . 25.0 16.5 36.0','15 83.8 1.4 0.4 - - 55.0 13.0 27.8',
 '18 73.8 3.1 0.8 1.1 - 78.0 2.0 12.5','22 94.9 0.3 0.5 0.7 - 50.0 1.8 44.7',
 '23 73.3 1.1 0.8 2.2 - 81.0 2.8 9.1','25 94.8 0.4 0.8 0.4 - 67.0 5.1 25.0',
 '29 54.6 2.0 0.7 - . 88.5 2.0 2.7','32 85.8 7.0 0.7 1.4 - 71.0 2.3 5.3',
 '33 62.2 5.4 0.9 0.9 - 74.0 1.8 9.5','38 80.1 1.7 0.6 5.1 - 61.0 19.9 6.7']
 out=[]
 for col,line in enumerate(vals,1):
  t=dict(zip(headers,line.split(),strict=True))
  out.append({k:{'-':'trace','.':'blank'}.get(v,v)for k,v in t.items()}|dict(column=col,pdf=78,table=5))
 save('sands',out)

def parcels():
 import shapely as sh
 pr=project()
 def project_shape(g):return sh.transform(g,pr,interleaved=False)
 def rings(g):
  assert g.geom_type=='Polygon'and not g.interiors
  return [[round(x,2),round(y,2)] for x,y in g.exterior.coords]
 def lots(f):
  for i,t in enumerate(json.loads(gzip.decompress(f.read_bytes()))['features'],1):
   q=t['properties']
   yield q['id'],q['contenance'],i,project_shape(sh.geometry.shape(t['geometry'])),digest(t)
 # Orders, Jan 2007 p.4, Nov 2021 p.3. Use the eight full parcels only for an outer envelope.
 full=[70590,38729,4344,41772,44286,45347,25942,7965]
 part=[52440,38729,4344,22895,26420,27070,25942,7965]
 keys=['52476000ZC0004']+['524760000C0'+str(k)for k in (609,610,*range(628,633))]
 assert sum(full)==278975 and sum(part)==205805
 save('orders',[dict(date='2007-01-30',pdf='se.pdf',page=4,article=1,authorized_m2=278975,extraction_m2=116652,mean_t_y=300000,maximum_t_y=450000,kW=500),
   dict(date='2021-11-08',pdf='se21.pdf',page=3,article=2,authorized_m2=205805,extraction_m2=59665,mean_t_y=180000,maximum_t_y=270000,kW=401)])
 id='FGE-0005702937'
 g=detailed()[id]
 t,=[r for r in table('workings')if r['site_id']==id]
 a,=[r for r in table('ICPE')if r['candidate']==id]
 assert t['data_row']=='53'and a['s3ic']=='0057.02937'
 pts={'ORAGE':sh.Point(pr(5.647,48.226)),id:sh.Point(pr(float(t['longitude']),float(t['latitude']))),
      'ICPE':sh.Point(float(a['x_2154']),float(a['y_2154']))}
 rect=project_shape(sh.box(5.6465,48.2255,5.6475,48.2265))
 # Durand et al. p.2 prints 845.8 / 64.2 without identifying the grid.
 # Test a kilometre reading on NTF Lambert Nord France (unprefixed local northing).
 from pyproj import Transformer
 local=Transformer.from_crs(27561,2154,always_xy=True).transform
 pts['Guide']=sh.Point(local(845800,64200))
 box=sh.transform(sh.box(845750,64150,845850,64250),local,interleaved=False)
 polys=[];stations=[];plan=dict(dreal=rings(g),rounding=rings(rect),grid=rings(box),parcels={})
 for year,f in [('2023',d/'s23.gz'),('2026',d/'s26d.gz')]:
  features=list(lots(f));geoms=[]
  for key,area,new in zip(keys,full,part):
   _,ref,i,poly,dig=next(r for r in features if r[0]==key)
   assert ref==area
   geoms.append(poly)
   polys.append(dict(id=year+'-'+key,year=year,file=f.name,feature=i,key=key,lot_m2=area,authorized21_m2=new,polygon_m2=round(poly.area,2),
    intersect_m2=round(poly.intersection(g).area,2),sha256=dig))
   if year=='2026':plan['parcels'][key]=rings(poly)
  whole=sh.union_all(geoms)
  for k,p in pts.items():
   hit,=[r[0]for r in features if r[3].contains(p)]
   test={'ORAGE':rect,'Guide':box}.get(k)
   stations.append(dict(id=k+'-'+year,year=year,key=k,parcel=hit,east=round(p.x,3),north=round(p.y,3),dreal_m=round(g.distance(p),2),
    full_m=round(whole.distance(p),2),dreal_edge_m=round(g.boundary.distance(p),2),from_orage_m=round(pts['ORAGE'].distance(p),2),
    rounding_dreal_m=round(g.distance(test),2)if test is not None else '',rounding_full_m=round(whole.distance(test),2)if test is not None else '',
    box_dreal_pct=round(100*g.intersection(test).area/test.area,3)if test is not None else '',
    box_full_pct=round(100*whole.intersection(test).area/test.area,3)if test is not None else '',
    dreal_m2=round(g.area,1),percent_inside=round(100*whole.intersection(g).area/g.area,3)))
 print('lots',[(t['parcel'],t['dreal_m'],t['full_m'],t['rounding_dreal_m'],t['rounding_full_m'],t['percent_inside'])for t in stations])
 save('parcels',polys);save('field',stations)
 blob(root/'Vugg-Craie-plan.json',(json.dumps(plan,separators=(',',':'))+'\n').encode())
 codes,tree=boxes('communes.gz')
 by={k:i for i,(k,_)in enumerate(codes)}
 border=[];mc={}
 for t in mapped():
  if t['map']=='FR':continue
  g=project_shape(tree.geometries[by[t['commune']]])
  p=sh.Point(pr(float(t['lon']),float(t['lat'])))
  if t['map']=='MC':mc[t['site']]=p
  assert g.contains(p)
  border.append(dict(site=t['site'],map=t['map'],commune=t['commune'],name=t['commune_name'],distance_to_edge_m=round(p.distance(g.boundary),2),precision=t['precision']))
 save('borders',border)
 records=[]
 for f in [Path('literature/ign/lots.json.gz'),d/'t26d.gz']:
  for key,area,i,g,dig in lots(f):
   for site,p in mc.items():
    if g.contains(p):
     records.append(dict(site=site,file=f.name,feature=i,parcel=key,area_m2=area,edge_m=round(p.distance(g.boundary),2),sha256=dig))
 save('turbie',records)
 print('Turbie',[(t['site'],t['parcel'],t['edge_m'])for t in records])
def bearings():
 import numpy as np,shapely as sh
 rows=sorted([r for r in mapped()if r['material']=='Lead | Barite'],key=lambda t:t['site'])
 assert [r['key']for r in rows]==['LROAA000'+str(v)for v in range(1102,1112)]
 assert {r['precision']for r in rows}=={'25'}
 pts=np.array([(float(t['east2']),float(t['north2']))for t in rows])
 # Single linkage. Stop before the final joining edge.
 sets=[{i}for i in range(len(rows))]
 for m,i,j in sorted((math.dist(a,b),i,j)for i,a in enumerate(pts)for j,b in enumerate(pts[:i])):
  x=next(s for s in sets if i in s);y=next(s for s in sets if j in s)
  if x is y:continue
  if len(sets)==2:break
  x.update(y);sets.remove(y)
 out=[]
 def fit(name,indices,direction=None):
  a=pts[sorted(indices)]
  mean=a.mean(axis=0);q=a-mean
  v=np.linalg.svd(q,full_matrices=False)[2][0]if direction is None else direction
  if v[0]<0:v=-v
  along=q@v
  cross=q@np.array([-v[1],v[0]])
  hull=np.array(sh.MultiPoint(a).convex_hull.exterior.coords)
  shortest=min(np.ptp(q@np.array([-dy,dx]))/math.hypot(dx,dy)for dx,dy in np.diff(hull,axis=0))
  start=mean+v*min(along);end=mean+v*max(along)
  rnd=lambda x:round(float(x),3)
  out.append(dict(id=name,members='|'.join(rows[i]['key'][-4:]for i in sorted(indices)),n=len(a),deg=rnd(math.degrees(math.atan2(*v))%180),
    rms_m=rnd(np.mean(cross**2)**.5),span_m=rnd(np.ptp(along)),width_m=rnd(np.ptp(cross)),min_width_m=rnd(shortest),bridge_m=rnd(m),
    x0=rnd(start[0]),y0=rnd(start[1]),x1=rnd(end[0]),y1=rnd(end[1])))
 allpts=set(range(len(pts)))
 fit('all',allpts)
 fit('grid110',allpts,np.array([math.sin(math.radians(110)),math.cos(math.radians(110))]))
 for n,v in zip(('west','east'),sorted(sets,key=min)):fit(n,v)
 for i in allpts:fit('omit'+rows[i]['key'][-4:],allpts-{i})
 save('angles',out)
 print('axes',[(t['id'],t['deg'],t['width_m'],t['min_width_m'])for t in out[:4]],out[0]['bridge_m'])

counts=dict(angles=14,assays=28,borders=50,cases=54,contrasts=120,decisions=36531,departments=106,field=8,fluids=17,growth=10,inside=80,
 isotopes=9,lists=23,orders=2,parcels=16,positions=1896,quarries=75,sands=12,sources=117,turbie=4)
def build(original=False):
 if original:
  sources();extract();parcels();assays();census()
 textures();contrasts();stations();bearings()
 a=mapped()
 assert len(a)==30910 and len({(t['lon'],t['lat'])for t in a})==29986
 assert sum(not t['material']for t in a)==30688 and sum(bool(t['error_m'])for t in a)==30792
 assert all(unit(t['dep'])=='FR' and t['commune'] and (not t['error_m']or float(t['error_m'])<=.708)for t in a)
 assert {r['parcel']for r in read('turbie')}=={'06150000AB0440'}
 assert {r['key']for r in read('field')if float(r['full_m'])==0}=={'FGE-0005702937','Guide'}
 assert all(t['parcel']=='524760000C0609'and 68<float(t['box_dreal_pct'])<69 for t in read('field')if t['key']=='Guide')
 assert all(float(t['rounding_full_m'])>20 for t in read('field')if t['key']=='ORAGE')
 assert sum(int(t['n']or 0)for t in read('fluids'))==109
 assert [t['id']for t in read('contrasts')if t['same_core_depth']=='1']==['75']
 assert sum(float(t['expanded_gap'])>0 for t in read('contrasts'))==60
 assert sum(t['kyanite']!='blank'and t['staurolite']!='blank'for t in read('sands'))==8
 assert all(t['staurolite']==t['kyanite']==('listed'if t['setting']in ('Beach','Creek')else 'unlisted')for t in read('lists'))
 assert all(int(t['km5'])==0 for t in read('cases'))
 assert {t['key']for t in read('quarries')if t['inside']=='1'and t['outline']=='IGN-87159664'}=={'191504','ICPE-0005503176'}
 payload={}
 for k,n in counts.items():
  a=read(k);fields=list(a[0])
  assert len(a)==n,(k,n,len(a))
  if k in ('sources','positions'):continue
  if k=='decisions':
   a=[t for t in a if t['site']and (t['material']=='Lead | Barite'or t['map']!='FR')]
   assert len(a)==60
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')if not t['file'].endswith('.csv')}
 payload['plan']=json.loads((root/'Vugg-Craie-plan.json').read_bytes())
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Craie.json',b)
 print('French quarries and waters',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Craie*')if p.suffix in ('.csv','.json')}==manifest['craie_audits']
 from study_pack import verify_register
 verify_register(root,'Craie')
 a=mapped()
 assert {k for k in rows if k.startswith('FQC-')}=={t['site']for t in a}
 for t in a:
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3:5]==['France',t['material']],(k,r[3:5])
  assert data['regional'][k]['source']=='FQC'
 for t in read('inside'):assert t['site']in rows and t['outline']in rows
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
