"""A separate gazetteer layer. No name, distance or containment establishes identity."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,sys,json,hashlib,zipfile,gzip,math
root=Path('../..')
d=Path('cairn32')
base='https://download.geonames.org/export/dump/'
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def path(k):return root/f'Vugg-Cairn-{k}.csv'
def read(p):
 with p.open('r',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rows(k):return read(path(k))
def ref(k):return read(root/('Vugg-'+k+'.csv'))
def table(k,a):
 st=io.StringIO(newline='')
 it=iter(a);first=next(it)
 w=csv.DictWriter(st,fieldnames=list(first),lineterminator='\n')
 w.writeheader();w.writerow(first);w.writerows(it)
 p=path(k);raw=st.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv:
  if not p.exists()or p.read_bytes()!=raw:p.write_bytes(raw)
 else:assert p.read_bytes()==raw,k

classes={'MN':'Mine','MNAU':'Gold mine','MNC':'Coal mine','MNCR':'Chrome mine','MNCU':'Copper mine','MNFE':'Iron mine','MNN':'Salt mine','MNQ':'Abandoned mine','MNQR':'Quarry'}
def extract(f):
 name=f.stem+'.txt'
 with zipfile.ZipFile(f)as z:
  out=[];i=0
  with z.open(name)as g:
   for i,r in enumerate(g,1):
    if b'\tS\tMN'not in r:continue
    p=r.rstrip(b'\r\n').decode().split('\t')
    if p[6]!='S'or p[7]not in classes:continue
    assert len(p)==19 and p[0].isdigit()
    out.append((i,sha(r.rstrip(b'\r\n')),p))
 return i,out
def geodata():
 import footprints as tw,numpy as np,shapely as sh
 from pyproj import Geod,Transformer
 from scipy.spatial import cKDTree
 from maus import shapes
 world=ref('country-coverage')
 prev={r['id']:r for r in ref('gazetteer')if r['feature'].startswith('S.')}
 n,cut=extract(d/'allCountries.zip')
 assert n==13485863 and len(cut)==len({t[2][0]for t in cut})==49172
 xy=np.array([[float(p[5]),float(p[4])]for i,h,p in cut])
 assert np.all(np.abs(xy)<[180,90])
 code=tw.units(xy,world)
 names=[]
 for (i,h,p),unit in zip(cut,code,strict=True):
  uid,name,ascii_name,other,y,x,_,cl,cc=p[:9]
  old=prev.get(uid)
  if old:assert [old['country'],old['name'],old['feature'],old['latitude'],old['longitude']]==[cc,name,'S.'+cl,y,x]
  hold='Missing country'if not cc else'No single listed interior'if not unit else'Country mismatch'if unit!=cc else''
  if old and not old['site']:hold='Previous hold'
  names.append(dict(key='GN-'+uid,name=name,ascii=ascii_name,code=cc,feature=cl,lat=y,lon=x,other_codes=p[9],admin1=p[10],
   updated=p[18],interior=unit,hold=hold,prior=old['site']if old else'',line=i,line_sha256=h))
 assert set(prev)=={p[0]for _,_,p in cut if p[0]in prev}
 table('names',names)
 print('name check',Counter(t['hold']for t in names),flush=True)
 # Membership in exactly the same polygons and coordinate systems as the atlas.
 ground=[]
 for typ in ('TW','MV'):
  if typ=='TW':
   raw,_,area=tw.geometry()
   ok=sh.is_valid(raw)&(area>=100)
   points=sh.points(*Transformer.from_crs(4326,6933,always_xy=True).transform(*xy.T))
  else:
   raw,ok,*_=shapes()
   points=sh.points(xy)
  ids=np.flatnonzero(ok)
  assert len(ids)==(73913 if typ=='TW'else 44927)
  ii,jj=sh.STRtree(points).query(raw[ok],predicate='contains')
  for i,j in sorted(zip(ids[ii],jj)):
   u=names[j]
   ground.append(dict(name_key=u['key'],outline=typ+'-'+str(i+1),hold=u['hold']))
  print(typ,len(ii),len(set(jj)),flush=True)
 table('land',ground)
 # All public primary AND extra positions. No withheld inventories or derived display markers.
 m=json.loads(gzip.decompress(Path('mines.gz').read_bytes()))
 pts=tw.positions(m['rows'],m['extra'])
 del m
 assert len(pts)==782457
 def vec(a):
  x,y=np.radians(a.T)
  return np.column_stack([np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)])
 # A 250 m WGS84 geodesic projects to at most 250/6335439 rad on the geodetic latitude sphere.
 # Search a superset, then test the inverse ellipsoidal distance on each pair.
 tree=cKDTree(vec(np.array([r[2:]for r in pts])))
 matches=tree.query_ball_point(vec(xy),250/6335000)
 pairs=[(i,k)for i,g in enumerate(matches)for k in g]
 dis=Geod(ellps='WGS84').inv(*xy[[i for i,k in pairs]].T,*np.array([pts[k][2:]for i,k in pairs]).T)[2]
 other=[]
 for (i,k),dist in zip(pairs,dis,strict=True):
  if dist>250:continue
  uid,number,x,y=pts[k];u=names[i]
  if uid==u['prior']:continue
  other.append(dict(name_key=u['key'],record=uid,position=number,distance_m=f'{dist:.3f}',hold=u['hold']))
 table('near',sorted(other,key=lambda t:(t['name_key'],float(t['distance_m']),t['record'],t['position'])))
 print('near',len(other),'names',len(set(t['name_key']for t in other)))
def countries():
 world=ref('country-coverage')
 selected={t['key'][3:]:t for t in rows('names')}
 counts=Counter(t['code']for t in selected.values())
 register=[]
 files=[]
 for r in world:
  cc=r['code'];p=d/(cc+'.zip')
  n,cut=extract(p)
  assert len(cut)==counts[cc] and len({v[0]for i,h,v in cut})==len(cut),cc
  for i,h,v in cut:
   t=selected[v[0]]
   assert v[8]==cc==t['code'] and h==t['line_sha256'],(cc,v[0])
   register.append(dict(key=t['key'],archive=p.name,line=i,global_line=t['line'],line_sha256=h))
  files.append(dict(code=cc,archive=p.name,lines=n,selected=len(cut),bytes=p.stat().st_size,sha256=digest(p),url=base+p.name))
 assert len(register)==49171 and set(selected)-{t['key'][3:]for t in register}=={'11612646'}
 table('archives',files);table('replay',register)
 print('Country ZIP replay',len(files),len(register),flush=True)

def comparison():
 # Compare the two land surveys separately. A position can have several neighbours.
 land=defaultdict(list);near=defaultdict(list);counts=Counter()
 names=rows('names')
 for t in rows('land'):land[t['name_key']].append(t['outline'])
 for t in rows('near'):near[t['name_key']].append(t)
 existing={t['id'] for t in ref('Maus-areas')if int(t['positions']or 0)}|{t['id']for t in ref('footprints')if int(t['interior_positions']or 0)}
 for t in names:counts[(t['lat'],t['lon'])]+=1
 records=[];seen=defaultdict(Counter);new=defaultdict(set)
 for t in names:
  k=t['key'];cc=t['code']
  b=seen[cc];b['names']+=1
  old=t['prior']
  b['earlier']+=bool(old)
  shapes=land[k]
  hits=near[k]
  mob=[s for s in shapes if s not in existing]
  if t['hold']:
   b['held']+=1;kind='Review'
  else:
   b['mapped']+=1
   key='both'if shapes and hits else'land'if shapes else'near'if hits else'alone'
   b[key]+=1
   kind=dict(both='Outline and nearby point',land='Outline only',near='Nearby point only',alone='Neither test')[key]
   b['abandoned']+=t['feature']=='MNQ'
   b['quarry']+=t['feature']=='MNQR'
   b['typed']+=t['feature']not in ('MN','MNQ','MNQR')
   new[cc].update(mob)
  records.append(dict(key=k,code=cc,comparison=kind,shared_xy=counts[t['lat'],t['lon']],outlines=' '.join(shapes),
   no_former_interior=' '.join(mob),nearby_positions=len(hits),nearby_records=len({t0['record']for t0 in hits}),
   nearest=hits[0]['record']if hits else'',distance_m=hits[0]['distance_m']if hits else''))
 coverage=[]
 for t in ref('country-coverage'):
  cc=t['code']
  b=seen[cc]
  coverage.append(dict(code=cc,name=t['name'],public_records=t['public_records'],inventory_gap=t['gap'],
   **{k:b[k]for k in 'names earlier held mapped both land near alone abandoned quarry typed'.split()},
   empty_MV=len([k for k in new[cc]if k.startswith('MV-')]),empty_TW=len([k for k in new[cc]if k.startswith('TW-')])))
 table('coverage',coverage);table('comparison',records)

def pack():
 items=[]
 for t,r in zip(rows('names'),rows('comparison'),strict=True):
  assert t['key']==r['key']
  items.append([t['key'],t['name'],t['ascii']if t['ascii']!=t['name']else'',t['code'],t['feature'],float(t['lon']),float(t['lat']),
   t['updated'],t['interior'],t['hold'],t['prior'],int(t['line']),t['admin1'],int(r['shared_xy']),r['outlines'],r['no_former_interior']])
 close=defaultdict(list)
 for f in rows('near'):
  close[f['name_key']].append([f['record'],int(f['position']),float(f['distance_m'])])
 return dict(items=items,near=close,countries=rows('coverage'),features=classes)

def distance_rows(records):
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 names={t['key']:t for t in rows('names')}
 def point(k):
  if k in names:
   r=names[k]
   return float(r['lon']),float(r['lat']),r['name']
  x,y,label=records[k][:3]
  return x,y,label
 def delta(k,j):
  x,y,_=point(k);a,b,_=point(j)
  return g.inv(x,y,a,b)[2]
 # Three closest listed mine names inside the Russian extract, without matching by name.
 near=sorted((k for k,v in names.items() if v['code']=='RU'),key=lambda k:delta('KUK-1',k))[:3]
 for k,candidates in [('KUK-1',near),('GN-895084',['AFR-ZWE004','MXA-201077','60000711']),('GN-11612646',['COM00708.00'])]:
  for j in candidates:
   x,y,title=point(k);a,b,label=point(j)
   yield dict(key=k+'_'+j,origin=k,name=title,longitude=x,latitude=y,target=j,label=label,lon=b,lat=a,
    metres=f'{delta(k,j):.3f}',origin_hold=names.get(k,{}).get('hold',''),target_hold=names.get(j,{}).get('hold',''))
def distances():
 m=json.loads(gzip.decompress(Path('mines.gz').read_bytes()))
 table('distances',distance_rows({r[7]:r for r in m['rows']}))

def audit(verify_sources=False):
 import cairn_study as study
 study.generate(table)
 if verify_sources:
  study.sources(d,table)
  distances()
  countries()
  comparison()
 a=pack()
 m={t[0]:t for t in a['items']}
 assert len(a['items'])==len(m)==49172
 assert Counter(t[9]for t in m.values())=={'':49027,'Previous hold':8,'No single listed interior':86,'Country mismatch':50,'Missing country':1}
 assert sum(bool(t[10])for t in m.values())==43
 assert len(a['countries'])==250 and sum(len(v)for v in a['near'].values())==69055
 assert sum(v['positions']!=''for v in ref('Maus-areas'))>=44927
 reg={t['key']:t for t in rows('replay')}
 assert len(reg)==49171 and len(rows('archives'))==250
 for t in rows('names'):
  if t['code']:
   z=reg[t['key']]
   assert z['archive']==t['code']+'.zip'and z['global_line']==t['line']and t['line_sha256']==z['line_sha256']
 assert len(rows('land'))==4749
 assert sum(bool(t['percent'])for t in rows('chemistry'))==50
 r={x['key']:x for x in rows('ratios')}
 for k in ('BQ12','DS01'):
  q,p=[r[k+'-'+h]for h in ('Qtz','Pol')]
  assert float(p['printed_li'])>float(q['printed_li'])and float(p['print_high'])<float(q['print_low'])
 files=rows('sources')
 for row in files:
  f=d/row['file']
  if f.is_file():assert f.stat().st_size==int(row['bytes']) and digest(f)==row['sha256']
 data={k:rows(k)for k in ('chemistry','thermal','growth','ratios','distances')}
 data['held']=[t for t in rows('names')if t['hold']]
 data['coverage']=[dict(key=t['code'],**t)for t in a['countries']]
 data['urls']=dict(study.urls,richter=study.richter)
 target=root/'Vugg-Cairn.json'
 if '--write'in sys.argv:target.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(target.read_bytes())==data
 print('GeoNames · 49,172 labels screened. Bikita · 15 thermal rows, 50 values and 4 explicit omissions.')
def verify(data,records,manifest,original):
 audit()
 assert manifest['cairn_audits']=={p.name:digest(p)for p in root.glob('Vugg-Cairn*')if p.suffix in ('.json','.csv')}
 assert data['cairn']==pack()
 assert not any(k.startswith('GN-')for k in records)
 assert all(v[0]in records for group in data['cairn']['near'].values()for v in group)
 assert all(not r[10]or r[10]in records for r in data['cairn']['items'])
 assert all(r['origin']in records or r['origin'].startswith('GN-')for r in rows('distances'))
 assert all(r['target']in records or r['target'].startswith('GN-')for r in rows('distances'))
 if original:table('distances',distance_rows(records))

if __name__=='__main__':
 if '--spatial'in sys.argv:geodata()
 audit('--sources'in sys.argv or '--spatial'in sys.argv)
