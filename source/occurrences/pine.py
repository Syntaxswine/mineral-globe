"""Quarry inventories, paired working records and inclusion tables. Rebuild from published extracts or check against the PDFs."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('pine109')
def read(k):return table('Pine-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Pine-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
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
src='https://www502.regione.toscana.it/geonetwork/geonetwork/api/records/r_toscan%3A7f724799-82da-42ea-bb9e-bf7046d0dacd'
def layer(name):
 import pyogrio
 path='/vsizip/'+(d/'pior.zip').resolve().as_posix()+'/SHP/'+name+'.shp'
 h,ix,w,t=pyogrio.raw.read(path,encoding='cp1252')
 assert h['crs']=='EPSG:3003'
 return sh.from_wkb(w),[dict(zip(h['fields'].tolist(),[str(x)if x is not None else ''for x in a]))for a in zip(*t)]

labels={'1110':'Active on survey','1120':'Inactive on survey','1150':'Trial excavation','1160':'Active underground on survey','1170':'Inactive underground on survey'}
def tuscany():
 u,rows=layer('Cave')
 assert len(rows)==1112 and {int(t['CA_ID']) for t in rows}==set(range(1,1113))
 xy=sh.get_coordinates(u)
 assert len(xy)==len(rows)
 trans=Transformer.from_crs(3003,4326,always_xy=True)
 groups=defaultdict(list)
 for j,pt in enumerate(xy):groups[tuple(pt)].append(j)
 raw=[];sites=[]
 for (x,y),ids in groups.items():
  ref=rows[ids[0]];k=ref['CA_ID'];codes=sorted({rows[a]['tipo_cm']for a in ids})
  name=ref['LABEL']or ('Toscana · quarry '+(ref['n_cava'] if ref['n_cava']!='0'else 'CA '+k))
  assert len({rows[a]['LABEL']for a in ids})==1 and len({rows[a]['n_cava']for a in ids})==1
  typ=labels[codes[0]] if len(codes)==1 else'Activity conflicts in source'
  hold='Trial only · no confirmed extraction' if '1150'in codes else''
  lon,lat=trans.transform(x,y)
  key='TPQ-'+k
  sites.append(dict(key=key,name=name,country='Italy',material='Ornamental stone',lon=round(lon,6),lat=round(lat,6),east=x,north=y,code='|'.join(codes),status=typ,
   ids='|'.join(rows[a]['CA_ID']for a in ids),number=ref['n_cava']if ref['n_cava']!='0'else'',hold=hold))
  for j in ids:
   r=rows[j]
   raw.append(dict(key=r['CA_ID'],row=j+1,group=key,**r,east=x,north=y,sha256=fingerprint(r)))
 assert len(sites)==1040
 spatial(sites)
 save('tuscany',sites);save('points',sorted(raw,key=lambda r:r['row']))
 print(Counter(t['hold']for t in sites),Counter(t['code']for t in sites))
def occ():
 with zipfile.ZipFile(root/'NSW-survey.zip')as z:f=json.loads(z.read('gs-occ.json'))
 return {t['id'].split('.')[-1]:(j,t['properties'],t['geometry']['coordinates'])for j,t in enumerate(f['features'],1)if t['geometry']}
def binghi():
 import gsnsw
 q=occ()
 rows=[]
 for k in ('162141','162142','162116','162140','162439'):
  j,r,(x,y)=q[k]
  rows.append(dict(key=k,row=j,name=r['name'],commodity=r['commodity'],source=r['source'],accuracy=r['positionalAccuracy'],lon=x,lat=y,uri=r['identifier'],url=gsnsw.endpoint('occ',k),
   site=next((t['site']for t in table('NSW')if t['site']=='NSW-'+k and t['decision']=='mapped'),'')))
 save('survey',rows)
 p=rows[0];assert not p['site']and p['name']=='Pine lodes'and p['commodity']=='tin'
 save('pine',spatial([dict(key='BPL-1',country='Australia',name='Pine Lodes · Binghi',lon=p['lon'],lat=p['lat'],status='Historical workings',material='Tin',hold='')]))
def mapped():return [t for k in ('tuscany','pine')for t in read(k)if t['site']]
def register(put,links):
 for k in ['bd.json','pior.zip']:links['pine109/'+k]=urls()[k]
 for t in mapped():
  code=t['site'][:3];it=code=='TPQ'
  if it:
   area='Tuscany';method='Quarry';url=src;pos='Survey point · Monte Mario / Italy zone 1';f='pine109/pior.zip'
   loc='SHP/Cave · CA_ID '+t['ids'];date='Regione Toscana · BD_PIOR · 2012 maps'
  else:
   area='New South Wales';method='Exploratory cuts and pit';url=read('survey')[0]['url'];pos='Occurrence reference · 50 m accuracy';f='gs-occ.json'
   loc='Occurrence 162141 · NSW Report 42 pp. 22–23 · Pine Lodes A–C';date='NSW · 1966 report / 2026 register'
  put(t['site'],code,float(t['lon']),float(t['lat']),t['country'],area,t['name'],t['status'],t['material'],'',method,url,t['material'],position=pos,file=f,locator=loc,dated=date)
import subprocess
from lxml import etree as et
def sheets():
 z=zipfile.ZipFile(d/'pior.zip');all_sheets=[]
 for p in z.infolist():
  if not p.filename.endswith('.pdf') or not p.filename.startswith('Tavole/'):continue
  no=int(re.search(r'Tav(\d+)',p.filename,re.I).group(1))
  b=z.read(p)
  xml=subprocess.run(['pdftotext','-bbox','-','-'],input=b,capture_output=True,check=True).stdout
  h=et.fromstring(xml,et.XMLParser(recover=True))
  page=h.xpath('//*[local-name()="page"]')[0]
  words=[[round(float(t.get(a)),3)for a in ('xMin','yMin','xMax','yMax')]+[t.text]for t in h.xpath('//*[local-name()="word"]')if t.text]
  all_sheets.append([no,p.filename,hashlib.sha256(b).hexdigest(),round(float(page.get('width')),2),round(float(page.get('height')),2),words])
 return sorted(all_sheets)
def fit(words):
 controls=[];A=[];B=[]
 for x,y,u,v,s in words:
  if not re.fullmatch('[14][0-9]{3}000',s):continue
  if (s[0]=='1')!=(u-x>v-y):continue
  a,b=(x+u)/2,(y+v)/2
  controls.append((s,a,b))
  A.append([a,b,1,0]if s[0]=='1'else[-b,a,0,1])
  B.append(int(s))
 m,_,rank,_=np.linalg.lstsq(A,B,rcond=None)
 assert rank==4
 err=np.dot(A,m)-B
 return m,controls,err
def glyph(x,y,u,v,s):
 w,h=u-x,v-y
 if not(390<x<2480):return
 if s=='ð'and abs(w-4.8)<.15 and abs(h-9.34)<.15:return '1150'
 if s not in ('q','z'):return
 if abs(w-14.3)<.15 and abs(h-6.43)<.15:return '1110' if s=='q'else '1120'
 if abs(w-12)<.15 and abs(h-5.4)<.15:return '1160'if s=='q'else '1170'

def raster(maps,archive):
 from PIL import Image
 sites=read('tuscany')
 xy=np.array([[float(t['east']),float(t['north'])]for t in sites])
 observations=[]
 for no,name,hashcode,width,height,words in maps:
  (a,b,c,f),controls,res=fit(words)
  q=(xy-[c,f])@np.array([[a,b],[b,-a]])/(a*a+b*b)
  keep=[(j,x,y)for j,(x,y)in enumerate(q) if 415<x<2494 and 168<y<1882 and not sites[j]['code'].startswith(('115','116','117'))]
  if not keep:continue
  pp=subprocess.run(['pdftoppm','-singlefile','-r','144','-'],input=archive.read(name),capture_output=True,check=True)
  im=np.asarray(Image.open(io.BytesIO(pp.stdout)))
  for j,x,y in keep:
   u,v=round(2*x),round(2*y)
   rect=im[v-12:v+13,u-19:u+20,:].astype(int)
   r,g,b=rect.transpose(2,0,1)
   mask=(r>175)&(r-g>75)&(r-b>55)
   observations.append([no,sites[j]['key'],x,y,np.packbits(mask).tobytes().hex()])
  if no%10==0:print('Tuscany',no,len(observations),flush=True)
 return observations

stone={}
for page,names in enumerate([
'pd Pietra Dorata group|pf Pietraforte|ps Pietra Serena|ap Fivizzano / Pontremoli / Lunigiana|pm Pietra di Matraia|pb Pietra di Santa Brigida',
'pz Pietra Serena di Firenzuola|tr Rapolano travertine|tm Montemerano travertine|ts Scabas / Rosa travertine|pv Volterrana / Montaione|rm Rosso di Castelpoggio group',
'rc Rosso Collemandina group|nf Noisette Fleury group|ga Gesso alabastrino',
'cd Pietra del Cardoso|aa Ardesia Apuana|pg Pietra di Guamo|cp Marmo Cipollino|gl Marmi di Gallena',
'gs Giallo Siena|cm Marmi di Campiglia Marittima|zb Marmo Zebrino|or Marmo Ordinario|st Marmo Statuario|ve Marmo Venato|gr Marmo Grigio|ar Arabescato',
'br Brecce Rosse|ca Calacatta|nc Undetermined / unworked varieties|bs Brecce di Seravezza|co Nero di Colonnata|rb Rosso di Retignano',
'gi Elba / Giglio granite|th Peperino|ri Riolite|vp Verde Prato group'],5):
 for item in names.split('|'):stone[item[:2]]=(item[3:],page)
def context():
 points=read('tuscany')
 a=[sh.Point(float(t['east']),float(t['north']))for t in points]
 def polygons(k,field):
  geoms,attrs=layer(k)
  result=defaultdict(list)
  for i,j in zip(*sh.STRtree(sh.make_valid(geoms)).query(a,predicate='within')):
   result[i].append(attrs[j])
  return [sorted(result[i],key=lambda r:r[field]) for i in range(len(a))]
 def join(r,k):return '|'.join(t[k] for t in r)
 codes=defaultdict(set)
 for t in read('points'):
  if t['COD_PRAER']:codes[t['group']].add(t['COD_PRAER'])
 out=[]
 for t,p,g,r in zip(points,polygons('PietreOrnamentali','PO_id'),polygons('Giacimenti','OBJNAME'),polygons('Risorse','OBJNAME')):
  k=t['key'];s=join(p,'sigla')
  desc,page=stone.get(s,('Code unresolved' if s else 'No containing polygon',''))
  listed=codes[k];contained={x['OBJNAME']for x in g+r}
  check=('No register code' if not listed else 'No polygon' if not contained else 'Same codes' if listed==contained else 'Some overlap' if listed&contained else 'Different codes')
  out.append(dict(key=k,units=join(p,'PO_id'),sigla=s,geology=join(p,'sigla_geo'),legend=desc,page=page,registered='|'.join(sorted(listed)),deposit=join(g,'OBJNAME'),resource=join(r,'OBJNAME'),comparison=check))
 save('context',out)
 print(Counter(t['comparison']for t in out),Counter(t['legend']for t in out if not t['page']))
def vectors(maps):
 sites=read('tuscany')
 xy=np.array([[float(t['east']),float(t['north'])]for t in sites])
 grids=[];rows=[];marks=[]
 assert [s[0]for s in maps]==list(range(1,71))
 for no,name,hashcode,width,height,words in maps:
  (a,b,c,f),ctl,res=fit(words)
  grids.append(dict(key=no,file=name,sha256=hashcode,width=width,height=height,controls=len(ctl),scale=round(math.hypot(a,b),6),max_m=round(max(abs(res)),4),a=round(a,10),b=round(b,10),c=round(c,6),f=round(f,6)))
  for j,((s,x,y),err)in enumerate(zip(ctl,res),1):
   rows.append(dict(key=f'{no}-{j}',sheet=no,axis='E' if s.startswith('1')else'N',label=s,x=x,y=y,residual_m=round(err,4)))
  for w in words:
   x,y,u,v,s=w
   if s=='qq'and no==52 and abs(x-1225.663)<.01:
    hits=[(x+(u-x)*h,'1110',j)for j,h in enumerate([.25,.75],1)]
   else:hits=[((x+u)/2,glyph(*w),'')]
   for X,g,part in hits:
    if not g:continue
    Y=(y+v)/2
    ds=np.linalg.norm(xy-[a*X+b*Y+c,b*X-a*Y+f],axis=1)
    i,l=np.argsort(ds)[:2]
    t=sites[i]
    assert t['number']and ds[i]<14 and t['code']==g,(no,t['key'],ds[i],g)
    marks.append(dict(key=f"{no}-{t['key']}",sheet=no,point=t['key'],token=s,part=part,x=round(X,4),y=round(Y,4),symbol=g,gap_m=round(ds[i],3),second=sites[l]['key'],second_m=round(ds[l],3)))
 save('sheets',grids);save('ticks',rows);save('marks',marks)
 print(len(marks),len(set(r['point']for r in marks)),len(rows),max(t['max_m']for t in grids),min(t['second_m']-t['gap_m']for t in marks))

from pyproj import Geod
from itertools import combinations
def evidence():
 records=table('Overprint-records')
 med=[r for r in records if r['source']=='MED'and r['candidate']=='L45']
 path=Path('MED_export.csv')
 assert sha(path.read_bytes())==next(t['sha256'] for t in table('Overprint-inputs') if t['path'].endswith('/MED_export.csv'))
 which={int(t['original_row']):t for t in med}
 fields=[]
 with path.open(encoding='utf-8-sig',newline='')as infile:
  for j,r in enumerate(csv.DictReader(infile,delimiter='\t'),2):
   if j not in which:continue
   t=which[j]
   assert t['code']==r['mindat_id']
   fields.append(dict(key=t['code'],line=j,name=t['name'],gps=r['gps'],source=r['gps_source'],minerals=r['MED_minerals_at_loc'],url=r['mindat_url'],sha256=fingerprint(r)))
 save('lists',fields)
def compare():
 groups=defaultdict(list)
 labels={t['key']:t for t in read('lists')}
 bench={t['key']:t for t in read('survey')}
 geod=Geod(ellps='WGS84')
 def delta(s,t):
  a,_,d=geod.inv(float(s['lon']),float(s['lat']),float(t['lon']),float(t['lat']))
  return round(d,1),round(a%360,1)
 lines=[];sites=[]
 target={'18813':'Pine name and copper pair. Same MED point as Burtons. Leave both identity and position unresolved.',
 '242920':'Burtons and Ironstone grouped in this label. The survey puts Ironstone about 80 ft south of Burtons.',
 '242918':'Pine name, position and copper pair agree at cluster scale. No sublode assignment.',
 '242921':'Ring Bung name and position agree. The survey has two connected shafts.',
 '242922':'Warrens is the compass reference. Keep separate from the Ironstone body south of Burtons.'}
 for k in target:
  t=labels[k];y,x=t['gps'].split(',')
  sites.append(dict(key=k,name=t['name'],lon=x,lat=y,source='MED',note=target[k]))
 for k,t in bench.items():
  sites.append(dict(key='GS'+k,name=t['name'],lon=t['lon'],lat=t['lat'],source='NSW',note=t['source']+' · '+t['accuracy']))
 for s in sites:
  for k,t in bench.items():
   if s['key']=='GS'+k:continue
   dist,az=delta(t,s)
   lines.append(dict(key=s['key']+'-'+k,point=s['key'],origin=k,gap_m=dist,bearing=az))
 save('labels',sites);save('offsets',lines)
 for r in table('Overprint-records'):groups[r['candidate']].append(r)
 family=[r for r in groups['L45'] if r['evidence']!='held' and {'quartz','cassiterite'}<=set(r['strict_mapped_list'].split('|'))]
 listed=[r for r in family if r['evidence']=='listed']
 assert (len(family),len(listed))==(36,6)
 full={t['position'] for t in listed}
 assert len(full)==5 and full=={t['position']for t in listed if t['code']!='18813'} and any(t['code']=='18813'for t in listed)
 out=[];allpairs=[];hits=[];members=[]
 copper={'malachite','chalcanthite'}
 burtons={'magnetite','cassiterite','pyrite','epidote'}
 for k,rows in sorted(groups.items()):
  valid=[t for t in rows if t['evidence']!='held']
  bins=defaultdict(list)
  def names(t):
   return set(filter(None,t['strict_mapped_list'].split('|')))|({t['mineral'].lower()}if t['evidence']=='listed'else set())
  for t in valid:
   s=names(t);bins[t['position']].append(t)
   if copper<=s or burtons<=s:
    hits.append(dict(key=k+'-'+t['source']+'-'+t['code'],area=k,code=t['code'],source=t['source'],row=t['original_row'],position=t['position'],name=t['name'],pine='yes'if copper<=s else '',burtons='yes'if burtons<=s else '',names='|'.join(sorted(s))))
  fused=0;co=0;spurious=0;shared=0;mix=0
  for pos,entries in bins.items():
   if len(entries)<2:continue
   shared+=1
   sets=[names(t)for t in entries];un=set.union(*sets)
   if len({t['evidence']for t in entries})>1:mix+=1
   extras=set(combinations(sorted(un),2))-set().union(*(set(combinations(sorted(s),2))for s in sets))
   for r in entries:
    members.append(dict(key=k+'-'+r['source']+'-'+r['code'],pool=k+'-'+pos,source=r['source'],code=r['code'],line=r['original_row'],name=r['name'],focus=r['evidence'],names='|'.join(sorted(names(r)))))
   if extras:co+=1
   spurious+=len(extras)
   both=copper|burtons
   if both<=un and not any(both<=s for s in sets):fused+=1
   allpairs.append(dict(key=k+'-'+pos,area=k,position=pos,lon=entries[0]['longitude'],lat=entries[0]['latitude'],records='|'.join(t['source']+'-'+t['code'] for t in entries),different='yes' if len({t['evidence']for t in entries})>1 else '',extra=len(extras),pairs='|'.join(a+' + '+b for a,b in sorted(extras))))
  out.append(dict(key=k,focus=rows[0]['mineral'],records=len(rows),held=len(rows)-len(valid),positions=len(bins),shared=shared,mixed=mix,affected=co,extra=spurious,pine=sum(copper<=names(t)for t in valid),burtons=sum(burtons<=names(t)for t in valid),both=sum((copper|burtons)<=names(t)for t in valid),fused=fused))
 save('areas',out);save('pools',allpairs);save('hits',hits);save('members',members)
 print(len(hits),len(allpairs),len({(t['source'],t['code'])for t in hits}),{k:sum(t[k]for t in out)for k in list(out[0])[2:]},sum(bool(t['affected'])for t in out))
 print(out[44],next(t for t in allpairs if t['key']=='L45-63090'))

def masks(scans):
 sites={t['key']:t for t in read('tuscany')}
 codes={t['key']:t['symbol']for t in read('marks')}
 bits=np.array([np.unpackbits(np.frombuffer(bytes.fromhex(r[-1]),dtype='u1'))[:975].reshape(25,39)for r in scans])
 control=np.array([codes.get(f'{r[0]}-{r[1]}','')for r in scans])
 scores=[];templates=[]
 for legend in ('1110','1120'):
  mark=(bits[control==legend].mean(0)>=0.5)
  templates.append(dict(key=legend,count=int(sum(control==legend)),mask=np.packbits(mark).tobytes().hex()))
  samples=[]
  for dx in range(-4,5):
   for dy in range(-4,5):
    q=np.roll(mark,(dx,dy),axis=(1,0))
    samples.append((bits&q).sum((1,2))/(bits|q).sum((1,2)))
  scores.append(np.max(samples,axis=0))
 save('templates',templates)
 rows=[];lookup=defaultdict(list)
 for (no,k,x,y,mask),active,inactive,ctl in zip(scans,*scores,control):
  choice=('1110'if active>inactive else'1120')if max(active,inactive)>=.52 and abs(active-inactive)>=.12 else''
  r=dict(key=f'{no}-{k}',sheet=no,point=k,x=round(x,4),y=round(y,4),mask=mask,active=round(active,4),inactive=round(inactive,4),choice=choice,training=str(ctl))
  rows.append(r)
  if not sites[k]['number']:lookup[k].append(r)
 save('scans',rows)
 out=[]
 for t in sites.values():
  if t['number']:continue
  k=t['key'];group=lookup[k];best=max(group,key=lambda r:max(r['active'],r['inactive']))
  found=sorted({r['choice'] for r in group if r['choice']})
  result='No clear symbol'if not found else 'Sheets disagree' if len(found)>1 else 'Source conflict'if '|' in t['code']else 'Match' if found[0]==t['code']else 'Check drawing'
  out.append(dict(key=k,code=t['code'],sheets='|'.join(str(r['sheet'])for r in group),best=best['key'],symbol='|'.join(found),result=result))
 save('images',out)
 print(Counter(t['result'] for t in out))
 print([(t['key'],t['code'],t['best'],t['symbol'])for t in out if t['result']not in ('Match','No clear symbol')][:12])
 print(Counter('ok'if r['choice']==r['training']else'other' if r['choice']else'weak'for r in rows if r['training']))

carr='https://rruff.info/doclib/MinMag/Volume_63/63-1-111.pdf'
bing='https://nswdpe.intersearch.com.au/nswdpejspui/bitstream/1/2525/1/Geological%20Survey%20Report%20No%2042%20Mineral%20Deposits%20in%20the%20Binghi%20District%20Northern%20New%20South%20Wales%201966.pdf'
def originals():
 tuscany();binghi();context();evidence()
 z=zipfile.ZipFile(d/'pior.zip')
 cached='--cache'in sys.argv
 maps=load('maps')if cached else sheets()
 vectors(maps);masks(load('red') if cached else raster(maps,z))
 u=urls();sources=[];pp=[];texts={}
 for k in ['pior.zip','bd.json','m127.pdf','m165.pdf','m8.pdf','m1057.pdf']:
  path=d/k
  sources.append(dict(file=str(path.as_posix()),url=u[k],bytes=path.stat().st_size,sha256=sha(path.read_bytes()),scope='Original download'))
  if not k.endswith('.pdf'):continue
  texts[k]=pages=pdftext(path)
  for i,p in enumerate(pages,1):
   if p.strip():pp.append(dict(file=k,page=i,characters=len(p),sha256=sha(p.encode())))
 save('sources',sources);save('pages',pp)
 save('archive',[dict(file=f.filename,bytes=f.file_size,sha256=sha(z.read(f)))for f in z.infolist()if not f.is_dir()])
 p=clean(texts['m127.pdf'][21]).split('Salinity (NaCl Mass %) ')[1].split(' Note:')[0]
 entries=re.split(r' (?=SpPP)',p)
 raw=[]
 for j,t in enumerate(entries,1):
  a=t.split()
  if a[0]=='SpPP34.4_24v':a.insert(4,'')
  if len(a)==10:
   assert a[4].startswith('(')and a[5].startswith('(')
   a[4:6]=[a[4]+' '+a[5]]
  assert len(a)==9 and a[0].startswith('SpPP'),t
  raw.append(dict(key=a[0],row=j,fia=a[1],origin=a[2],Th_C=a[3],Tm_ice_C=a[4],Tn_C=a[5],um=a[6],LV=a[7],salinity=a[8],sha256=sha(t.encode())))
 assert len(raw)==36
 save('quartz',raw)
 p=clean(texts['m1057.pdf'][13]).split('Sample 3-Fluid Inclusion Salinity (%) ')[1]
 save('datolite',[dict(key=n,sample=3,salinity=v,error=e)for n,v,e in re.findall(r'(\d\d) (\d\.\d\d) ± (\d\.\d\d)',p.split('Salinity (%) Campotrera')[0])])
 p=clean(texts['m8.pdf'][7]).split('δD ')[1].split('4.2. Stockwork')[0]
 dd=re.findall(r'−\d+\.\d+',p)
 assert len(dd)==10
 save('water',[dict(key='D'+str(j),row=j,area=s,value=v)for j,(s,v)in enumerate(zip(['Bargone']*2+['Boccassuolo upper']+['Boccassuolo lower']*3+['Corchia','Monte Loreto']+['Vigonzano']*2,dd),1)])
def chemistry(original):
 salts=[]
 for t in read('quartz'):
  v=t['salinity'];ice=t['Tm_ice_C']
  if v=='n.d.':
   assert ice in ('+','n.d.','')
   continue
  depressions=re.findall(r'–(\d+\.\d+)',ice)
  assert len(depressions)==len(v.split('–'))>0
  for j,(x,s)in enumerate(zip(depressions,v.split('–')),1):
   a=float(x);calc=1.78*a-.0442*a*a+.000557*a**3
   import decimal
   rounded=decimal.Decimal(str(calc)).quantize(decimal.Decimal('.001'),rounding=decimal.ROUND_HALF_UP).quantize(decimal.Decimal('.01'),rounding=decimal.ROUND_HALF_UP)
   salts.append(dict(staged=rounded,key=t['key']+'-'+str(j),record=t['key'],ordinal=j,delta=x,printed=s,calc=round(calc,6),residual=round(calc-float(s),6),two_dp='same'if round(calc,2)==float(s)else'review'))
 save('salt',salts)
 print('Salt',len(salts),Counter(t['two_dp']for t in salts))
 # A2 (2021) with the 2023 republication A1. Asterisks on stockwork columns refer to earlier studies.
 groups=[]
 def group(key,area,host,th,mean,salt,methane,n,rim='',rim_mean='',note=''):
  old=key.startswith('K')
  file='m165.pdf'if old else 'm8.pdf'
  page=(18 if int(key[1:])<=4 else 19)if old else 14
  repeat='2023 A1 · same n' if old else ''
  if key=='K5':repeat+=' · Th combined as 150–360'
  groups.append(dict(key=key,area=area,host=host,Th=th,mean=mean,rim=rim,rim_mean=rim_mean,salt=salt,CH4=methane,n=n,file=file,page=page,repeat=repeat,note=note))
 group('K1','Bargone','Qtz 1','170–270',207,'2.6–5.7','x',53,'135–180',155)
 group('K2','Campegli','Qtz 1','170–225',187,'2.6–4.7','0.13–0.22',58,'125–180',138)
 group('K3','Reppia stockwork','Qtz 1','150–205',158,'3.1–3.9','x',70,'120–160',142)
 group('K4','Vigonzano','Qtz 1','290–330',312,'7.2–9.3','x',18,'260–310',285)
 group('K5','Boccassuolo','Qtz 1–2','250–360',299,'3.3–8.3','0.19–0.26',98,'150–280',215,'Includes earlier results [38]. Two quartz generations grouped.')
 group('K6','Campegli','Qtz 2','110–158',132,'','x',9)
 group('K7','Reppia stockwork','Qtz 2','122–171',146,'3.1–4.7','0.22–0.33',41)
 group('K8','Bargone','Qtz 3','107–118',112,'','?',3)
 group('K9','Boccassuolo','Qtz 3','80–160',102,'','x',15)
 group('K10','Reppia stockwork','Qtz 3','50–125',97,'','?',5)
 group('K11','Bargone','Calcite','110–135',116,'3.1–6.6','?',13)
 group('K12','Boccassuolo','Calcite','60–160',89,'','x',35)
 group('K13','Campegli','Calcite','132–169',147,'','x',6)
 group('A1','Reppia massive sulfide','Qtz 2','127–178','','2.12–3.26','0.32–0.34',48,note='Keep separate from Reppia stockwork. See Fig. A1B and §4.1.2.')
 group('A2','Corchia','Qtz 3','69–91','','','?',6)
 group('A3','Corchia','Calcite','49–93','','2.41–4.18','x',26)
 group('A4','Casali','Qtz 1–2','110–180','','3.7–4.6','0.04–0.05',71,note='§4.2.2 p. 9 starts the combined methane range at 0.05. Table A1 starts at 0.04 here.')
 group('A5','Monte Loreto','Qtz 1–2','110–190','','2.2–3.5','0.12–0.13',122)
 group('A6','Monte Loreto','Calcite','95–156','','','?',62,note='§4.2.2 p. 9 reports 95–160 °C for n = 62 at Casali–Monte Loreto. Keep both endpoints pending raw readings.')
 save('groups',groups)
 save('carrara',[dict(key=k,quartz=q,texture=t,Th=v,salt=s)for k,q,t,v,s in [
 ('A','Early','Primary or secondary · representative endmember','225','12.2'),
 ('B','Early or late','B and A–B trend · secondary, sometimes primary in later quartz','130–220','1.5–12.5'),
 ('C','Early or late','C and A–C trend · generally secondary','155–220','14.5–24.5')]])
 # Table A2, p. 15. Preserve the decimal separators and standard deviations as printed.
 gas=[]
 for j,row in enumerate("""Boccassuolo-upper 1.58 2.29E-15 1.78E-16 1.7042E-08 1.92E-10 0.0970 0.0076
Boccassuolo-lower 1.38 2.19E-15 2.05E-16 4.4485E-09 5.02E-11 0.3560 0.0336
Boccassuolo-lower 1.50 2.56E-15 2.07E-16 4.2420E-09 4.79E-11 0.4364 0.0356
Corchia 1,38 3.97E-15 2.66E-16 1.0698E-07 1.21E-09 0.0268 0.0018
Bargone 1,45 1.56E-15 1.67E-16 4.5720E-09 5.16E-11 0.2465 0.0266
Bargone 1,26 2.31E-15 2.27E-16 1.5216E-08 1.72E-10 0.1095 0.0109
Vigonzano 1,61 1.29E-15 1.65E-16 3.9088E-09 4.41E-11 0.2390 0.0306
Vigonzano 1,38 3.33E-15 2.50E-16 5.7313E-08 6.47E-10 0.0420 0.0032
Vigonzano 1,48 1.37E-14 5.17E-16 5.9689E-08 6.74E-10 0.1663 0.0065
Vigonzano 3,41 2.11E-14 4.64E-16 8.8095E-08 9.95E-10 0.1728 0.0043
Reppia 2,03 7.36E-16 1.16E-16 2.1960E-08 2.48E-10 0.0242 0.0038""".splitlines(),1):
  s,w,h3,e3,h4,e4,r,er=row.split()
  gas.append(dict(key='He'+str(j),row=j,area=s,mass=w,He3=h3,sd3=e3,He4=h4,sd4=e4,RRa=r,sd=er,check=round(float(h3)/float(h4)/1.382e-6,5),setting='lens'if j in (4,11)else'stockwork'))
 save('helium',gas)
 if original:
  xml=subprocess.check_output(['pdftotext','-f','15','-l','15','-bbox',d/'m8.pdf','-'],stderr=subprocess.DEVNULL)
  h=et.fromstring(xml,et.XMLParser(recover=True))
  words=[((float(t.get('xMin'))+float(t.get('xMax')))/2,(float(t.get('yMin'))+float(t.get('yMax')))/2,t.text)for t in h.xpath('//*[local-name()="word"]')if t.text]
  for t,y in zip(gas,[166.4,196.7,221,245.4,269.6,294,318.2,342.4,366.8,391,415.3],strict=True):
   for k,x in zip(['mass','He3','sd3','He4','sd4','RRa','sd'],[130,168,205,243,281,358,395]):
    val=''.join(s for u,v,s in sorted(words,key=lambda w:w[1])if abs(x-u)<5 and abs(y-v)<8)
    assert t[k]==val,(t,k,val)
  for t in groups:
   p=scr(pdftext(d/t['file'])[t['page']-1]).replace('-','–')
   for k in ['Th','rim','salt','CH4','n','mean','rim_mean']:
    for part in t[k].split('–')if k in ('Th','rim')and t['file']=='m165.pdf'else [t[k]]:
     assert str(part)in p,(t,k)

def growth():
 rows=[]
 def add(key,site,file,page,loc,a,b,c,note):
  rows.append(dict(key=key,area=site,file=file,page=page,locator=loc,subject=a,relation=b,object=c,limit=note))
 def ns(n,site,page,loc,a,b,c,note):add('N'+str(n),site,'report',page-1,'NSW Report 42 · printed p. '+str(page)+' · '+loc,a,b,c,note)
 ns(1,'Binghi',22,'Pine Lodes','Warrens Ironstone shaft','about half a mile NW of','Three poorly exposed lodes','Approximate cluster offset only. None of the three pits has a survey coordinate here.')
 ns(2,'Pine A',22,'ML 7 · B 21 · C 538','Albitite','contains disseminated','Magnetite','Limonite staining. The dump grab OCR reads 027 per cent tin. Decimal unresolved.')
 ns(3,'Pine B',23,'Lode B · D 570','Magnetite-bearing cut','about 250 yd east of','A','No assay. An expectation about tin is not a measurement. The magnetic axes are west of the cut.')
 ns(4,'Pine C',23,'Lode C','Clayey pit rock','impregnated with','Malachite, chalcanthite and limonite','About 250 yd south of B. No magnetic anomaly. No demonstrated replacement of A or B.')
 ns(5,'Ringbung',23,'ML 8 · Fig. 4 · B 17 / B 16','Hanging wall contact · 7 in · 0.04% Sn','adjacent to','Albitite · 3 ft · 0.29% Sn','Shaft samples of rock. Different widths. Neither is a fluid measurement.')
 ns(6,'Burtons',23,'Burton’s Lode','Magnetite, cassiterite and pyrite','developed with','Clay minerals and epidote','Sheared albitite, aplite and granite. About 13 tons of tin concentrate. No internal order given.')
 ns(7,'Ironstone',23,'Burton’s Lode · second paragraph','Magnetite-rich aplite with cassiterite','about 80 ft south of','Burtons','Keep distinct from Warrens and from the combined MED name.')
 def it(n,site,page,loc,a,b,c,note):add('Q'+str(n),site,'m165.pdf',page,loc,a,b,c,note)
 it(1,'Vigonzano',6,'Fig. 2A','Pyrrhotite','included in','Pyrite','Later chalcopyrite between pyrite crystals.')
 it(2,'Vigonzano',7,'Fig. 2F','Pyrite and sphalerite','within growing','Qtz 1','The authors infer contemporaneous precipitation. This does not date all sulfides.')
 it(3,'Vigonzano',7,'Fig. 2H','Zoned Qtz 1','brecciated by','Qtz 3','Physical overprint. Table A2 gives early quartz data here, no late Qtz 3 salinity.')
 it(4,'Northern Apennines',7,'Petrography · Fig. 3','Anhedral chlorite between Qtz 1 grains','overgrown by','Qtz 2','Rosette chlorite may predate or accompany Qtz 1. Chlorite alone cannot date a stage.')
 it(5,'Northern Apennines',7,'Petrography · Fig. 3','Calcite','fills remaining voids with','Qtz 3','Typical succession. The order between these two late phases remains open.')
 it(6,'Boccassuolo',9,'Fig. 5 · steps 1–2','Early Qtz 1 core','fractured before','Continued Qtz 1 growth','Core fractures in a single generation. A fracture alone does not identify the youngest fluid.')
 it(7,'Boccassuolo',9,'Fig. 5 · steps 3–4','Qtz 2','precedes','Interstitial and breccia-filling Qtz 3','The earlier inclusion row pools Qtz 1 and 2.')
 it(8,'Boccassuolo',9,'Fig. 5 · step 5','Qtz 1 through 3','crosscut by','Dark and bright quartz microfractures','The primary inclusion table cannot supply the fluid chemistry of this final fracture set.')
 it(9,'Bargone',9,'Fig. 4F','Grey Qtz 1','brecciated during','Qtz 3','The caption qualifies the identification of entrained early fragments.')
 add('P1','Pietrapica','m127.pdf',21,'Fig. 7a and text','Quartz growth zones','distinguished from','Secondary trails','Primary or pseudosecondary trapping is discussed. Some inclusions show necking. Preserve the P and S table codes.')
 add('P2','Pietrapica','m127.pdf',25,'Discussion · Fig. 9a','Carbonate vein episode at Fosso Arcangelo','authors place before','Mixed-fluid quartz and carbonate veins at Pietrapica','Interpretation across two sites. No row-by-row temporal join to Table 8.')
 add('D1','Campotrera','m1057.pdf',14,'Raman discussion before Table 5','Growth-related datolite inclusions','distinguished from','Aligned trails in microcracks','The authors describe both. No stage is assigned individually to 01, 03, 04 or 06 in Table 5.')
 save('growth',rows)

counts={"areas":54,"pools":66,"hits":32,"labels":10,"growth":19,"groups":19,"quartz":36,"datolite":4,"water":10,"helium":11,"carrara":3,"tuscany":1040,"sheets":70}
linked={"members":164,"lists":101,"survey":5,"offsets":45,"context":1040,"marks":1049,"images":262,"scans":1061,"salt":21}

def validate_lists():
 # Read every direct list at affected positions again, including held lists.
 # Exact spelling only, without inherited MED records, claims of absence or alias expansion.
 pools={t['key']:t for t in read('pools')if int(t['extra'])}
 items=[t for t in table('Overprint-records')if t['candidate']+'-'+t['position']in pools]
 keys={(r['source'],r['code'])for r in items}
 raw={};lines={}
 def accept(source,code,line,names):
  k=(source,code)
  if k not in keys:return
  assert k not in raw
  raw[k]={s.strip().lower()for s in names.split(',') if s.strip()}
  lines[k]=line
 hashes={t['path']:t['sha256']for t in table('Overprint-inputs')}
 for file in ('MED_export.csv','mrds.zip'):
  assert sha(Path(file).read_bytes())==hashes['occurrences/'+file]
 with open('MED_export.csv',encoding='utf-8-sig',newline='')as f:
  for j,r in enumerate(csv.DictReader(f,delimiter='\t'),2):
   accept('MED',r['mindat_id'],j,r['MED_minerals_at_loc'])
 with zipfile.ZipFile('mrds.zip')as z,io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')as f:
  for j,r in enumerate(csv.DictReader(f),2):
   accept('MRDS',r['dep_id'],j,r['ore']+','+r['gangue'])
 assert len(items)==36 and len(keys)==32 and keys==raw.keys()
 for t in items:
  k=t['source'],t['code'];p=pools[t['candidate']+'-'+t['position']]
  assert lines[k]==int(t['original_row'])
  assert set(filter(None,t['strict_mapped_list'].split('|')))<=raw[k]
  for pair in p['pairs'].split('|'):
   assert not set(pair.split(' + '))<=raw[k],(k,pair)
 print('Checked 28 MED and four MRDS source rows including held listings')

def build(original=False):
 if original:originals()
 compare();chemistry(original);growth()
 if original:validate_lists()
 assert len(mapped())==917 and len(read('points'))==1112 and len(read('ticks'))==834
 assert len(read('archive'))==109 and len(read('pages'))==94 and len(read('sources'))==6
 assert {t['point']for t in read('marks')}=={t['key']for t in read('tuscany')if t['number']}
 assert Counter(t['result']for t in read('images'))=={'Match':193,'No clear symbol':64,'Check drawing':1,'Source conflict':4}
 assert len({(t['position'],p)for t in read('pools')for p in t['pairs'].split('|')if p})==90
 assert sum(int(t['both'])for t in read('areas'))==0
 assert all(float(t['printed'])==float(t['staged'])for t in read('salt'))
 assert sum(t['two_dp']=='same'for t in read('salt'))==15
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')}|{'report':bing,'carrara':carr,'region':src})
 for k,n in (counts|linked).items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Pine.json',b)
 print('Pine',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Pine*')if p.suffix in ('.csv','.json')}==manifest['pine_audits']
 from study_pack import verify_register
 verify_register(root,'Pine')
 assert {k for k in rows if k.startswith(('TPQ-','BPL-'))}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4]==t['material'],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
