"""Brazil · match ANM titles, polygons and CFEM declarations. See Vugg-Lavra.md."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,io,json,math,sys,unicodedata,re,hashlib,subprocess,zipfile
from yukon import blob,sha,table
from rift import spatial
from ghat import distance
from functools import lru_cache
root=Path('../..')
d=Path('lode116')
PLACE={}
def read(k):return table('Lavra-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Lavra-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return json.loads((d/'urls.json').read_bytes())if (d/'urls.json').exists()else {Path(t['file']).name:t['url']for t in read('sources')}
def clean(s):return ' '.join(str(s).split())if s is not None else ''
def fingerprint(a):return sha(json.dumps(a,separators=(',',':'),ensure_ascii=False,default=str).encode())
@lru_cache(None)
def norm(t):
 return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFD',clean(t).upper()))
def pid(n,y):return f'{int(n):06}/{int(y)}' if n.isdigit()and y.isdigit()else ''
import numpy as np, pyogrio.raw as og, shapely as sh
types={'CONCESSÃO DE LAVRA':'lav','LICENCIAMENTO':'lic','LAVRA GARIMPEIRA':'plg','REGISTRO DE EXTRAÇÃO':'pub'}
def geometries():
 a,ids,geos,cols=og.read(d/'anm.zip',columns=['FASE','PROCESSO','UF','SUBS','DSProcesso','AREA_HA','USO','ANO','NUMERO'],where="FASE IN ("+','.join("'"+x+"'"for x in types)+")",return_fids=True,force_2d=True)
 assert a['crs']=='EPSG:4674'
 return {int(i):(dict(zip(a['fields'],v)),w)for i,v,w in zip(ids,zip(*cols),geos)}
def scm():
 t=defaultdict(list)
 for k in types.values():
  with (d/(k+'.csv')).open('r',encoding='latin1',newline='') as f:
   for n,r in enumerate(csv.reader(f),1):
    if n==1 or not r:continue
    if len(r)!=10:
     assert (k,n)in [('lav',210),('lav',445),('lic',8215)]
     t[r[1]].append((k,n,r[3].upper(),'','','',''))
     continue
    t[r[1]].append((k,n,r[3].upper(),r[6],r[7],r[8],r[9]))
 return t

from pyproj import Geod
g=Geod(ellps='GRS80')
def inside():
 meta,_,geom,cols=og.read(d/'mun.zip',columns=['CD_MUN','NM_MUN','SIGLA_UF'],force_2d=True)
 assert meta['crs']=='EPSG:4674'
 print('Municipalities',len(geom))
 base=sh.from_wkb(geom)
 tree=sh.STRtree(base)
 sh.prepare(base)
 def match(x,y):
  p=sh.Point(x,y)
  return [dict(zip(meta['fields'],[a[j]for a in cols]))for j in tree.query(p)if sh.contains(base[j],p)]
 return match
def audit():
 import shapely as sh
 mark=inside()
 records=geometries()
 titles=scm();freq=Counter(t['DSProcesso']for t,w in records.values())
 out=[]
 for i,(src,wkb) in records.items():
  phase=src['FASE'];kind=types[phase]
  process=src['DSProcesso'].replace('.','')
  assert process==pid(*src['PROCESSO'].split('/'))==pid(str(src['NUMERO']),str(src['ANO'])),i
  hit=titles.get(process,[])
  status='';n=mun=sub=use=''
  if len(hit)!=1:status='Multiple title rows'if hit else 'No matching title row'
  else:
   k,n,p,mun,sub,use,v=hit[0]
   if v!='Sim':status='Malformed title row'
   elif p!=phase or k!=kind:status='Different title phase'
  f=sh.from_wkb(wkb,on_invalid='ignore') if wkb else None
  lon=lat=area=region=state=code=''
  geo=''
  if f is None or f.is_empty or not f.is_valid:geo='Invalid geometry'
  else:
   area=round(abs(g.geometry_area_perimeter(f)[0])/10000,4)
   t=f.representative_point()
   lon,lat=round(t.x,7),round(t.y,7)
   if not f.contains(sh.Point(lon,lat)):geo='Point precision'
   elif area<=0 or abs(area-src['AREA_HA'])>max(.02,.02*src['AREA_HA']):geo='Area conflict'
   else:
    m=mark(lon,lat)
    if len(m)!=1:geo='Municipality unresolved'
    else:
     code,region,state=[m[0][c]for c in ('CD_MUN','NM_MUN','SIGLA_UF')]
     if state!=src['UF']:geo='Different state'
     elif mun and norm(region+state)not in {norm(t)for t in mun.split(',')}:geo='Different municipality'
  material=clean(src['SUBS'])
  tag=''
  if not material or material=='DADO NÃO CADASTRADO':tag='Material missing'
  elif 'ÁGUA' in material:tag='Water title'
  elif sub and norm(material)not in {norm(t)for t in sub.split(',')}:tag='Check substance'
  if freq[src['DSProcesso']]>1:status=status or 'Several polygons'
  key='ANB-'+process.replace('/','-')+('-F'+str(i) if freq[src['DSProcesso']]>1 else '')
  r=dict(key=key,process=process,display=src['DSProcesso'],kind=kind,fid=i,title_row=n,phase=phase,uf=src['UF'],material=material,use=clean(src['USO']),
     ha=src['AREA_HA'],computed_ha=area,lon=lon,lat=lat,mun_code=code,municipality=region,state=state,listed=clean(mun),substances=clean(sub),title_use=clean(use),
     polygons=freq[src['DSProcesso']],title_issue=status,position_issue=geo,material_issue=tag,hold=status or geo or tag,
     country='Brazil',name=region+' · '+src['DSProcesso'],geometry_sha256=sha(wkb or b''))
  out.append(r)
 print('Before',Counter(t['hold']for t in out),flush=True)
 spatial(out)
 print('Screened',len(out),Counter(t['hold']for t in out),flush=True)
 save('areas',out)

receipts=['2002','2007','2012','hist','recent']
def declarations():
 from decimal import Decimal
 areas=read('areas')
 ids={r['process']:r for r in areas if r['site']}
 possible=set(t['process']for t in areas)
 multiple=Counter((t['lon'],t['lat'])for t in ids.values())
 roll={};out=[];tally=Counter()
 for file in receipts:
  total=0
  with (d/(file+'.csv')).open(encoding='latin1',newline='')as f:
   it=csv.reader(f);head=next(it)
   assert len(head)==14 and head[10].startswith('Quantidade')
   for n,row in enumerate(it,2):
    total+=1
    a,b,c,e,_,_,sub,state,code,name,q,unit,paid,_=row
    proc=pid(c,e)
    if proc not in ids:
     tally[file,'Held polygon'if proc in possible else'No selected polygon'if proc else 'Number missing']+=1
     continue
    t=ids[proc];unit=unit.strip();name=clean(name);sub=clean(sub)
    def positive(s):return bool(re.fullmatch(r'\d+(,\d+)?',s))and Decimal(s.replace(',','.'))>0
    if not positive(paid)or not positive(q)or not unit or not sub:
     tally[file,'No positive amount and quantity with unit and substance']+=1;continue
    if code!=t['mun_code']or state!=t['state']or norm(name)!=norm(t['municipality']):result='Other locality'
    elif norm(sub)==norm(t['material']):result='Mapped substance'
    elif norm(sub)in {norm(v)for v in t['substances'].split(',')}:result='Other listed substance'
    else:result='Other substance'
    tally[file,result]+=1
    if result.startswith('Other') and result!='Other listed substance':continue
    assert len(a)==4 and a.isdigit() and 0<int(b)<13
    period=a+'-'+b.zfill(2)
    key=(proc,result,sub,unit)
    ref=(period,file,n,q,paid)
    if key not in roll:roll[key]=[0,ref,ref,hashlib.sha256()]
    acc=roll[key];acc[0]+=1
    acc[1]=min(ref,acc[1]);acc[2]=max(ref,acc[2])
    acc[3].update((json.dumps([file,n,*row[:4],*row[6:13]],ensure_ascii=False,separators=(',',':'))+'\n').encode())
  print(file,total,flush=True)
 logs=defaultdict(list)
 for (proc,result,sub,unit),(count,first,last,h)in sorted(roll.items()):
  site=ids[proc]
  r=dict(key=site['key'],process=proc,municipality=site['municipality'],state=site['state'],mun_code=site['mun_code'],match=result,substance=sub,unit=unit,rows=count,
       first=first[0],first_file=first[1]+'.csv',first_row=first[2],last=last[0],last_file=last[1]+'.csv',last_row=last[2],
       example_quantity=last[3],example_paid_BRL=last[4],selected_fields_sha256=h.hexdigest())
  out.append(r);logs[proc].append(r)
 save('receipts',out)
 save('funnel',[dict(file=a+'.csv',decision=b,rows=n)for (a,b),n in sorted(tally.items())])
 save('sites',[dict(key=t['key'],process=k,shared=multiple[t['lon'],t['lat']],matches=sum(r['rows']for r in logs[k]),
    direct=sum(r['rows']for r in logs[k]if r['match']=='Mapped substance'),first=min((r['first']for r in logs[k]),default=''),
    last=max((r['last']for r in logs[k]),default=''))for k,t in ids.items()])
 print('CFEM',sum(bool(x)for x in logs.values()),len(out),sum(t['rows']for t in out),sum(tally.values()),flush=True)

sigfiles=['br.html','data.html','meta.json','anm.zip','geo.html','sig.ods','cef.html','fees.ods','mine.ods','scm.html','mun.html','mun.zip']+[k+'.csv'for k in list(types.values())+receipts]
phases={'lic':'Licensing','lav':'Mining concession','pub':'Extraction registration','plg':'Garimpo permit'}
def register(put,links):
 paths=urls()
 for file in sigfiles:links['lode116/'+file]=paths[file]
 glossary={t['original']:t['english']for t in read('gloss')}
 areas={t['site']:t for t in read('areas')if t['site']}
 for t in read('sites'):
  k=t['key'];a=areas[k];phase=phases[a['kind']]
  status='CFEM · mapped material'if int(t['direct'])else 'CFEM · other listed material'if int(t['matches'])else 'Title · no matched CFEM'
  if int(t['matches']):status+=' · '+t['first']+' to '+t['last']
  inside='Title interior · no pit assignment'+(' · shared point'if t['shared']!='1'else '')
  put(k,'ANB',float(a['lon']),float(a['lat']),'Brazil',a['state'],a['name'],status,glossary[a['material']],'',phase,paths['br.html'],a['material'],
     file='lode116/anm.zip',position=inside,locator='SIGMINE FID '+a['fid']+' · '+a['display'],dated='ANM · December 2026')

def groups():
 z=zipfile.ZipFile(d/'micro.zip')
 def lines(k):
  for n,s in enumerate(z.open(k+'.txt'),1):yield n,s.decode('latin1').strip().split(';')
 assert dict(t for n,t in lines('TipoAssociacao'))['4']=='Grupamento Mineiro'
 assert dict(t for n,t in lines('TipoRequerimento'))['3']=='Requerimento de Grupamento Mineiro'
 a=[(n,t)for n,t in lines('ProcessoAssociacao')if t[2]=='4']
 wanted={t[0] for n,t in a}
 info={t[0]:(n,t)for n,t in lines('Processo')if t[0]in wanted}
 mapped={t['display']:t['site'] for t in read('areas')if t['site']}
 links=[];idx={}
 for n,(parent,child,k,start,end,_)in a:
  m,p=info[parent]
  decision='Closed association' if end else 'Check direction' if p[5]!='3' else 'Check group status' if p[3]!='S'or p[6]!='4' else 'Group file'
  row=dict(key='A'+str(n),group=parent,related=child,association_row=n,associated=start,dissociated=end,process_row=m,active=p[3],request=p[5],phase=p[6],decision=decision,
   site=mapped.get(child,''),first_site=mapped.get(parent,''))
  links.append(row)
  if decision=='Group file':idx[parent.replace('.','')]=parent
 save('links',links)
 print(len(idx),Counter(r['decision']for r in links),sum(bool(r['site'])for r in links),flush=True)
 assert not set(mapped)&set(idx.values())
 from decimal import Decimal
 ledger={};series={};jur='950734/2009';members=[t['related'].replace('.','')for t in links if t['group']==idx[jur]]
 for file in receipts:
  with (d/(file+'.csv')).open(encoding='latin1',newline='')as f:
   it=csv.reader(f);next(it)
   for n,r in enumerate(it,2):
    a,b,c,e,_,_,sub,state,code,name,q,unit,paid,_=r
    proc=pid(c,e)
    if proc not in idx and proc not in members:continue
    if not (unit.strip()and clean(sub)and all(re.fullmatch(r'\d+(,\d+)?',v)and Decimal(v.replace(',','.'))>0 for v in (paid,q))):continue
    period=a+'-'+b.zfill(2)
    ref=(period,file,n)
    key=(proc,clean(sub),state,code,clean(name),unit.strip())
    if proc==jur or proc in members:
     p=(*key,period)
     if p not in series:series[p]=[]
     series[p].append((file,n))
    if proc not in idx:continue
    if key not in ledger:ledger[key]=[0,ref,ref,hashlib.sha256()]
    val=ledger[key];val[0]+=1
    val[1]=min(val[1],ref);val[2]=max(val[2],ref)
    val[3].update((json.dumps([file,n,*r[:4],*r[6:13]],ensure_ascii=False,separators=(',',':'))+'\n').encode())
 out=[]
 for (proc,sub,state,code,name,unit),(n,b,e,h)in sorted(ledger.items()):
  out.append(dict(key='P'+str(len(out)+1),group=idx[proc],substance=sub,state=state,code=code,municipality=name,unit=unit,rows=n,first=b[0],first_file=b[1]+'.csv',first_row=b[2],last=e[0],last_file=e[1]+'.csv',last_row=e[2],selected_fields_sha256=h.hexdigest()))
 save('grouped',out)
 save('juruti',[dict(process=p,period=t,substance=s,state=a,code=c,municipality=m,unit=u,rows=len(rr),file=rr[0][0]+'.csv',csv_rows='|'.join(str(y)for x,y in rr)) for (p,s,a,c,m,u,t),rr in sorted(series.items())if all(x==rr[0][0]for x,y in rr)])
 assert sum(int(t['rows'])for t in read('juruti'))==sum(map(len,series.values()))
 print('Group fees',len({t['group']for t in out}),len(out),sum(t['rows']for t in out),flush=True)

from tarn import textpages
def fluids():
 import pdfplumber
 from decimal import Decimal as D
 val=lambda t:D(t.replace(',','.'))
 path=d/'uf3.pdf';pages=textpages(path);out=[];matches=defaultdict(list)
 with pdfplumber.open(path)as pdf:
  for i in range(98,102):
   pg=pdf.pages[i-1]
   x=[c.bbox[0] for c in pg.find_tables()[0].columns]+[pg.width]
   words=pg.extract_words()
   for v in words:
    if not re.fullmatch(r'IF-\d+',v['text']):continue
    cells=['']*(len(x)-1)
    for w in words:
     if abs(w['top']-v['top'])>3:continue
     j=next(j for j in range(len(cells)) if x[j]<=(w['x0']+w['x1'])/2<x[j+1])
     assert not cells[j],(v,cells,w)
     cells[j]=w['text']
    [(ln,line)]=[(n,t)for n,t in enumerate(pages[i-1].splitlines(),1)if t.split()[:1]==cells[:1]]
    assert line.split()==[c for c in cells if c],(cells,line)
    if i==98:
     key,ice,th,salt,zf,bl=cells
     melt=cl=co=den=''
     a=-val(ice)
     alt=D('1.78')*a-D('.0442')*a**2+D('.000557')*a**3
    else:
     key,melt,ice,co,th,cl,salt,den=cells
     zf=bl=''
     assert bool(cl)==bool(salt)
     if cl:
      a=val(cl)
      alt=D('15.52022')-D('1.02342')*a-D('.05286')*a*a
      if co:matches[val(cl),val(co),round(val(salt),2)].append(key)
    delta=val(salt)-alt if salt else ''
    status=('Agrees' if abs(delta)<=D('.00005')else 'Check formula')if salt else 'Thermal only'if any(cells[1:])else 'Empty source row'
    out.append(dict(key=key,fluid='Aqueous'if i==98 else 'Aqueous–carbonic',page=i,line=ln,printed=i-17,TfCO2_C=melt,Tfg_C=ice,ThCO2_C=co,Th_total_C=th,TfClat_C=cl,wt_NaCl_eq=salt,
     rho_ZF=zf,rho_BL=bl,rho=den,recalculated=round(alt,7)if salt else '',delta=round(delta,7)if salt else '',audit=status,sha256=sha(line.encode())))
 save('inclusions',out)
 print(Counter(t['audit']for t in out),[(t['key'],t['wt_NaCl_eq'],t['delta'])for t in out if t['audit']=='Check formula'])
 cols=[re.findall(r'\b\d+,\d+\b',s)for s in pages[72].splitlines()]
 cols=[x for x in cols if len(x)==7]
 print(len(cols))
 headers='X_H2O X_CO2 X_NaCl mol_fraction_NaCl molarity_NaCl salt cl rho_aq th_co2 Vm_CO2 rho_CO2 Vfrac_CO2 Vm rho'.split()
 assert len(cols)==len(headers)
 models=[]
 for i,col in enumerate(zip(*cols),1):
  a=dict(zip(headers,col));cand=matches[val(a['cl']),val(a['th_co2']),val(a['salt'])]
  models.append(dict(key='C'+str(i),**a,candidates='|'.join(cand),closure=sum(map(val,col[:3]))))
 save('models',models)

def compare():
 from pyproj import Geod
 tags=table('Tarn-windows')
 w={(r['candidate'],r['code']):r for r in table('Overprint-records')if r['source']=='MED'}
 y={r['key']:r for r in table('Karoo-pairs')}
 pairs=[];windows=[]
 for r in table('Tarn-pairs'):
  k=r['key'];zone,a,b=k.split('-')
  l,h=w[zone,a],w[zone,b]
  assert l['original_row']==y[k]['a_row']and h['original_row']==y[k]['b_row']
  assert (l['evidence']!=h['evidence'])==(r['report']=='contrast')
  def core(row):
   u=set(filter(None,row['strict_mapped_list'].split('|')))
   assert r['focus'].lower()not in u
   return u
  x,z=core(l),core(h)
  def j(a):return ' | '.join(sorted(a))
  flag=lambda t:int(r['within']=='1'and t)
  pairs.append(dict(key=k,area=zone,focus=r['focus'],left=l['name'],right=h['name'],left_row=l['original_row'],right_row=h['original_row'],
   report=r['report'],metres=r['metres'],common=y[k]['common'],left_only=y[k]['a_only'],right_only=y[k]['b_only'],full_shared=r['shared'],within=int(r['within']),
   matched=flag(r['gap']=='0'),shared=j(x&z),a=j(x-z),b=j(z-x),overlap=len(x&z),balance=flag(len(x)==len(z)),joint=flag(len(x)==len(z)and r['gap']=='0'),
   distinct=flag(len(x)==len(z)and r['gap']=='0'and len(x&z)>=3 and float(r['metres'])>0)))
 for t in tags:
  a=[p for p in pairs if p['area']==t['key']]
  def summary(x):
   return dict(n=len(x),change=sum(p['report']=='contrast'for p in x))
  values={}
  for f in ('within','matched','balance','joint','distinct'):
   for name,num in summary([p for p in a if p[f]]).items():values[f+'_'+name]=num
  windows.append(dict(key=t['key'],place=t['place'],focus=t['focus'],pairs=len(a),contrasts=summary(a)['change'],**values))
 save('windows',windows);save('pairs',pairs)
 print({k:sum(t[k]for t in windows)for k in list(windows[0])[3:]})
 old={t['key']:t for t in table('Karoo-field')}
 new={
 'L06-189638-189641':('Frøyså 1 and 4','ivel.pdf',10,'pp. 220–221 · nos. 9 and 12','Group at both',
  'Both entries name monazite. The list for 4 continues on p. 221 across a figure caption. No. 3 also records it in waste.',
  'No Ce analysis follows from a historical group name. A match by quarry number needs a map check.',
  'Find tagged specimens from both quarries. Measure grain chemistry and compare inclusion trails across feldspar textures.'),
 'L06-299334-222408':('Håverstad 8a and 8b','ivel.pdf',27,'p. 237 · nos. 79, 83–84','Unmatched names',
  'The sequence moves from Håverstad 7 to Eptevann. Heia is number 3.',
  'Similar spelling cannot tie Heiegruva or prospect 8b to the older opening.',
  'Seek a later numbered quarry plan or field labels with coordinates before transferring mineral identifications.'),
 'L21-265192-8854':('Taylor Road Dumps and Taylor Mine','taylor.pdf',8,'The Picking Table 58(1) · historical photo caption','Reworked waste',
  'The caption identifies the dump as surviving Taylor Mine tram waste. The tram was dismantled before 1910. Part of the pile was reprocessed during World War II.',
  'A mine and its transported waste cannot serve as independent exposures along a proposed fluorapatite front.',
  'Trace labelled material to levels or faces before testing for a change in apatite chemistry.')}
 out=[]
 for r in pairs:
  if not r['matched']or r['report']!='contrast':continue
  k=r['key']
  if k in old:
   t=old[k];record=(t['site'],'ivel.pdf',t['page'],'Entries '+t['entries']+' · grid PDF '+t['grid']+' · '+t['row'],
    {'L06-32604-189643':'Group at both','L06-189636-189637':'Unequal exposure','L01-189696-223811':'Waste and flooded pit'}[k],t['fact'],t['limit'],t['test'])
  else:record=new[k]
  out.append(dict(key=k,**dict(zip('site file page locator verdict observation limit test'.split(),record))))
 save('field',out)
 checks=[]
 for j,a,b,offset in [(1,'189640','144232','about 20 m east'),(2,'144232','189641','about 100 m north')]:
  def xy(i):
   v=w['L06',i];return float(v['longitude']),float(v['latitude'])
  bearing,_,metres=Geod(ellps='WGS84').inv(*xy(a),*xy(b))
  checks.append(dict(key='F'+str(j),start=a,end=b,from_xy=xy(a),to_xy=xy(b),metres=round(metres,2),bearing=round(bearing%360,2),survey=offset))
 save('offsets',checks)

def concession():
 keys=['808954/1975','850010/1991','850011/1991']
 a={t['process']:t for t in read('areas')if t['process']in keys}
 assert all(t['site']for t in a.values())
 ids=[int(a[s]['fid']) for s in keys]
 meta,ix,geom,cols=og.read(d/'anm.zip',fids=ids,force_2d=True,return_fids=True,columns=['PROCESSO'])
 assert list(ix)==ids and list(cols[0])==keys
 q=sh.from_wkb(geom)
 def hectares(p):return round(abs(g.geometry_area_perimeter(sh.orient_polygons(p))[0])/10000,4)
 union=sh.union_all(q)
 overlap=q[0]&q[1]
 assert not (q[0]&q[2]).area and not (q[1]&q[2]).area
 import pyproj
 from shapely.ops import transform
 local=pyproj.Transformer.from_crs(4674,31981,always_xy=True).transform # SIRGAS 2000 UTM 21S
 x0,y0,x1,y1=transform(local,union).bounds
 def draw(poly):
  u=transform(local,poly)
  s=''
  for p in sh.get_parts(u):
   for ring in [p.exterior,*p.interiors]:
    s+='M'+' '.join(f'{10+(x-x0)*320/(x1-x0):.2f},{12+(y1-y)*320/(x1-x0):.2f}' for x,y in ring.coords)+'Z'
  return s
 records=[]
 for name,p in zip(keys+['Overlap','Union'],[*q,overlap,union]):
  t=a.get(name,{})
  records.append(dict(key=t.get('site',name),process=name,registered=t.get('ha',''),geodesic=hectares(p),projected=round(transform(local,p).area/10000,4),path=draw(p)))
 save('shapes',records)
 assert round(hectares(overlap),2)==38.05
 assert abs(sum(map(hectares,q))-hectares(overlap)-hectares(union))<.001
 print([(r['process'],r['geodesic'],r['projected'],len(r['path']))for r in records])
def sources():
 paths=urls()
 records=[];pages=[]
 def put(file,scope,ns=()):
  path=d/file if file!='ivel.pdf'else Path('lode111/ivel.pdf')
  b=path.read_bytes()
  url=paths[file]if file!='ivel.pdf'else next(t['url'] for t in table('Karoo-sources')if t['file']==path.as_posix())
  records.append(dict(file=path.as_posix(),url=url,bytes=len(b),sha256=sha(b),scope=scope))
  if ns:
   text=textpages(path)
   for n in sorted(set(ns)):
    s=text[n-1];pages.append(dict(file=file,page=n,chars=len(s),sha256=sha(s.encode())))
 for file in sigfiles:
  scope='CFEM · collection' if file.split('.')[0]in receipts+['fees','cef']else 'IBGE · municipal boundaries' if file.startswith('mun')else 'SCM · title registers' if file.split('.')[0] in [*types.values(),'mine','scm']else 'SIGMINE · title polygons and documentation'
  put(file,scope)
 for k in ['micro.zip','micro.ods','micro.html','links.pdf']:put(k,'ANM · SCM microdata and associations')
 for k,scope,ns in [
 ('jur','SLR · Juruti · Exhibit 96.2',[1,23,43,44,45,46]),('yr','USGS · 2024 Brazil',[1,11]),
 ('board','ANM 32nd public meeting · §2.3.2',[1,11]),('protocol','Diário Oficial · 1 October 2021 · GM 287',[1]),
 ('uf3','Borges 2010 · São Jorge · UFPA',[1,23,24,55,56,57,58,59,61,62,67,68,69,70,71,72,73,77,81,82,98,99,100,101]),
 ('ivel','Bjørlykke 1935 · Iveland · re-read',[10,11,15,22,27,34,35,36,91,92,100,101]),
 ('taylor','The Picking Table · Taylor Road Dump',[1,8]),('bm','Kasatkin et al. 2020 · MMF 56077',[1,3,4,7])]:
  put(k+'.pdf',scope,ns)
 put('sj.html','UFPA · item metadata')
 put('buk.html','Evseev · caption · Fersman 45305')
 save('sources',records);save('pages',pages)
 print('Sources',len(records),len(pages))

def stories():
 a=[]
 def put(k,place,f,n,where,label,evidence,inference,caution):
  a.append(dict(key=k,place=place,file=f,page=n,locator=where,label=label,observation=evidence,interpretation=inference,limit=caution))
 def nord(k,p,tag,label,o,j,c):put(k,'Iveland','ivel.pdf',p,tag,label,o,j,c)
 nord('green',10,'p. 220 · entry 12','A green interior at Frøyså 4',
  'The inner feldspar is often green and translucent. Microscopically it has very fine albite strings.',
  'Bjørlykke interprets the pink coarse perthite as an alteration of this green feldspar.',
  'Texture alone cannot distinguish redistribution inside the crystal from addition by a new fluid.')
 nord('seam',11,'p. 221 · end of entry 12','Molybdenite enters microcline',
  'At the east end, sulphides accompany green microcline. Molybdenite penetrates the crystal surface by 3–4 mm.',
  'The author infers that molybdenite formed before microcline growth ended.',
  'Growth could overlap. Neither a post-growth coating nor an order relative to monazite follows.')
 nord('alkali',35,'pp. 244–246 · oxide determinations','Can a texture change without a new fluid?',
  'Green string perthite to reddish vein perthite, K₂O 11.84 to 11.92%, Na₂O 3.22 to 3.32%. The differences are +0.08 and +0.10 percentage points.',
  'The author considers both differences within analytical error and favours transformation without detectable replacement.',
  'The assay paragraph gives no specimen ID or numerical error. Fig. 9 identifies Kåbuland 1. Do not transfer the assays to Frøyså or exclude fluid exchange.')
 nord('plate',100,'p. 310 · plate key and facing plate','Which quarry supplied the sections?',
  'The plate identifies Kåbuland 1, no. 99. Sections across the green and pink boundary were examined under crossed polars.',
  'The author sees fine lamellae gathering into larger albite veins as twinning changes.',
  'Test this mechanism at Frøyså with paired traverses and mapped vein contacts. The plate itself is from a different quarry.')
 def sj(k,p,tag,label,o,j,c):put(k,'São Jorge','uf3.pdf',p,tag,label,o,j,c)
 sj('replace',56,'p. 39 · below Fig. 5.15 and §5.4 p. 44','Chlorite before feldspar alteration',
  'Hornblende and biotite give way to chlorite. K-feldspar is albitized and plagioclase breaks down to sericite, carbonate and epidote.',
  'Borges places the onset of chloritization first and describes continued chloritization during feldspar alteration.',
  'The interval overlaps. A strict sequence of non-overlapping mineral growth would misstate the text.')
 sj('magnetite',55,'pp. 38–39 · Fig. 5.15','Gold inside magnetite',
  'The study reports gold inclusions about 1.5 µm across in magnetite and illustrates one with a backscattered-electron image and spectrum.',
  'The author associates the first gold generation with oxidation and hydrothermal magnetite.',
  'An inclusion is a textural constraint. It does not by itself establish oxygen fugacity.')
 sj('pyrite',59,'pp. 41–42 · Fig. 5.18 · 25-LR-NP','A fracture in pyrite',
  'A gold crystal occupies a fracture in pyrite. The second image shows gold enclosed in vein quartz.',
  'At this contact the pyrite pre-dates its fracture fill.',
  'A proposed additional occurrence in the pyrite lattice is less certain. No IF number is tied to either image.')
 sj('mix',82,'p. 65 · conclusions','A second episode of gold deposition?',
  'Borges distinguishes two aqueous populations and a water–carbon dioxide population.',
  'The proposed main gold event involves fluid mixing, phyllic alteration and sulphidation.',
  'This genetic model does not date each inclusion. Test it with growth-zone maps, crosscutting trails and matched chemistry.')
 put('specimen','Bukuka','buk.html','','Selected finds · second wolframite caption','A museum number for wolframite',
  'Evseev pairs wolframite and molybdenite with Fersman 45305, G. Morozov, 1947. The preceding image has a question mark on the locality.',
  'This gives a catalogue lead for a specimen association only.',
  'No pit, growth order or 2019 code follows. Consult the accession register separately from bismuthinite 56077.')
 put('pit','Bukuka','bm.pdf',4,'p. 56 · Figs. 3–4','A separate bismuthinite label',
  'The published label for 56077 and the secondary veinlets on the altered specimen document a different piece of evidence.',
  'The oxidation textures post-date the host. The illustrated label reaches the deposit.',
  'Neither accession joins the pit 18 specimen 3/56 to 2019 vein sample Buk-4. Seek a pit plan and sampling log.')
 save('events',a)

def build(original=False):
 if original:
  audit();declarations();groups();concession();fluids();sources()
 compare();stories()
 files={Path(t['file']).name:t for t in read('sources')}
 assert set(sigfiles)<=set(files)
 payload=dict(urls={name:t['url'] for name,t in files.items()})
 def attach(k,rows,fields=None):
  fields=fields.split()if fields else list(rows[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 for k,n in dict(windows=54,field=6,pairs=566,events=10,inclusions=97,models=7,shapes=5,links=2672,grouped=476,offsets=2).items():
  rows=read(k)
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  attach(k,rows)
 assert {r['key']for r in read('field')}=={r['key']for r in read('pairs')if r['report']=='contrast'and r['matched']=='1'}
 assert Counter(t['audit']for t in read('inclusions'))=={'Thermal only':64,'Agrees':30,'Check formula':2,'Empty source row':1}
 titles=read('areas');fees=read('receipts');sites={t['key']:t for t in read('sites')}
 assert len(titles)==len(set(t['key']for t in titles))==44896 and len(sites)==41779
 assert set(sites)=={r['site']for r in titles if r['site']}
 assert all(t['site']==(''if t['hold']else t['key'])for t in titles)
 assert sum(int(t['rows'])for t in read('funnel'))==2320681
 assert sum(int(t['rows'])for t in fees)==sum(int(t['matches'])for t in sites.values())==1419566
 assert len({t['key'] for t in fees})==21155
 assert sum(int(t['rows'])for t in read('grouped'))==39446
 assert sum(int(t['rows'])for t in read('juruti'))==691
 for t in titles:t['shared']=sites.get(t['key'],{}).get('shared','')
 attach('titles',titles,'key display kind fid title_row phase uf material ha computed_ha lon lat mun_code municipality state substances hold shared')
 attach('receipts',fees,'key substance unit rows first last first_file first_row last_file last_row example_quantity example_paid_BRL')
 attach('gloss',read('gloss'))
 attach('juruti',read('juruti'))
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Lavra.json',b)
 print('Lavra',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Lavra*')if p.suffix in ('.csv','.json')}==manifest['lavra_audits']
 from study_pack import verify_register
 verify_register(root,'Lavra')
 sites=read('areas')
 assert {k for k in rows if k.startswith('ANB-')}=={t['site']for t in sites if t['site']}
 glossary={t['original']:t['english']for t in read('gloss')}
 for t in sites:
  if not t['site']:continue
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4]
  v=data['regional'][k]
  assert v['source']=='ANB'and v['primary']==glossary[t['material']],k
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
