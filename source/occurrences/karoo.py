"""South African surveys, mine locations and inclusion evidence. See Vugg-Karoo.md."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('lode113')
def read(k):return table('Karoo-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Karoo-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join((s or '').split())
def scr(s):return ''.join(s.split())
def fingerprint(row):return sha(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode())
from ghat import pdftext,distance
from rift import project,spatial

import shapely as sh
from pyproj import Transformer
import numpy as np
za='https://bgismaps.sanbi.org/server/rest/services/BGIS_Projects/2012ActiveAndAbandonedMines/MapServer'
fromca=Transformer.from_crs(4222,4326,always_xy=True)
def v(t):return '' if t is None else ' '.join(str(t).split())
def num(n):return str(int(n))
def site(ref):return 'ZBG-'+num(ref)
def proc(k):
 src=Path('veld48')/k
 r=next(r for r in table('Veld-sources')if r['file']==k)
 assert sha(src.read_bytes())==r['sha256']
 return json.loads(src.read_bytes())['features']
def geo():
 out={}
 for t in proc('adm1.geojson'):
  g=sh.from_geojson(json.dumps(t));sh.prepare(g)
  out[t['properties']['shapeName']]=g
 g=sh.union_all([sh.from_geojson(json.dumps(t))for t in proc('adm.geojson')]);sh.prepare(g)
 return g,out
controls=[1,5258,1506,8176,4549,6163,6404,7674,4750,7212,2467,3640]
def extents(rows):
 out=[]
 q={t['oid']:t for t in rows}
 for label,a,b in [('geo4',1,8176)]+[('box'+str(i),256*i+1,min(256*(i+1),8176))for i in range(32)]+[('control'+str(i),i,i)for i in controls]:
  frame=load(label)['extent']
  assert frame['spatialReference']['wkid']==4326
  for key in ('xmin','xmax','ymin','ymax'):
   exact=frame[key];term='lon'if key.startswith('x')else 'lat';op=min if key.endswith('min')else max
   def edge(k):return op(q[n][k]for n in range(a,b+1))
   cooked=edge(term);native=edge('raw_'+term)
   out.append(dict(key=label+'-'+key,source=label+'.json',first=a,last=b,edge=key,reported=exact,cape=cooked,raw=native,delta_deg=round(abs(cooked-exact),11)))
 assert len(out)==180 and max(t['delta_deg']for t in out)<1e-8
 save('bounds',out)
 print('bounds',len(out),max(t['delta_deg']for t in out),max(abs(t['raw']-t['reported'])for t in out))
def south():
 z=[(j,t['attributes']) for j in range(5)for t in load('sa'+str(j))['features']]
 assert [r['OBJECTID']for j,r in z]==sorted(load('zaids')['objectIds'])==list(range(1,8177))
 assert len({r['UNIQ_REF']for j,r in z})==8168
 assert all('geometry'not in t for j in range(5)for t in load('sa'+str(j))['features'])
 assert load('geo1')['features'][0]['geometry']is None
 country,provs=geo()
 legends={r['value']:r['label']for r in load('za')['drawingInfo']['renderer']['uniqueValueInfos']}
 assert legends['ABD']==legends['DXP'] and 'DXP'in legends['ABD']
 records=[];groups=defaultdict(list);refs=[];loc=defaultdict(set)
 for j,r in z:
  i=r['OBJECTID'];key=site(r['UNIQ_REF']);x=r['LONG'];y=r['LAT']
  u,w=fromca.transform(x,y)
  codes=[v(r['COM'+str(c)])for c in range(1,7)]
  assert codes[0]
  sid=v(r['DEP_STAT'])
  t=dict(key='SA'+str(i),ref=key,file='sa'+str(j)+'.json',oid=i,name=v(r['MINE_NAME']),deposit=v(r['DEP_NAME']),state=sid,legend=legends[sid],kind=v(r['MINE_TYPE']),
         raw_lon=x,raw_lat=y,lon=round(u,9),lat=round(w,9),shift=distance(x,y,u,w),unc=r['LOC_UNC'],codes=' | '.join(c for c in codes if c),**{'com'+str(n+1):c for n,c in enumerate(codes)},
         farm=v(r['FARM_NAME']),number=v(r['FARM_NO']),host=v(r['HOST_ROCK']),strat=v(r['LITHOSTRAT']),start=v(r['FRST_PROD']),end=v(r['LST_PROD']),amount=v(r['CUM_PROD']),unit=v(r['UNIT']),span=v(r['PROD_PRD']),sha256=fingerprint(r))
  records.append(t);groups[key].append(t);loc[t['lon'],t['lat']].add(key)
 assert fromca.get_last_used_operation().description.startswith('Cape to WGS 84 (1)')
 save('rows',records);extents(records)
 for key,g in groups.items():
  r=g[0];cols='name deposit state raw_lon raw_lat lon lat unc codes'.split()
  assert all(t[k]==r[k]for k in cols for t in g)
  delta=[k for k in ['kind','host','strat','farm','number','start','end','amount','unit','span']if len({t[k]for t in g})>1]
  x,y=r['lon'],r['lat'];others=sorted(loc[x,y]-{key})
  areas=[k for k,p in provs.items()if sh.contains_xy(p,x,y)]
  province=areas[0] if len(areas)==1 else ''
  reason=''if sh.contains_xy(country,x,y)else 'Outside national boundary'
  if not province:reason=reason or 'Province unresolved'
  name=r['name']
  if name in ('UNKNOWN','MINE NAME UNKNOWN','UNNAMED','NONE','-',''):name=(r['deposit']if r['deposit']and r['deposit']!='UNKNOWN'else 'Unnamed working')+' · '+key
  status='ABD · legend conflict'if r['state']=='ABD'else r['legend']
  refs.append(dict(key=key,oid=r['oid'],oids=' '.join(str(t['oid'])for t in g),country='South Africa',province=province,name=name,status=status,state=r['state'],codes=r['codes'],
              lon=x,lat=y,shift=r['shift'],unc=r['unc'],neighbours=' '.join(others),variants=' | '.join(delta),hold=reason))
 spatial(refs)
 print('status',Counter(t['hold'] for t in refs),'shared',sum(bool(t['neighbours'])for t in refs))
 save('sites',refs)
def placed():return [t for t in read('sites')if t['site']]
bgis=['bgis.json','za.json','zaids.json','sanbi.json','dis.html','geo4.json']+['sa'+str(i)+'.json'for i in range(5)]
def register(put,links):
 for s in bgis:links['lode113/'+s]=urls()[s]
 for r in placed():
  n=int(r['oid'])
  codes=', '.join('SAMINDABA '+c for c in r['codes'].split(' | '))
  put(r['site'],'ZBG',float(r['lon']),float(r['lat']),r['country'],r['province'],r['name'],r['status'],codes,'','',za+'/0/query?objectIds='+r['oids'].replace(' ','%2C')+'&outFields=*&f=pjson',codes,
    file='lode113/sa'+str((n-1)//2000)+'.json',position='Cape to WGS84 · EPSG 1128 · archival reference',locator='OBJECTID '+r['oids'],dated='Council for Geoscience · BGIS 2012')
def compare():
 met=[(j,t)for j in range(3)for t in load('met'+str(j))['features']]
 assert sorted(t['attributes']['OBJECTID']for j,t in met)==sorted(load('minids')['objectIds'])==list(range(1,4906))
 assert all(load('met'+str(i))['spatialReference']['wkid']==4326 for i in range(3))
 assert any(f['name']=='UQ_REF' and 'Samindaba'in f['alias']for f in load('min5')['fields'])
 z={s['key']:s for s in read('sites')}
 rows={t['key']:t for t in read('rows')}
 out=[]
 for j,t in met:
  r=t['attributes'];key=site(r['UQ_REF'])
  if key not in z:continue
  s=z[key];row=rows['SA'+s['oid']]
  x=t['geometry']['x'];y=t['geometry']['y']
  a=distance(s['lon'],s['lat'],x,y)
  b=distance(row['raw_lon'],row['raw_lat'],x,y)
  if not math.isfinite(a) or not math.isfinite(b):
   assert x==y=='NaN'
   a=b=''
  def eq(a,b):return 'same'if a==b else 'different'
  n=row['name'];m=v(r['MINE_NAME'])
  out.append(dict(key=key,file='met'+str(j)+'.json',oid=r['OBJECTID'],primary=eq(row['com1'],v(r['COM1'])),status=eq(s['state'],v(r['STATUS'])),
    name=eq(n,m)if n and m and 'UNKNOWN'not in(n+' '+m)else 'unresolved',cape_m=a,raw_m=b,nearer='missing geometry'if a==''else 'tie'if a==b else('Cape'if a<b else 'Raw'),sha256=fingerprint(t)))
 assert len(out)==len({t['key']for t in out})==1968
 save('compare',out)
 for k in ('primary','status','name','nearer'):print(k,Counter(s[k]for s in out))
 print('distance',[(k,sum(t['cape_m']!=''and t['cape_m']<=k for t in out))for k in [10,100,500,1000]],max(t['cape_m']for t in out if t['cape_m']!=''))
def norm(name):return re.sub('[^0-9A-Z]','',name.upper())
def leads():

 rows={t['key']:t for t in read('rows')}
 sites=read('sites')
 # Same name anywhere, same parent string including number, or <=1 km on WGS84.
 # The bounding box is wider than the search disk at all included latitudes.
 out=[]
 for tab,code,fields,land in [('operations','id',['name','alias'],'land'),('directory','code',['name'],'farms')]:
  vals=table('Veld-'+tab)
  names=defaultdict(set);farms=defaultdict(set)
  mapped=[]
  for i,t in enumerate(vals):
   for field in fields:
    name=norm(t[field])
    if len(name)>=4 and 'UNKNOWN'not in name:names[name].add(i)
   for item in t[land].split(';'):
    part=norm(item)
    if re.search('[A-Z]{3,}',part)and re.search(r'[0-9]$',part):farms[part].add(i)
   if t['decision']=='Map'and tab=='operations':mapped.append(i)
  if mapped:tree=np.array([[float(vals[i]['lon']),float(vals[i]['lat'])]for i in mapped])
  for s in sites:
   r=rows['SA'+s['oid']]
   farm=norm(r['farm']+' '+r['number'])
   label=norm(r['name'])
   a=names[label];b=farms[farm]if r['number'].isdigit()and int(r['number'])>0 and r['farm']not in ('','FARM','STATE LAND','UNKNOWN')else set()
   c={mapped[k]for k in np.where(np.max(abs(tree-[float(s['lon']),float(s['lat'])]),axis=1)<.014)[0]}if mapped else set()
   for i in sorted(a|b|c):
    t=vals[i]
    gap=distance(s['lon'],s['lat'],t['lon'],t['lat'])if tab=='operations'and t['decision']=='Map'else ''
    basis=[]
    if i in a:basis.append('name')
    if i in b:basis.append('farm')
    if gap!='' and gap<=1000:basis.append('near')
    if not basis:continue
    out.append(dict(key=s['key']+'-'+t[code],ref=s['key'],tab=tab,target=t[code],basis=' + '.join(basis),metres=gap,other=t['name'],commodity=t['commodity']))
 save('leads',out)
 print('leads',len(out),len({t['ref']for t in out}),Counter((t['tab'],t['basis'])for t in out))
def sweep():
 from itertools import combinations
 flags={t['key']:t for t in table('Lode-flags')}
 path=Path('MED_export.csv')
 assert sha(path.read_bytes())==next(t['sha256']for t in table('Overprint-inputs')if t['path'].endswith('/MED_export.csv'))
 index={}
 with path.open(encoding='utf-8-sig',newline='')as fh:
  for j,t in enumerate(csv.DictReader(fh,delimiter='\t'),2):
   k=t['mindat_id']
   if k in flags:
    s=set(t['MED_minerals_at_loc'].split(','))
    assert int(flags[k]['row'])==j and flags[k]['list_hash']==fingerprint(sorted(s))
    index[k]=s
 base=table('Overprint-records')
 out=[];pairs=[];sample=[]
 for r in table('Facet-windows'):
  k=r['key'];m=r['focus']
  sites={t['code']:t for t in base if t['candidate']==k and t['source']=='MED'and t['evidence']!='held'}
  assert len(sites)==int(r['eligible'])
  def gap(a,b):return distance(*[sites[c][f]for c in (a,b)for f in ('longitude','latitude')])
  if k=='L01':assert gap('32427','189645')==174.5
  here=[]
  for a,b in combinations(sites,2):
   g=gap(a,b)
   if g>174.5:continue
   if sites[b]['evidence']=='listed'and sites[a]['evidence']!='listed':a,b=b,a
   x=sites[a];y=sites[b]
   mode='contrast'if x['evidence']!=y['evidence']else 'both '+x['evidence']
   if mode=='contrast':assert m in index[a] and m not in index[b]
   j=index[a]-{m};h=index[b]-{m}
   here.append(dict(key=k+'-'+a+'-'+b,area=k,focus=m,metres=g,report=mode,first=a,second=b,left=x['name'],right=y['name'],a_row=x['original_row'],b_row=y['original_row'],common=len(j&h),a_only=len(j-h),b_only=len(h-j),shared=' | '.join(sorted(j&h))))
  here.sort(key=lambda z:(z['metres'],z['key']))
  pairs.extend(here)
  stats={}
  for n,g in [('zero',0),('new',30),('pit',100),('pins',174.5)]:
   group=[t for t in here if t['metres']<=g];diff=[t for t in group if t['report']=='contrast']
   stats[n]=len(group);stats[n+'_diff']=len(diff)
   stats[n+'_ids']=len({q[f]for q in diff for f in ('first','second')})
  out.append(dict(key=k,place=r['place'],focus=m,eligible=len(sites),held=r['held'],**stats))
  if k=='L01':
   for code in ['32427','189645','49340','49349','2482','189679','189447','49342']:
    s=sites[code]
    sample.append(dict(key=code,name=s['name'],row=s['original_row'],lon=s['longitude'],lat=s['latitude'],terms=flags[code]['terms'],minerals=' | '.join(sorted(index[code])),hash=flags[code]['list_hash']))
 save('windows',out);save('pairs',pairs);save('local',sample)
 print('pairs',len(pairs),'unique',len({tuple(sorted((t['first'],t['second'])))for t in pairs}))
 for n in ('zero','new','pit','pins'):
  print(n,sum(t[n]for t in out),sum(t[n+'_diff']for t in out),sum(t[n+'_diff']>0 for t in out))
 print('contrast with same others',[t['key']for t in pairs if t['report']=='contrast'and not(t['a_only']or t['b_only'])])
def field():
 from pyproj import Geod
 db={r['key']:r for r in read('pairs')}
 points={r['code']:r for r in table('Overprint-records')if r['source']=='MED'}
 match=[r['key']for r in db.values()if r['report']=='contrast'and r['a_only']==r['b_only']=='0']
 assert set(match)=={'L01-189696-223811','L06-189636-189637','L06-32604-189643'}
 audit=[]
 for key,site,cols,page,row,marks,trend,fact,limit,test in [
 ('L06-32604-189643','Ljosland 1 and 2','63,64',22,'34 · Monazite','× ×','50 m north',
  'The survey records monazite at both. Garnet and columbite accompany it at 1. Euxenite and orthite appear at 2.',
  'The apparent loss disappears at group level. Neither historical identification establishes Ce dominance.',
  'Test grains from both dykes for rare earth composition, then compare rims and dated growth zones.'),
 ('L06-189636-189637','Ertveit 4 and 5','32,33',15,'34 · Monazite','× –','about 20 m north',
  'At Lille Øigard the author reports monazite, euxenite and magnetite. The quartz-rich opening at 5 yielded only small magnetite nodules alongside common minerals.',
  'The reporting contrast recurs at group level. Different host proportions and limited exposure at 5 can produce it. The catalogues may share a source.',
  'Sample equal masses from matching zones of both dykes. Look for monazite replacement boundaries and document recovery limits.'),
 ('L01-189696-223811','Mølland 8 and 11','59,62',22,'17 · Zircon / 18 · Alvite','– – / × –','south of the tunnel',
  'The tunnel list includes alvite from waste. The pit south of it was water-filled when described. Both report monazite, euxenite and fergusonite.',
  'The table distinguishes alvite from zircon. Neither zircon cell is marked. A dump find cannot locate a growth contact.',
  'Trace the tunnel material back to bedrock. Reidentify the grain and compare accessible equivalent rock from the pit.'),
 ('L34-32427-189645','Knipan 1 and 2','66,67',23,'8 · Garnet / 11 · Beryl','– – / × –','about 100 m southeast',
  'A thortveitite quarry and a small test pit in 1935. Neumann describes a newly opened quarry about 30 m away in 1961. His beryl table also labels Knipan 2 at 30 m.',
  'The spessartine contrast lacks a garnet mark on either side in 1935. Three different distances make it unsafe to route the later beryl assay to the old test pit.',
  'Find a dated plan showing the old quarry, test pit and new cut. Check specimen numbers before combining assays.'),
 ]:
  t=db[key];u,v=(points[t[k]]for k in ('first','second'))
  a,_,gap=Geod(ellps='WGS84').inv(*[float(s[f])for s in (u,v)for f in ('longitude','latitude')])
  assert round(gap,1)==float(t['metres'])
  audit.append(dict(key=key,site=site,entries=cols,page=page,grid=91 if page==15 else 92,row=row,marks=marks,offset=trend,metres=t['metres'],bearing=round(a%360,1),fact=fact,limit=limit,test=test))
 save('field',audit)
def assays():
 out=[]
 for key,who,page,label,host,n,med,note in [
 ('K2','sn',10,'Knipan 2 · 30 m from Knipan 1','Beryl',500,'189645','1961 names a new opening. Keep the 1935 test pit and MED number separate pending a plan.'),
 ('K1','sn',10,'Knipan · Ljosland','Beryl',500,'32427','No quarry number on this row.'),
 ('Dyke','sn',10,'Ljoslandsknipa · thortveitite dyke','Beryl',1000,'32427','No crystal ID to connect this to the 1943 green beryl.'),
 ('Green','sc',5,'Ljoslandsknipan · remarks below Table 2','Green beryl',10000,'32427','Approximate. No visible thortveitite in the beryl or its feldspar specimen. Repeated as a citation on p. 199 in 1961.'),
 ('Mica','sc',5,'Ljosland · Knipan','Biotite',700,'32427','The muscovite column is blank.'),
 ('Tor','sc',5,'Ljosland · Torvelona','Biotite',1000,'2482','Neumann p. 197 associates Torvelona with Ljosland 14.'),
 ('West','sn',12,'Ljosland 11 · south of the marsh','Ilmenite',1000,'189679','Different locality from Knipan 1. No ilmenite mark in 1935 Table 18 column 73 row 30.'),
 ('Xen','sn',13,'Ljosland','Xenotime',20,'','No quarry number.'),
 ('Ap','sn',13,'Knipan · Ljosland','Apatite',10,'32427','No species determination beyond the printed group name.'),
 ('Blue','sn',10,'Mannekleiv · blue crystal','Beryl',500,'49340','Table 1 calls it blue. Page 200 contrasts normal beryl with aquamarine at the same deposit.'),
 ('Aqua','sn',10,'Mannekleiv · aquamarine','Beryl',20,'49340','The author suggests some aquamarine is late. No direct contact to establish a local order.'),
 ('Ep','sn',10,'Eptevann · thortveitite quarry','Beryl · aquamarine',300,'','Counterexample to universally low scandium in aquamarine.'),
 ('L1','sn',10,'Landsverk 3 · aquamarine','Beryl',20,'49349','The number distinguishes this from Landsverk 1.'),
 ('L2','sn',10,'Landsverk 3 · green crystal','Beryl',50,'49349','Same concentration as the altered crystal.'),
 ('L3','sn',10,'Landsverk 3 · altered crystal','Beryl',50,'49349','No demonstrated fresh and altered portions of a single crystal.'),
 ]:
  later=who=='sn'
  out.append(dict(key=key,file=who+'.pdf',page=page,locator=('Neumann 1961 · Table 1 p. '+str(196+page))if later else 'Oftedal 1943 · p. 206'+(''if key=='Green'else ' Table 2'),label=label,host=host,reported=n,unit='ppm Sc'if later else 'g Sc/t',low=round(n*2/3,2)if later else '',high=n*1.5 if later else '',med=med,limit=note))
 save('assays',out)
 sums=[]
 for i,name,terms,total in [(1,'J. Schetelig','42.9 37.0 17.7 2.1 0.8 - -','100.5'),(2,'F. Tauchert','48.01 35.08 12.38 2.84 - - 0.54','99.85'),(3,'J. Sterba','45.45 42.06 8.89 2.83 - 0.51 0.54','100.28')]:
  r=dict(zip('SiO2 Sc2O3 Y2O3 Fe2O3 FeO BeO loss'.split(),terms.split()))
  check=round(sum(float(x)for x in r.values()if x!='-'),2)
  sums.append(dict(key='Th'+str(i),file='rare.pdf',page=63,column=i,analyst=name,**r,total=total,check=check,delta=round(check-float(total),2)))
 save('solids',sums)
 print('sum errors',[t['delta']for t in sums])
def inclusions():
 out=[]
 for key,phase,target,value,unit,locator,note in [
 ('Vapour','Gas in carbonate-rich inclusions','CH₄ band','2914.1 ± 0.3','cm⁻¹','p. 1194 · Results, left','FWHM 4.4 cm⁻¹, n = 13. Authors infer ¹³C enrichment. No calibrated mole fraction or isotope ratio.'),
 ('Ref','Reference inclusion in cassiterite','¹²CH₄ band','2919.1','cm⁻¹','p. 1194 · Results, left','FWHM 3.3 cm⁻¹. A reference spectrum, outside the Sheba quartz population.'),
 ('Na','Carbonate-rich inclusions','Nahcolite band','1046','cm⁻¹','p. 1194 · Results, right','Reported as dominant. No sodium or bicarbonate molality. The paper discusses both melt and fluid.'),
 ('Carbonates','Rare inclusions with primary characteristics','Carbonate phases','Calcite, magnesite, dolomite','','p. 1194 · Results, left','Population list. Coexistence in a single liquid has not been established.'),
 ('Gold','Fluid inclusion · Fig. 3','Gold spheres','3','particles','p. 1195 · Fig. 3','Particles in an inclusion. No dissolved concentration measurement.'),
 ('Estimate','Particle-bearing inclusions','Rough Au estimate','>10000','ppm','p. 1194 · Results, right / Fig. 3','The authors discuss accidental trapping and uncertain solubility. Exclude from dissolved Au comparisons.'),
 ('Melt','Melt inclusion · Fig. 2a','Moissanite','80–90','µm','p. 1194 · Fig. 2a','The authors identify accidental trapping. SiC grinding powder was used. They compare grain size and section depth. Exclude melt.'),
 ('Secondary','Quartz · abundant inclusions','Relative timing','Secondary','','p. 1194 · Results, left','Rare inclusions described as primary-like cannot date every carbonate or gold particle.'),
 ]:
  out.append(dict(key=key,page=3 if '1195'in locator else 2,phase=phase,target=target,value=value,unit=unit,locator=locator,note=note))
 save('sheba',out)
def copies():
 import subprocess,kukulbey
 t=subprocess.check_output(['pdftotext','-layout',d/'tpu.pdf','-'],stderr=subprocess.DEVNULL).decode().replace('\x1a','-').split('\f')[:-1]
 assert len(t)==len(kukulbey.pages('redina19.pdf'))==13
 old=table('Kukulbey')
 assert all(r['raw_line']in clean(t[6])for r in old)
 out=[]
 for n,s in enumerate(t,1):
  h=sha(clean(s).encode())
  assert h==kukulbey.fingerprint('redina19.pdf',n)
  out.append(dict(key='p'+str(n),page=n,chars=len(clean(s)),shared_sha256=h))
 save('copies',out)
def history():
 rows=[dict(key='Bukuka',file='wo.pdf',page=13,printed=7,table=1,ore_t=958000,wo3_pct='0.60',wo3_t=5750,w_t=4560,derived_wo3_t=958000*60//10000)]
 save('resources',rows)
 save('growth',[dict(key=key,area=site,page=page,entry=entry,evidence=kind,finding=fact,limit=limit) for key,site,page,entry,kind,fact,limit in [
 ('Crystal','Nateland',15,34,'Enclosure','Euhedral gadolinite occurs inside chrysoberyl.','Gadolinite predates enclosure. The author places chrysoberyl late among accessory minerals.'),
 ('Early','Nateland',15,34,'Author sequence','Fergusonite, xenotime, alvite and euxenite belong to the earliest growth.','No order within that group. Do not transfer the sequence to neighbouring Ertveit.'),
 ('Wall','Nateland',15,34,'Crosscutting','An irregular, roughly east-striking dyke cuts amphibolitic country rock.','Relative contact only. No direct link to the Knipan beryl.'),
 ('Grains','Knipan 1',23,66,'Author sequence','Small grains of monazite, alvite, ilmenorutile and xenotime are older than thortveitite. Larger masses are partly younger.','The 1935 account credits Schetelig. Check grain sizes and individual contacts.'),
 ('Later','Knipan 1',23,66,'Author sequence','Beryl is generally later than thortveitite.','This does not date a particular green crystal, the second opening or any 1961 assay.'),
 ('Pit','Knipan 2',23,67,'Association','Fergusonite, alvite and magnetite occur at a test pit.','A list alone cannot transfer the growth order across 100 m.')]])
def sources():
 import subprocess
 records=[];pages=[]
 paths=urls()
 def put(file,url,scope):
  b=Path(file).read_bytes()
  assert url.startswith('https://')and not re.search('token=|signature=|password=',url,re.I)
  records.append(dict(file=Path(file).as_posix(),url=url,bytes=len(b),sha256=sha(b),scope=scope))
 for names,scope in [
 (bgis+['geo1.json'],'Council for Geoscience via SANBI BGIS · 2012 SAMINDABA · adapted under CC BY-NC-SA 4.0'),
 (['epsg.html'],'EPSG 1128 · Cape to WGS 84 (1)'),
 (sorted({r['source']for r in read('bounds')}-set(bgis)),'SANBI BGIS · WGS84 extent checks · CC BY-NC-SA 4.0'),
 (['min.json','min5.json','minids.json','met0.json','met1.json','met2.json'],'Council for Geoscience · mineral resource layer 5 · identifiers and comparison only')]:
  for f in names:put(d/f,paths[f],scope)
 for r in table('Veld-sources'):
  if r['file']in ('adm.geojson','adm1.geojson'):
   put(Path('veld48')/r['file'],r['url'],'geoBoundaries gbOpen ZAF · via Veld · CC BY 4.0')
   assert records[-1]['sha256']==r['sha256']
 for key,ns,scope in [
 ('ivel',[15,22,23,91,92],'Bjørlykke 1935 · Table 18 and field descriptions'),
 ('sc',[2,3,5],'Oftedal 1943 · Sc in biotite · Table 2 and remarks'),
 ('sn',[1,2,3,4,9,10,12,13],'Neumann 1961 · The scandium content of some Norwegian minerals · Table 1'),
 ('rare',[1,63],'Bjørlykke 1939 · NGU 154 · Ljosland analyses'),
 ('sheba',[1,2,3,4],'Thomas et al. 2023 · 10.31031/AMMS.2023.10.000750 · CC BY 4.0'),
 ('wo',[3,13,43],'Rabchevsky 1988 · US Bureau of Mines · The Tungsten Industry of the U.S.S.R.'),
 ('tpu',range(1,14),'Redina et al. 2019 · TPU journal copy · 10.18799/24131830/2019/9/2258')]:
  path=d/(key+'.pdf')
  if key=='ivel':
   r=next(t for t in table('Lode-sources')if t['file']=='lode111/ivel.pdf')
   path=Path(r['file']);assert sha(path.read_bytes())==r['sha256']
   put(path,r['url'],scope)
  else:put(path,paths[path.name],scope)
  text=subprocess.check_output(['pdftotext','-layout',path,'-'],stderr=subprocess.DEVNULL).decode().split('\f')
  for n in ns:
   s=text[n-1];pages.append(dict(file=path.name,page=n,chars=len(s),sha256=sha(s.encode())))
 r=table('Kukulbey')[0]
 put('literature/kukulbey/redina19.pdf',r['table_url'].split('#')[0],'Redina et al. 2019 · archive copy · see Vugg-Kukulbey.csv')
 assert records[-1]['sha256']==r['pdf_sha256']
 assert records[-1]['sha256']!=records[-2]['sha256']
 save('sources',records);save('pages',pages)
 print('Sources',len(records),len(pages))
counts={"field":4,"windows":54,"pairs":566,"assays":15,"growth":6,"sites":8168,"leads":841,"sheba":8,"resources":1}
linked=dict(local=8,solids=3,compare=1968,rows=8176)
def build(original=False):
 if original:
  south();compare();leads();sweep();copies();sources()
 field();assays();inclusions();history()
 files={Path(t['file']).name:t for t in read('sources')}
 assert len(files)==73 and len(read('pages'))==38
 assert len(read('bounds'))==180 and len(read('copies'))==13
 assert len(placed())==8069 and len({(r['lon'],r['lat'])for r in placed()})==8051
 assert sum(t['primary']=='different'for t in read('compare'))==95
 assert sum(t['status']=='different'for t in read('compare'))==315
 assert sum(float(t['cape_m'])>1000 for t in read('compare')if t['cape_m'])==42
 assert [t['oid']for t in read('compare')if not t['cape_m']]==['4835']
 assert sum(t['basis']=='name + farm + near'for t in read('leads'))==3
 assert [sum(int(t[b+'_diff'])for t in read('windows'))for b in ('zero','new','pit','pins')]==[0,0,41,89]
 assert len({tuple(sorted([t['first'],t['second']]))for t in read('pairs')if t['report']=='contrast'})==70
 assert [float(t['delta'])for t in read('solids')]==[0,-1,0]
 buk=[t for t in table('Kukulbey')if t['sample']=='Buk-4']
 assert [t['table_row']for t in buk]==['13','14','15']
 payload=dict(urls={name:t['url'] for name,t in files.items()}|{'za':za+'/0','met':files['min5.json']['url'].split('?')[0]},buk=buk)
 for k,n in (counts|linked).items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  assert len({t['key']for t in rows})==n
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Karoo.json',b)
 print('Karoo',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Karoo*')if p.suffix in ('.csv','.json')}==manifest['karoo_audits']
 from study_pack import verify_register
 verify_register(root,'Karoo')
 assert {k for k in rows if k.startswith('ZBG-')}=={t['site']for t in placed()}
 for t in placed():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4],(k,r[3:5])
  v=data['regional'][k]
  assert v['source']=='ZBG'and v['primary']==', '.join('SAMINDABA '+c for c in t['codes'].split(' | '))
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)
