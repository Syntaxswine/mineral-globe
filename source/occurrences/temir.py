"""Kazakhstan e-Qazyna extraction objects, separate from the mine and production inventories."""
from pathlib import Path
from collections import Counter,defaultdict
import re,csv,html,sys,json,hashlib,math,io
root=Path('../..')
d=Path('steppe33')
site='https://traderesources.e-qazyna.kz/ru/traderesources/res-subsoil/res-solid-mineral/'
url=site+'solidmineralobject/list/'
base=site+'Mining/solidmineralobject/list'
contracts=site+'contracts/mining/list'
papers={
 "kuz.pdf": "https://www.gov.kz/uploads/2020/9/16/b2b41560be3edaeddd2f54a25323a920_original.59532024.pdf",
 "kost.pdf": "https://www.gov.kz/uploads/2025/10/9/07deb5818a3dc457fffd49ef9e5e7905_original.8292191.pdf",
 "basin.pdf": "https://hearings.ndbecology.gov.kz/Public/PubHearings/LoadFile/258065",
 "emerald.pdf": "https://ige.org/archivos/laboratorio/esmeraldas_de_Delbegetey_Kazajstan.pdf",
 "eng.pdf": "https://pdfs.semanticscholar.org/3f66/7fb76b48e65275283c086302fd2b041011f5.pdf",
 "kuz22.pdf": "https://ecoportal.kz/Rubric/RubService/LoadFile/19648"
}
def read(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def ref(k):return read(root/('Vugg-'+k+'.csv'))
def rows(k):return ref('Temir-'+k)
def sha(b):return hashlib.sha256(b).hexdigest()
def table(k,q):
 v=list(q);assert v,k
 f=io.StringIO(newline='')
 w=csv.DictWriter(f,fieldnames=list(v[0]),lineterminator='\n')
 w.writeheader();w.writerows(v)
 p=root/('Vugg-Temir-'+k+'.csv')
 raw=f.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv:
  if not p.exists()or raw!=p.read_bytes():p.write_bytes(raw)
 else:assert p.read_bytes()==raw,k
def clean(s):
 return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',s)).split())
def body(k):return (d/k).read_text(encoding='utf-8-sig')
def lists():
 for kind,n in [('objects',17),('mining',4)]:
  for i in range(1,n+1):
   name=kind+(''if kind=='objects'and i==3 or kind=='mining'and i==1 else str(i))+'.html'
   yield kind,i,name,(base if kind=='objects'else contracts)+('?p='+str(i) if i>1 else'')
def official():
 a={};b=[]
 for kind,i,name,loc in lists():
  data=body(name)
  rows=re.findall('<tr\\b[^>]*>.*?</tr>',data,flags=re.S)
  assert len(rows)==(8 if kind=='objects'and i==17 else 11 if kind=='mining'and i==4 else 16),(name,len(rows))
  for j,s in enumerate(rows[1:],1):
   tid=re.search(r'solidmineral(?:object|contract)/list/(\d+)/view',s)[1]
   v=[clean(t)for t in re.findall(r'<td\b.*?>(.*?)</td>',s,re.S)]
   assert v[0]=='Открыть'
   if kind=='objects':
    assert tid not in a and len(v)==4
    a[tid]=dict(key='KZO-'+tid,object_id=tid,name=v[1],kazakh=v[2],listed=v[3],sheet=i,row=j,url=url+tid+'/view')
   else:
    assert len(v)==9
    b.append(dict(key='CT-'+tid,number=v[1],purpose=v[4],issued=v[5].split(' ')[0],begins=v[6].split(' ')[0],term=v[7].split(' ')[0],status=v[8],sheet=i,row=j,url=loc))
 assert len(a)==247 and len(b)==len({t['key']for t in b})==55
 return dict(sorted(a.items())),b
def detail(k):
 s=body('obj'+k+'.html')
 a={p:clean(t) for p,t in re.findall('render-field-name="([^"]+)".*?</label>(.*?)</div></div>',s,re.S)}
 block=re.search(r'wkts="(.*?)" wktsNeighbours',s,re.S)
 return a,json.loads(html.unescape(block[1]))if block else []
# A literal cue indicates a material in the Russian description only. Preserve uncertain spellings.
lexicon={
 'Coal':'угля|углей|уголь|углями|угли|углю|угольного',
 'Methane':'метана','Copper':'меди|медн[а-яё]*|медь|меднорудного|медьсодержащих',
 'Polymetallic':'полиметал[а-яё]*','Gold':'золот[а-яё]*','Vanadium':'ванади[а-яё]*',
 'Mineral pigments':'пигмент[а-яё]*','Molybdenum':'молибден[а-яё]*','Chromium':'хром[а-яё]*',
 'Nickel':'никел[а-яё]*','Cobalt':'кобальт[а-яё]*','Slag':'шлаков|шлака','Asbestos':'асбеста|асбестов',
 'Barite':'барит[а-яё]*','Chalcedony':'халцедон[а-яё]*','Quartz':'кварца|кварцу|кварц',
 'Zinc':'цинк[а-яё]*','Wollastonite':'волластонит[а-яё]*','Phosphate rock':'фосфорит[а-яё]*',
 'Phosphate-siliceous shale':'фосфато-кремнистых сланцев','Coloured stones':'цветных камней',
 'Platinum':'платин[а-яё]*','Mica schist':'слюдяных сланцев','Bauxite':'боксит[а-яё]*','Manganese':'марган[а-яё]*','Silver':'сереб[а-яё]*',
 'Cadmium':'кадми[а-яё]*','Lead':'свин[а-яё]*','Boron':'борных','Celestine':'целестин[а-яё]*',
 'Iron':'желез[а-яё]*','Rare metals':'редких металлов|редкометал[а-яё]*',
 'Tin':'олов[а-яё]*','Tungsten':'вольфрам[а-яё]*','Fluorite':'флюорит[а-яё]*',
 'Salt':'соли|соль','Lithium':'лити[а-яё]*','Tailings':'хвостов|хвосты','Technogenic material':'техногенн[а-яё]*',
 'Titanium':'титан[а-яё]*','Zirconium':'циркон[а-яё]*','Uranium':'уран[а-яё]*',
 'Clays':'глины|глин','Diamond':'алмаз[а-яё]*','Magnesite':'магнезит[а-яё]*',
 'Limestone':'известняк[а-яё]*','Antimony':'сурьм[а-яё]*','Graphite':'графит[а-яё]*'}
def cues(s):
 return {label:m[0]for label,regexp in lexicon.items()if (m:=re.search(r'\b(?:'+regexp+r')\b',s,re.I))}
def docnum(s):
 m=re.search(r'контрак[т]?[ау]?\s*["«№#]?\s*(\d{1,6})(?:\s*[-–]\s*[а-яё-]+)?\s*от\s*(\d\d[.,]\d\d[.,]\d{4})',s,re.I)
 return (m[1],m[2]) if m else ('','')
def spatial():
 import numpy as np,shapely as sh
 from pyproj import Geod
 import footprints as tw
 geod=Geod(ellps='WGS84')
 obj,ct=official()
 register=[];parts=[];held=[];valid=[];mat=[];sources=[]
 def source(k,loc):
  b=(d/k).read_bytes()
  sources.append(dict(file=k,url=loc,bytes=len(b),sha256=sha(b)))
 for _,_,k,loc in lists():source(k,loc)
 for k,loc in papers.items():source(k,loc)
 for t in ct:t['digits']=re.search('[0-9]+',t['number'])[0]
 for rank,(k,t)in enumerate(obj.items(),1):
  fname='obj'+k+'.html'
  purpose=status=hold='';cueset={};n=date='';rings=[];desc='';record='';geoms=[]
  if (d/fname).is_file():
   source(fname,t['url'])
   r,rings=detail(k)
   assert r['flNameRu']==t['name']and r['flNameKz']==t['kazakh']and r['flPurpose']in ('Добыча','Разведка и Добыча'),k
   purpose=r['flPurpose']
   status=r['flStatus']
   desc=r.get('flDescriptionRu','')
   n,date=docnum(desc)
   cueset=cues(desc)
   if 'цинак' in desc and 'мырыш' in r['flDescriptionKz']:cueset['Zinc']='мырыш'
   for label,v in cueset.items():
    col='flDescriptionKz'if v=='мырыш'else'flDescriptionRu'
    assert v in r[col]
    mat.append(dict(key=t['key'],metal_or_material=label,field=col,token=v,field_sha256=sha(r[col].encode())))
   if t['listed']in ('Черновик','Удален'):hold='Draft or deleted'
   if not rings:hold='No geometry'
   record='200'
  else:
   record=(d/('obj'+k+'.code')).read_text().strip()
   assert record=='302',k
   hold='Detail redirected'
  for j,w in enumerate(rings,1):
   g=sh.from_wkt(w)
   assert g.geom_type=='Polygon'and not g.is_empty
   ok=sh.is_valid(g)
   reason=sh.is_valid_reason(g)
   if not ok:hold='Invalid boundary'
   geoms.append(g)
   parts.append(dict(key=t['key'],part=j,valid='yes'if ok else'no',reason=reason,vertex_count=sh.get_num_coordinates(g),
    wkt_sha256=sha(w.encode()),geometry_wkt=w))
  if not hold:
   union=sh.union_all(geoms)
   biggest=max(sh.get_parts(union),key=lambda g:abs(geod.geometry_area_perimeter(g)[0]))
   p=biggest.representative_point()
   assert sh.contains(union,p)
   valid.append((t['key'],union))
  references=[q['key']for q in ct if n and q['digits']==n and q['issued']==date]
  t.update(http=record,purpose=purpose,detail_status=status,description_sha256=sha(desc.encode())if desc else'',
    material=', '.join(cueset),number=n,dated=date,same_number_and_date=' '.join(references),parts=len(rings),
    lon=''if hold else f'{p.x:.9f}',lat=''if hold else f'{p.y:.9f}',hold=hold)
  register.append(t)
 # Require every vertex and representative point within the Kazakhstan map unit.
 world=ref('country-coverage')
 pts=np.array([(float(t['lon']),float(t['lat']))for t in register if not t['hold']])
 assert set(tw.units(pts,world))=={'KZ'}
 coords=sh.get_coordinates([g for k,g in valid],return_index=True)
 codes=tw.units(coords[0],world)
 border={valid[i][0]for i,v in zip(coords[1],codes)if v!='KZ'}
 for t in register:
  if t['key']in border:t.update(lon='',lat='',hold='Map edge')
 print('border',border)
 table('objects',register);table('parts',parts);table('materials',mat);table('contracts',ct);table('sources',sources)
 print('coverage',Counter(t['hold']for t in register),Counter(t['listed']for t in register if t['hold']),len(mat),len(parts),len(sources))
 print('cross-check',sum(t['listed']!=t['detail_status']for t in register if t['detail_status']),sum(bool(t['material'])for t in register),sum(bool(t['same_number_and_date'])for t in register))
def survey(records,extra):
 import numpy as np,shapely as sh
 from pyproj import Geod,Transformer
 import footprints as tw
 g=Geod(ellps='WGS84')
 pt=tw.positions(records,extra)
 assert len(pt)==782457
 places=[(k,int(j),float(x),float(y))for k,j,x,y in pt if 45<x<90 and 39<y<57]
 places.extend((t['key'],1,float(t['lon']),float(t['lat']))for t in ref('Cairn-names')if t['code']=='KZ'and not t['hold'])
 nm={r[7]:r[2]for r in records if r[3]=='Kazakhstan'}
 nm.update((t['key'],t['name'])for t in ref('Cairn-names')if t['code']=='KZ')
 pts=sh.points([(x,y)for k,j,x,y in places])
 grouped=defaultdict(list)
 for t in rows('parts'):grouped[t['key']].append(sh.from_wkt(t['geometry_wkt']))
 areas={t['key']:sh.union_all(grouped[t['key']])for t in rows('objects')if not t['hold']}
 hits=[];cross=[]
 for k,f in areas.items():
  for i in np.flatnonzero(sh.contains(f,pts)):
   r,j,x,y=places[i]
   assert r in nm,(k,r)
   hits.append(dict(key=k,record=r,name=nm[r],position=j,longitude=x,latitude=y,layer='Name'if r.startswith('GN-')else'Inventory'))
  for j,b in areas.items():
   if j>=k or not sh.intersects(f,b):continue
   shape=f.intersection(b)
   if shape.area<=0:continue
   cross.append(dict(first=j,second=k,relation='Equal footprint'if f.equals(b)else'Positive area overlap'))
 table('matches',hits);table('overlaps',cross)
 print('spatial',len(areas),len(hits),len(set(t['key']for t in hits)),Counter(t['relation']for t in cross))
 # Keep all eight positions of the Karaganda facility. Position number follows the public release.
 points={};candidates=[]
 for r,j,x,y in places:
  if r=='COM00619.00':points[j]=(x,y)
  if r.startswith('GCO-')and r in nm:candidates.append((r,x,y))
 assert len(points)==8 and len(candidates)==21
 lot=areas['KZO-270127903432000000']
 roll=[]
 for i,(x,y)in sorted(points.items()):
  distances=sorted((g.inv(x,y,a,b)[2],k,a,b)for k,a,b in candidates)
  m,k,a,b=distances[0]
  roll.append(dict(key='COM-'+str(i),position=i,lon=x,lat=y,nearest=k,label=nm[k],x=a,y=b,metres=f'{m:.3f}',
   second=distances[1][1],second_metres=f'{distances[1][0]:.3f}',inside_144='yes' if lot.contains(sh.Point(x,y))else'no'))
 table('karaganda',roll)
 # Six controls use the mine dots in the original 884 x 754 image. Omit the targets entirely.
 controls=[(1769,169,265),(1440,204,271),(1439,137,333),(1438,93,373),(1436,504,283),(1434,735,144)]
 crs=Transformer.from_crs(4326,32643,always_xy=True)
 a={k:(x,y)for k,x,y in candidates}
 u=np.array([[x,y,1]for k,x,y in controls])
 keys=['GCO-'+str(k)for k,x,y in controls]
 p=np.array([crs.transform(*a[k])for k in keys])
 station=next(crs.transform(x,y)for k,j,x,y in places if k=='GN-11475879')
 q=np.array([[566,230,1],[630,207,1],[692,173,1]])
 results=[]
 for z in range(-1,len(controls)):
  ix=np.arange(len(controls))!=z
  M=np.linalg.lstsq(u[ix],p[ix],rcond=None)[0]
  errs=np.linalg.norm(u@M-p,axis=1)
  dr=np.linalg.norm(q@M-station,axis=1)
  results.append(dict(key=keys[z]if z>=0 else'All',control=nm[keys[z]]if z>=0 else'All six',
   pixel_x=controls[z][1]if z>=0 else'',pixel_y=controls[z][2]if z>=0 else'',
   lon=a[keys[z]][0]if z>=0 else'',lat=a[keys[z]][1]if z>=0 else'',
   rms_m=f'{np.sqrt(np.mean(errs[ix]**2)):.1f}',omitted_m=f'{errs[z]:.1f}'if z>=0 else'',
   USSR_m=f'{dr[0]:.1f}',Kuzembaev_m=f'{dr[1]:.1f}',October_m=f'{dr[2]:.1f}'))
 table('control',results)
 print('group',[(t['nearest'],t['metres'],t['inside_144'])for t in roll])
def pack():
 data={k:rows(k)for k in ('objects','contracts','matches','overlaps','karaganda','control','emerald','salinity','bins','textures','materials')}
 data['urls']=papers
 data['paths']=defaultdict(list)
 import re
 for p in rows('parts'):
  # Text preserves the exact WKT. The viewer draws each ring, including holes, separately.
  assert p['geometry_wkt'].startswith('POLYGON')
  rings=re.findall(r'\(([^()]+)\)',p['geometry_wkt'])
  assert rings
  for ring in rings:
   points=[list(map(float,pair.split()))for pair in ring.split(',')]
   assert points[0]==points[-1]and all(len(t)==2 for t in points)
   data['paths'][p['key']].append(points)
 return data
def audit():
 import temir_study as study
 study.generate(table)
 data=pack()
 for k,n in dict(objects=247,contracts=55,matches=72,overlaps=23,karaganda=8,control=7,emerald=9,salinity=9,bins=52,textures=10,materials=233).items():assert len(data[k])==n
 obj={r['key']:r for r in data['objects']}
 assert len(obj)==247 and len(data['paths'])==174
 assert Counter(r['hold']for r in obj.values())=={'':169,'Detail redirected':73,'Invalid boundary':4,'Map edge':1}
 assert sum(r['detail_status']!=''and r['listed']!=r['detail_status']for r in obj.values())==30
 assert sum(bool(r['same_number_and_date'])for r in obj.values())==14
 assert len(rows('parts'))==209 and len(rows('sources'))==201 and len(rows('pages'))==27
 assert len(rows('cells'))==144
 for a,b in zip(data['bins'],rows('heights'),strict=True):assert (a['key'],a['count'])==(b['key'],b['count'])
 assert [r['key']for r in data['salinity']if r['box_test']=='Outside']==['I-1','I-13','I-10','I-14']
 assert [r['key']for r in data['salinity']if r['closed_test']=='Outside']==['I-1','I-13','I-10','II-2','I-14']
 assert [r['key']for r in data['salinity']if r['gas_test']=='Outside']==['I-2','I-3','III-1']
 assert [r['position']for r in data['karaganda']if r['inside_144']=='yes']==['8']
 assert len({r['nearest']for r in data['karaganda']})==8
 assert all(float(r['USSR_m'])<float(r['Kuzembaev_m'])<float(r['October_m'])for r in data['control'])
 assert obj['KZO-270127903432000000']['same_number_and_date']=='CT-269177074303000000'
 for t in rows('sources'):
  p=d/t['file']
  if p.exists()or '--sources'in sys.argv:assert p.stat().st_size==int(t['bytes'])and sha(p.read_bytes())==t['sha256'],p
 p=root/'Vugg-Temir.json'
 if '--write'in sys.argv:p.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(p.read_bytes())==data
 print('Temir · 247 objects, 55 contracts, 169 plotted, 8 Karaganda positions, 9 emerald assemblages and 52 thermal bins')
def verify(data,records,manifest,original):
 audit()
 assert manifest['temir_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Temir*')if p.suffix in ('.csv','.json')}
 assert not any(k.startswith('KZO-')for k in records)
 v={t[0]for t in data['cairn']['items']if not t[9]}
 assert all(t['record']in records or t['record']in v for t in rows('matches'))
 assert all(t['nearest']in records and t['second']in records for t in rows('karaganda'))
 if original:survey(data['rows'],data['extra'])

if __name__=='__main__':
 import temir_study as study
 study.generate(table)
 if '--sources'in sys.argv:
  import gzip
  spatial()
  study.originals(d,table)
  m=json.loads(gzip.decompress(Path('mines.gz').read_bytes()))
  survey(m['rows'],m['extra'])
 audit()
