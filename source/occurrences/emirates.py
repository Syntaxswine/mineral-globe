"""Gulf quarry references and facility evidence. No contacts are retained."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,sys,math,json,re,hashlib,zipfile
from yukon import table,blob,sha
root=Path('../..')
d=Path('gulf102')
def read(k):return table('Emirates-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Emirates-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
doi='https://doi.org/10.58153/w1623-zws90'
fi_sites={3:206,4:142,5:202,11:188,18:164,19:153,20:374,21:156,22:91,23:161,24:203,29:72,50:132}
PLACE={'FIN%04d'%k:'GTK-'+str(i)for k,i in fi_sites.items()}
PLACE['ARE0088']='AEQ-96'
products={94:('Dolomite','Limestone'),95:('Limestone',''),96:('Limestone',''),102:('Gabbro','')}
def rows(which):
 import pyogrio,shapely as sh
 p=d/(which+'.zip')
 with zipfile.ZipFile(p)as f:
  fil=next(k for k in f.namelist()if k.endswith('.shp'))
  assert f.testzip()is None
 uv=load('uv')
 ident='44252'if which=='quarry'else '44227'
 meta,=[r for k,r in uv['files']['entries'].items()if ident in k]
 assert meta['links']['content']==urls()[p.name]
 assert 'md5:'+hashlib.md5(p.read_bytes()).hexdigest()==meta['checksum'] and p.stat().st_size==meta['size']
 a,b,c,v=pyogrio.raw.read('/vsizip/'+p.resolve().as_posix()+'/'+fil,return_fids=True)
 assert a['crs']=='EPSG:4326'and len(b)==(131 if which=='quarry'else 24)
 for j,pt,r in zip(b,c,zip(*v)):
  t=dict(zip(a['fields'],r))
  x,y=sh.from_wkb(pt).coords[0]
  i=int(t['OBJECTID'])
  assert int(j)+1==i and 54<x<57 and 23<y<27
  yield dict(num=i,fid=int(j),name=t['name'],lon=x,lat=y,emirate=t['emirate'],file=p.name,layer=fil),t
def survey():
 import yearbook
 items=[];shared=defaultdict(list)
 for r,t in rows('quarry'):
  name=r['name'];k=r['num'];s=t['Status']
  cls='Quarry label'if re.search(r'QUARR|QRY|MINING',name,re.I)else 'Operator evidence'if k in products else ''
  if s.lower()=='installing':reason='Installation only'
  elif s=='washing unit':reason='Washing unit'
  elif k in (10,20,50,101,104,111,130):reason='Emirate needs review'
  elif cls:reason=''
  elif 'crush'in name.lower():reason='Crusher label only'
  else:reason='Need working evidence'
  site='AEQ-'+str(k)if not reason else ''
  p,q=products.get(k,('',''))
  items.append(dict(r,status=s,classification=cls,reason=reason,site=site,primary=p,secondary=q,world='',same_xy=''))
  shared[r['lon'],r['lat']].append(k)
 _,w,_=yearbook.spatial([[r['lon'],r['lat'],'','','','','',r['num']]for r in items],table('country-coverage'))
 for r in items:
  r['world']=w.get(r['num'],'')
  r['same_xy']='|'.join(str(k)for k in shared[r['lon'],r['lat']]if k!=r['num'])
  if r['site']:assert r['world']=='AE'
 print('Registry',Counter(r['reason']for r in items),Counter(r['status']for r in items if r['site']))
 save('records',items)
def mapped():return [t for t in read('records')if t['site']]
files='uv.json mo.html quarry.zip year.pdf fimyb.pdf op.html gain.pdf'.split()
def register(put,links):
 u=urls()
 for k in files:links['gulf102/'+k]=u[k]
 for t in mapped():
  put(t['site'],'AEQ',float(t['lon']),float(t['lat']),'United Arab Emirates',{'RAK':'Ras Al Khaimah','AD':'Abu Dhabi'}.get(t['emirate'],t['emirate']),
    t['name'],t['status'],t['primary'],t['secondary'],'Quarry reference',doi,', '.join(filter(None,[t['primary'],t['secondary']])),
    position='Registry point · face unknown',file='gulf102/quarry.zip',locator='MOCCAE · quarry OBJECTID '+t['num'],dated='Downloaded Dec 2018 · survey date unknown')

def pages(name):
 import subprocess
 return subprocess.check_output(['pdftotext','-layout',d/(name+'.pdf'),'-'],stderr=subprocess.DEVNULL).decode('utf-8').split('\f')
def sources():
 names=files+'cement.zip gain2.pdf drusy.pdf drusy2.pdf drusy.json shaam.pdf riddhi.html red.html adm.json other.json uae.json border.json ethp.pdf mh.pdf rose.pdf pge.pdf nok.pdf plate.pdf'.split()
 u=urls()
 assert load('border')['gjDownloadURL']==u['adm.json']
 assert sha((d/'other.json').read_bytes())in (d/'uae.json').read_text()
 save('sources',[dict(file=str(d/k).replace('\\','/'),sha256=sha((d/k).read_bytes()),bytes=(d/k).stat().st_size,url=u[k]) for k in names])
def outlines():
 import pyogrio,pyproj,shapely as sh
 from shapely.geometry import shape
 f=[t for t in json.loads((root/'Vugg-OSM-quarries.geojson').read_bytes())['features']if t['properties']['extract']=='GCC' and t['geometry']]
 pr=pyproj.Transformer.from_crs(4326,32640,always_xy=True).transform
 raw=[shape(t['geometry'])for t in f]
 g=[sh.transform(t,pr,interleaved=False)for t in raw]
 tree=sh.STRtree(g)
 boundaries=[[(r['properties']['shapeName'],shape(r['geometry']))for r in load(k)['features']]for k in ('adm','other')]
 surveys={}
 for name,src,wkid in [('TW','tmp/footprints.shp',6933),('Maus','portal70/world.gpkg',4326)]:
  proj=pyproj.Transformer.from_crs(4326,wkid,always_xy=True).transform
  meta,fid,geom,cols=pyogrio.raw.read(src,return_fids=True,bbox=(*proj(54,23),*proj(57,27)))
  assert pyproj.CRS(meta['crs']).equals(pyproj.CRS.from_epsg(wkid))
  surveys[name]=(proj,sh.STRtree(sh.from_wkb(geom)),fid)
 plans={};out=[];plants=[]
 a=read('records')
 geod=pyproj.Geod(ellps='WGS84')
 def distance(t):return geod.inv(x,y,float(t['lon']),float(t['lat']))[-1]
 for kind,t in [('Q',t)for t in a]+[('C',dict(r,inputs=' | '.join(v.strip()for v in (s['row_materi']or '').splitlines())))for r,s in rows('cement')]:
  x,y=float(t['lon']),float(t['lat']);n=int(t['num'])
  p=sh.Point(*pr(x,y))
  hits=sorted(tree.query(p,predicate='within'))
  assert hits==sorted(sh.STRtree(raw).query(sh.Point(x,y),predicate='within'))
  i=min(hits,key=lambda j:g[j].boundary.distance(p))if hits else tree.nearest(p)
  unit=f[i]['properties'];z=g[i];key=unit['id']
  adm=[[name for name,s in dataset if s.contains(sh.Point(x,y))]for dataset in boundaries]
  assert adm[0]==adm[1] and len(adm[0])==1,(n,adm)
  conflict=adm[0][0]!={'RAK':'Ras al-Khaimah','AD':'Abu Dhabi'}.get(t['emirate'],t['emirate'])
  if kind=='Q':assert conflict==(n in (10,20,50,101,104,111,130))
  satellite={}
  for s,(proj,u,ids)in surveys.items():
   satellite[s]='|'.join(str(int(ids[j])+(s=='TW'))for j in sorted(u.query(sh.Point(*proj(x,y)),predicate='within')))
   if satellite[s]:print(kind,n,s,satellite[s])
   if kind=='Q':assert not satellite[s]
  if key not in plans:
   rings=[]
   for poly in sh.get_parts(z.simplify(2)):
    for ring in [poly.exterior,*poly.interiors]:
     rings.append([[round(u,1),round(v,1)]for u,v in ring.coords])
   plans[key]=dict(osm=key,geometry=json.dumps(rings,separators=(',',':')),area_m2=unit['square_m'],name=unit['name'])
  if kind=='C':
   closest=min(a,key=distance)
   plants.append(dict(t,nearest=closest['num'],metres=round(distance(closest),2)))
  out.append(dict(ref=kind+str(n),number=n,adm=adm[0][0],mismatch=int(conflict),east=round(p.x,1),north=round(p.y,1),
    inside='|'.join(f[j]['properties']['id']for j in hits),osm=key,edge_m=round(z.boundary.distance(p),2),TW_inside=satellite['TW'],Maus_inside=satellite['Maus']))
 print(len(plans),Counter((r['ref'][0],bool(r['inside']),not r['inside'] and r['edge_m']<=250)for r in out))
 save('comparison',out);save('plans',plans.values());save('plants',plants)

# Figure 9. Axes and bar edges were read visually, then bar heights
# independently recovered from both publisher layouts at fixed scale.
def histograms():
 from PIL import Image
 import numpy as np,subprocess
 series=[
 ('Fine dolomite','50–100 µm',[7,3,3,1,2,1],list(range(90,151,10)),93,143,118,'',''),
 ('Medium dolomite','>100–500 µm',[4,7,2,0,4,2,1],list(range(60,201,20)),73,188,130.5,'',''),
 ('Coarse dolomite','>500 µm',[1,4,7,11,16,22,6,1],list(range(100,261,20)),118,233,175.5,21.8,25.1),
 ('Blocky calcite','coarse',[7,3,2,3,0,1],[100,120,140,160,180,200,210],'','',148,20.8,20.8)]
 axes=[('drusy',10,104,127,1040,672,[(135,395,332,29.45),(572,824,334,28.4),(125,403,644,8.94),(588,837,645,29.5)]),
       ('drusy2',11,104,469,965,702,[(188,448,318,29.5),(625,877,320,28.5),(179,456,629,8.96),(641,890,630,29.5)])]
 obs=defaultdict(dict)
 for file,page,x,y,w,h,a in axes:
  args=['pdftoppm','-f',page,'-l',page,'-singlefile','-scale-to',1610,'-x',x,'-y',y,'-W',w,'-H',h,'-png',d/(file+'.pdf')]
  b=subprocess.check_output(list(map(str,args)),stderr=subprocess.DEVNULL)
  rgb=np.array(Image.open(io.BytesIO(b)).convert('RGB'),dtype=int)
  blue=(rgb[:,:,2]>rgb[:,:,0]+50)&(rgb[:,:,2]>rgb[:,:,1]+25)
  for j,(left,right,base,step)in enumerate(a):
   counts=series[j][2]
   for k,n in enumerate(counts):
    mid=round(left+(k+.5)*(right-left)/len(counts))
    col=blue[base-round(step*(25 if j==2 else 8)):base,mid-2:mid+3].sum(axis=0)
    value=round(float(np.median(col))/step)
    assert value==n,(file,j,k,n,col,value)
    obs[j,k][file]=value
 text=' '.join(pages('drusy')[7].split())
 assert all(x in text for x in ['93 to 143','73 to 188','118 to 233','21.8 to 25.1','20.8 wt%','148','118','130.5','175.5'])
 hist=[];bars=[];bounds=[]
 for j,(host,size,counts,edges,low,high,v,mn,mx)in enumerate(series):
  panel='ABCD'[j]
  for k,n in enumerate(counts):
   bars.append(dict(panel=panel,bin=k+1,left=edges[k],right=edges[k+1],manual=n,**obs[j,k]))
  for rule in ['Tick edges','Left tick as centre','Right tick as centre']+(['Regular final tick']if j==3 else []):
   a,b=edges[:-1],edges[1:]
   if rule=='Regular final tick':b[-1]=220
   shift={'Left tick as centre':-.5,'Right tick as centre':.5}.get(rule,0)
   def mean(t):return sum(n*(x+(shift+t)*(y-x))for x,y,n in zip(a,b,counts))/sum(counts)
   l,h=mean(0),mean(1)
   bounds.append(dict(panel=panel,rule=rule,least=round(l,4),most=round(h,4),midpoints=round(mean(.5),4),reported=v,inside=int(l<=v<=h)))
  assert j==3 or (low+high)/2==v
  hist.append(dict(panel=panel,host=host,size=size,n=sum(counts),low=low,high=high,reported=v,statistic='av.'if j!=3 else 'single summary',salt_low=mn,salt_high=mx,
    salinity=['No number for fine crystals','Small inclusions, unmeasurable','Range from §4.4. Abstract also gives 23.4.','Postdates dolomite'][j],locator='Water 13, 1908 · §4.4 p.8 and Fig.9'+panel+' p.10 (v2)'))
 save('bars',bars);save('hosts',hist);save('bounds',bounds)
 print([(r['panel'],r['least'],r['most'],r['reported'],r['inside'])for r in bounds])

def facilities(original):
 # PDF page, pdftotext -layout line carrying company or facility.
 locators={
  ('FIN',11):'3 9 4 12 5 14 4 33 11 35 13 42 13 48 16 50 17 52 18 57 4 59',
  ('FIN',12):'21 1 22 3 23 5 24 7 19 9 20 11 24 26 4 32 5 34 29 47 4 54 4 57',
  ('FIN',13):'24 2 36 13 37 15 17 16 38 17 39 19 40 21 50 23 17 24 41 25 11 29 42 31 43 33 44 34 45 35 39 36 40 38 50 40 11 42 24 44 5 46',
  ('ARE',7):'93 21 32 23',('ARE',8):'70 43 71 47 69 50 68 54 82 56 83 60 84 62',('ARE',9):'85 1 86 4 87 6 88 7'}
 reference={};idx=Counter()
 for (code,page),values in locators.items():
  x=list(map(int,values.split()))
  for n,k in zip(x[::2],x[1::2],strict=True):
   fid=code+'%04d'%n
   idx[fid]+=1
   reference['FAC_'+fid+'_%02d'%idx[fid]]=(page,k)
 leads={82:'3',83:'45',84:'6',85:'87|89|91|95',86:'36|71',87:'47',88:'96'}
 notes={93:'No identified Derwent chromite working.',32:'The Wasit listing lacks a locality.',70:'Glass company. Check for a separate industrial sand pit.',71:'The glass plant cannot locate a sand quarry.',
 68:'Fujairah Natural Resources Corp. needs a named excavation.',69:'Separate the building products site from its sand supply.',
 85:'Ghalilah is distinct from the registry labels. Multiple RAK Rock records.',86:'Two similar labels. The operator identifies Al Tawyeen limestone. The identity of each point is unresolved.',
 88:'Stevin, Khor Khuwair and Saqr Port. Registry spells it STEVEN. Shared area with RAK Rock. Operation link only.'}
 fi=table('Suomi-facilities')
 raw={r['entry']:r for r in table('Yearbook')if r['code']in ('FI','AE')}
 assert raw.keys()==reference.keys()
 lines={};out=[]
 if original:lines={k:pages(k)for k in ['year','fimyb']}
 else:prior={t['entry']:t for t in read('facilities')}
 for key,(page,k)in reference.items():
  row=raw[key];fid=row['facility'];n=int(fid[3:])
  site=row['site'];assert site==PLACE.get(fid,'')
  if fid.startswith('FIN'):
   f=[t for t in fi if t['facility']==fid]
   nearby='|'.join(t['site']for t in f if t['site'])
   note=next(t for t in f if not site or t['site']==site)['question']
   if n==5:note='GTK calls the mine Sotkamo. Deposit Talvivaara, operator Terrafame.'
   file='fimyb'
  else:
   nearby=leads.get(n,'')
   note=notes.get(n,'Plural quarries in the chapter. Operator resemblance alone cannot select one excavation.')
   file='year'
  line=' '.join(lines[file][page-1].splitlines()[k-1].split())if original else prior[key]['pdf_line']
  assert len(line)>12
  out.append(dict(entry=key,facility=fid,record=row['record'],name=row['name'],operator=row['operator'],place=row['place'],status=row['status'],
   commodity=row['commodity'],form=row['form'],site=site,leads=nearby,note=note,file=file+'.pdf',page=page,line=k,pdf_line=line,url=row['source']))
 print('Facility results',Counter((t['facility'][:3],bool(t['site']))for t in out))
 save('facilities',out)

revision='da1d0b9e0f2845a2d16e503883e3e7144be84174'
def model():
 g=[r for r in table('broth-audit')if r['scenario']=='sabkha_dolomitization']
 assert len(g)==21 and {r['revision']for r in g}=={revision}
 return {r['initial_field']:r['model_value']for r in g}
def brine(original):
 # Bontognali 2008, printed p.55. Join by site AND depth, never by row number alone.
 if original:
  text=' '.join(pages('ethp')[57].split())
  groups={}
  for label,ncols in [('2.2',8),('2.3',3)]:
   part=text.split('Tab. '+label+'.')[0].split('Site Depth (cm)')[-1]
   fields=part[part.index('1 0.0 '):].split()
   assert len(fields)==6*(2+ncols)
   groups[label]={tuple(fields[i:i+2]):fields[i+2:i+ncols+2]for i in range(0,len(fields),ncols+2)}
  assert groups['2.2'].keys()==groups['2.3'].keys()
  measurements=[]
  for idx,(site,depth)in enumerate(groups['2.2'],1):
   key=site,depth
   vals=groups['2.2'][key]+groups['2.3'][key]
   assert ('*' in ''.join(vals))==(site=='1')
   measurements.append(dict(row=idx,site=site,depth=depth,source='Wood et al. (2002) · local seawater'if site=='1'else 'Bontognali (2008) · pore water',
    **dict(zip('Mg sd_Mg Ca sd_Ca Fe sd_Fe Sr sd_Sr Cl SO4 NO3'.split(),vals,strict=True)),page=58))
  save('pore',measurements)
 g=model();out=[]
 mass=dict(Mg=24.305,Ca=40.078,Sr=87.62,Fe=55.845,Cl=35.45,S=32.06,SO4=96.06)
 for r in read('pore'):
  for x,y in [('Mg','Ca'),('Ca','Cl'),('Mg','Cl'),('Sr','Ca'),('Fe','Ca'),('S','Cl'),('SO4','Cl')]:
   pool='S_sulfate'if x in ('S','SO4')else x
   field='SO4'if pool=='S_sulfate'else x
   if r[field]=='-':continue
   num=lambda k:float(r[k].rstrip('*'))
   ratio=num(field)/num(y)
   pred=float(g[pool])*mass[y]/(float(g[y])*mass[x])
   # Sensitivity only, not statistical confidence. Use 1 SD or +/-2% for measured ion chromatography.
   def spread(k):return num('sd_'+k)if k in ('Fe','Mg','Sr','Ca')else num(k)*.02
   lo=hi=''
   if r['site']!='1':
    lo=round((num(field)-spread(field))/(num(y)+spread(y))/pred,6)
    hi=round((num(field)+spread(field))/(num(y)-spread(y))/pred,6)
   out.append(dict(row=r['row'],site=r['site'],depth=r['depth'],ratio=x+'/'+y,field=field,denominator=y,pool=pool,inventory=g[pool],base=g[y],
     mass=mass[x],mass_base=mass[y],molar=round(ratio,9),prediction=round(pred,9),fold=round(ratio/pred,6),lo=lo,hi=hi))
 save('ratios',out)
 for k in sorted(set(r['ratio']for r in out)):
  v=[r for r in out if r['site']!='1'and r['ratio']==k]
  print(k,len(v),min(t['fold']for t in v),max(t['fold']for t in v),min(t['lo']for t in v),max(t['hi']for t in v))

def transects():
 # Matched places test a line fitted to the remaining target reports.
 # Reproduce from the public register alone. Windows were preselected.
 import pyproj,numpy as np
 g=pyproj.Geod(ellps='WGS84')
 summary=[];pairs=[];trials=[];dots=[]
 for c in table('Overprint-cases'):
  tag=c['tag']
  a=[r for r in table('Overprint-records')if r['candidate']==tag]
  coords={};labels=defaultdict(set)
  for r in a:
   pos=r['position']
   x,y=map(float,[r['longitude'],r['latitude']])
   az,_,dist=g.inv(float(c['lon']),float(c['lat']),x,y)
   pt=np.array([math.sin(math.radians(az)),math.cos(math.radians(az))])*dist
   if pos in coords:assert np.allclose(coords[pos],pt,atol=.1)
   coords[pos]=pt
   labels[pos].add(r['evidence'])
  yes=[i for i in coords if 'listed'in labels[i]]
  assert len(yes)==int(c['n'])and len(coords)==int(c['total'])
  for pos,(x,y)in coords.items():dots.append(dict(tag=tag,position=pos,east=round(x,3),north=round(y,3),role='listed'if pos in yes else 'held'if 'held'in labels[pos]else 'unlisted'))
  case=dict(tag=tag,mineral=c['mineral'],region=c['region'],n=len(yes),total=len(coords),bearing=c['bearing'],test=c['next_test'],reading=c['reading'],paper=c['url'],locator=c['locator'])
  for t in [r for r in table('Suomi-reuse')if r['tag']==tag]:
   i,j=t['yes'],t['no'];assert i in yes and j not in yes
   sample=[k for k in yes if k!=i]
   v=[]
   for omit in ['']+sample:
    pts=np.array([coords[k]for k in sample if k!=omit])
    centre=pts.mean(axis=0)
    _,s,axes=np.linalg.svd(pts-centre,full_matrices=False)
    assert s[0]>s[1]and s[0]>1
    e=axes[0].copy()
    if e[1]<0:e=-e
    side=np.array([e[1],-e[0]])
    start,end=(min((pts-centre)@e),max((pts-centre)@e))
    a1,b1=centre+start*e; a2,b2=centre+end*e
    row=dict(row=t['row'],tag=tag,rule=t['rule'],omitted=omit,n=len(pts),x1=round(a1,3),y1=round(b1,3),x2=round(a2,3),y2=round(b2,3))
    for role,pos in [('yes',i),('no',j)]:
     pt=coords[pos]-centre
     d=pt@side;u=pt@e;excess=max(start-u,u-end,0)
     row[role+'_cross']=round(d,3)
     row[role+'_beyond']=round(excess,3)
     row[role+'_distance']=round(math.hypot(d,excess),3)
    row['margin']=round(row['no_distance']-row['yes_distance'],3)
    row['bracketed']=int(not row['yes_beyond']and not row['no_beyond'])
    v.append(row)
   trials.extend(v)
   lo=min(x['margin']for x in v);hi=max(x['margin']for x in v)
   flag='listed closer'if lo>0 else 'unlisted closer'if hi<0 else 'unstable'
   pairs.append(dict(t,**{k:z for k,z in v[0].items()if k not in t},min_m=lo,max_m=hi,stable=flag,trials=len(v),always_bracketed=min(x['bracketed']for x in v)))
  for rule in ['original','exact','relaxed']:
   group=[r for r in pairs if r['tag']==tag and r['rule']==rule]
   case[rule]=len(group)
   case[rule+'_closer']=sum(r['stable']=='listed closer'for r in group)
   case[rule+'_both']=sum(r['stable']=='listed closer'and r['always_bracketed']for r in group)
  summary.append(case)
 for r in pairs:
  if r['rule']!='original':continue
  flips=[t['omitted']for t in trials if t['row']==r['row']and r['margin']*t['margin']<0]
  assert len(flips)=={'29':9,'110':1,'137':1}.get(r['row'],0)
  if r['row']in ('110','137'):assert flips==[{'110':'10572','137':'63123'}[r['row']]]
 save('transects',summary);save('pairs',pairs);save('trials',trials);save('points',dots)
 for rule in ['original','exact','relaxed']:
  group=[r for r in pairs if r['rule']==rule]
  print(rule,Counter((r['stable'],r['always_bracketed'])for r in group),len({r['tag']for r in group if r['stable']=='listed closer'and r['always_bracketed']}))
 print('trials',len(trials),'dots',len(dots))
 for t in pairs:
  if t['rule']=='original':print(t['tag'],t['row'],t['margin'],t['min_m'],t['max_m'],t['always_bracketed'],t['yes_beyond'],t['no_beyond'])

def rain():
 from pyproj import Geod
 geod=Geod(ellps='WGS84')
 # Manual readings of rotated, scanned Table 2. 149 really is printed.
 def dms(a,b,c):return a+b/60+c/3600
 j=[]
 for k,page,xy,loc,ore,ref,note in [
 (34,27,(63,14,30,146,32,17),'','cp, br','79IL042','Cu–Ag vein in greenstone. No Rose 8 reference. MH144 cites S34.'),
 (62,30,(63,19,15,145,57,54),'4','cp, py, bn','79IL018A and 79IL019A–E','Massive sulfide bands in garnet skarn. Cu 6000, Ag 3, Au 0.15, Co 2000 ppm maxima.'),
 (64,31,(63,18,10,149,59,55),'8','cp, py, marc, pent(?)','Rose 1965 loc. 8, fig. 2 and MacKevett & Holloway 1977 loc. 24','Ni 5000, Ag 10, Cu 3700 ppm maxima. No new sample ID given. Tentative pentlandite.')]:
  y=dms(*xy[:3]);x=-dms(*xy[3:])
  for mode in ['printed']+(['test 145°']if k==64 else []):
   u=x if mode=='printed'else x+4
   j.append(dict(ref=str(k)+('T'if u!=x else ''),key=k,mode=mode,page=page,dms_n=' '.join(map(str,xy[:3])),dms_w=' '.join(map(str,xy[3:])),lat=y,lon=u,rose=loc,reported=ore,samples=ref,reading=note,
    m150=round(geod.inv(u,y,-145.9661,63.32)[2],1),m144=round(geod.inv(u,y,-145.9972,63.3037)[2],1)))
 save('rain',j)
 assert [t['m144']for t in j]==[28017.3,2500.6,200624.2,124.8] and j[1]['m150']==108.0
 print([(x['ref'],x['m150'],x['m144'])for x in j])
 r=next(x for x in read('pairs')if x['row']=='38')
 assert r['tag']=='L02' and r['yes_code']=='201233' and r['no_code']=='201230'
 save('scenarios',[dict(key=k,mode=mode,north=n,west=w,margin_m=sign*float(r['margin'])if sign else '',low_m=min(sign*float(r[p])for p in ('min_m','max_m'))if sign else '',high_m=max(sign*float(r[p])for p in ('min_m','max_m'))if sign else '',limit=limit)for k,mode,n,w,sign,limit in [
  (1,'MED as filed','listed','unlisted',1,'MH150 marks pentlandite uncertain. MH144 cites a discordant row.'),
  (2,'Polished sections only','unlisted','unlisted',0,'Rose reports no pentlandite identification in either description.'),
  (3,'1991 Table 2 via Rose IDs','unlisted','tentative',-1,'Count the tentative mention in row 64 as a listing only for this sensitivity test.'),
  (4,'Keep either tentative mention','tentative','tentative',0,'Two leads. Neither is an authenticated grain. No opposing pair.')]])
def evidence():
 rows=[
 ('Rainy Creek','Locality 4 · MH150','rose',28,'Locality 4, sector G-5','Polished section','Pyrrhotite partly replaced by marcasite. Minor pyrite and chalcopyrite.','No pentlandite identification or nickel host in this section.'),
 ('Rainy Creek','Locality 8 · MH144','rose',29,'Locality 8, sector F-4','Polished section','Lamellar marcasite, chalcopyrite and minor pyrite in the lens above a fault.','Rose proposes a pyrrhotite precursor. Less certain than the partial replacement at 4.'),
 ('Rainy Creek','The shared alternative','rose',34,'Third type, paragraph 1','Author grouping','Rose groups 4 and 8 with 6, 9, 10, 11, 12 and 15. Pyrrhotite commonly alters to marcasite.','This allows shared alteration. It does not correlate the two events in time.'),
 ('Rainy Creek','Tentative mineral','nok',31,'Table 2, row 64','Compilation','Links Rose 8 to tentative pentlandite. The immediately preceding page links Rose 4 to row 62.','No pentlandite in the row 62 description. Omission is not absence.'),
 ('Rainy Creek','Changed side','mh',302,'MH150, ore minerals and geology','Compilation','The tentative entry is now at Rose 4. The account still describes partly altered pyrrhotite.','No identification method for pentlandite here. No demonstrated copying mechanism.'),
 ('Rainy Creek','Broken reference','mh',290,'MH144, location and geology','Compilation','Rose 8 is cited with S34. No pentlandite in the ore list.','S34 does not describe this site. Check Table 2 row 64 and the map separately.'),
 ('Rainy Creek','Loose material','pge',20,'No. 72, North Fork','Sulfide float','The report gives 4100 ppm Cu and 920 ppm Co in float.','No demonstrated tie to the lens at locality 4. Do not attach these numbers to it.'),
 ('Wadi Bih','Pebble margin','drusy',6,'Fig. 4B','Optical','Medium dolomite partly replaces the finer carbonate of a pebble.','The clast and the pore cement have different contexts.'),
 ('Wadi Bih','Fracture','drusy',6,'Fig. 4C–D','Optical','A crack cuts the dolomite mosaic. Calcite occupies it.','The illustrated fracture is not an individual inclusion sample ID.'),
 ('Wadi Bih','Concentric growth','drusy',7,'Fig. 5C–D','Optical and cathodoluminescence','Four cement generations. Calcite occupies space after dissolution of dolomite.','Three size classes cannot identify four growth zones.'),
 ('Wadi Bih','Core removed','drusy',7,'Fig. 6A','Backscattered electrons','A rhomb retains its rim around a dissolved core.','Core loss is a relative event. No absolute age.'),
 ('Wadi Bih','Seam filled','drusy',7,'Fig. 6B','Backscattered electrons','An irregular dolomite boundary records dissolution before calcite cementation.','Do not equate the seam and every fracture fill.'),
 ('Wadi Bih','Seams intersect','drusy',7,'Fig. 6C–D','Backscattered electrons','Two seams intersect. Clay and titanium oxide occur along the seam.','Leave the S1 and S2 ordering open.'),
 ('Wadi Bih','Pore wall to centre','drusy',8,'§4.4 and §5 p.11','Interpretation','Coarse crystals fill pore centres. Authors favor direct precipitation and progressive burial heating.','Replacement remains an alternative. The authors discuss re-equilibration.'),
 ('Wadi Sha’am','Separate study','shaam',109,'Fig. 6-3 and pp. 108–110','Isotope model','A brine isotope assumption and fractionation equations yield temperature estimates.','Exclude these estimates and the comparisons from Iraq and Canada from local measured inclusions.')]
 save('growth',[dict(key=i,area=a,event=e,file=k+'.pdf',page=p,locator=l,method=m,observation=o,limit=q)for i,(a,e,k,p,l,m,o,q)in enumerate(rows,1)])
 save('assays',[dict(rose=k,ardf=ar,file='rose.pdf',page=p,element=element,qualifier='<'if v.startswith('<')else '=',value=v.lstrip('<'),unit=unit,method='Assay · analytical procedure unspecified')for k,ar,p,vals in [(4,'MH150',28,['<0.1','<0.1','0.02','0.4']),(8,'MH144',29,['0.37','0.50','0.03','0.33'])]for (element,unit),v in zip([('Cu','%'),('Ni','%'),('Au','oz/T'),('Ag','oz/T')],vals)])

counts=dict(transects=54,pairs=159,trials=3779,points=2729,rain=4,scenarios=4,assays=8,growth=15,hosts=4,bars=27,bounds=13,pore=6,ratios=40,records=131,plants=24,comparison=155,plans=70,facilities=57,sources=25)
def build(original=False):
 if original:
  sources();survey();outlines();histograms()
 facilities(original);brine(original);transects();rain();evidence()
 assert next(t['sha256']for t in read('sources')if t['file'].endswith('/mh.pdf'))==next(t['pdf_sha256']for t in table('Overprint-Alaska')if t['ardf_id']=='MH150')
 assert len({r['site']for r in mapped()})==len(mapped())==22
 assert Counter(r['reason']for r in read('records'))=={'':22,'Installation only':17,'Washing unit':2,'Emirate needs review':5,'Crusher label only':40,'Need working evidence':45}
 assert sum(t['ref'].startswith('Q')and bool(t['inside'])for t in read('comparison'))==77
 assert [(t['ref'],t['TW_inside'],t['Maus_inside'])for t in read('comparison')if t['TW_inside']or t['Maus_inside']]==[('C9','47607','6367')]
 assert len(PLACE)==14 and sum(bool(r['site'])for r in read('facilities'))==27
 assert all(r['lo']=='' or (float(r['lo'])>1 if r['ratio']in ('Mg/Ca','Sr/Ca')else float(r['hi'])<1)for r in read('ratios'))
 assert sum(int(r['manual'])for r in read('bars'))==121 and all(t['manual']==t['drusy']==t['drusy2']for t in read('bars'))
 assert all(t['inside']=='0'for t in read('bounds')if t['rule']=='Tick edges')
 assert [t['row']for t in read('pairs')if t['rule']=='original'and t['stable']=='listed closer']==['38']
 assert [sum(int(t[k+'_both'])for t in read('transects'))for k in ('original','exact','relaxed')]==[1,11,38]
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')},revision=revision,model=model())
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,n,len(rows))
  if k=='sources':continue
  if k=='trials':fields='row omitted n x1 y1 x2 y2 yes_distance no_distance margin bracketed'.split()
  if k=='points':
   labels=defaultdict(list)
   for t in table('Overprint-records'):
    if t['evidence']=='listed':labels[t['candidate'],t['position']].append(t['code']+' · '+t['name'].split(',')[0])
   fields.append('name')
   for t in rows:t['name']=' / '.join(labels[t['tag'],t['position']])
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Emirates.json',b)
 print('Gulf and transects',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Emirates*')if p.suffix in ('.csv','.json')}==manifest['emirates_audits']
 from study_pack import verify_register
 verify_register(root,'Emirates')
 assert {k for k in rows if k.startswith('AEQ-')}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]=='United Arab Emirates'and (r[4]or '')==t['primary'],(k,r[3:5])
  assert data['regional'][k]['source']=='AEQ'
 for v in PLACE.values():assert v in rows
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
